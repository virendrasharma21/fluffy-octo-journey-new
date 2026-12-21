package main

// Minimal RFC 6455 WebSocket server implementation.
//
// We implement only what the DKG viewer needs: a text-frame server that
// broadcasts small JSON notifications to connected clients. No extensions,
// no fragmentation beyond what we have to parse on ingress, no compression.
//
// This exists because neither github.com/gorilla/websocket nor
// nhooyr.io/websocket is available in the local module cache at the time
// of writing, so we use net/http hijacking + a hand-rolled framer.

import (
	"bufio"
	"crypto/sha1"
	"encoding/base64"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"strings"
	"sync"
	"time"
)

// WSMessage is the on-the-wire broadcast payload.
type WSMessage struct {
	Event     string `json:"event"`
	Path      string `json:"path"`
	Etag      string `json:"etag"`
	Timestamp string `json:"timestamp"`
	Source    string `json:"source"`
}

// wsConn wraps a hijacked TCP connection with frame read/write helpers.
type wsConn struct {
	conn     net.Conn
	br       *bufio.Reader
	writeMu  sync.Mutex
	closeMu  sync.Mutex
	closed   bool
}

// upgradeWebSocket performs the RFC 6455 handshake and returns a wsConn.
func upgradeWebSocket(w http.ResponseWriter, r *http.Request) (*wsConn, error) {
	if !strings.EqualFold(r.Header.Get("Upgrade"), "websocket") {
		http.Error(w, "expected websocket upgrade", http.StatusBadRequest)
		return nil, errors.New("not a websocket upgrade")
	}
	key := r.Header.Get("Sec-WebSocket-Key")
	if key == "" {
		http.Error(w, "missing Sec-WebSocket-Key", http.StatusBadRequest)
		return nil, errors.New("missing key")
	}
	hj, ok := w.(http.Hijacker)
	if !ok {
		http.Error(w, "hijacking not supported", http.StatusInternalServerError)
		return nil, errors.New("no hijacker")
	}
	conn, buf, err := hj.Hijack()
	if err != nil {
		return nil, err
	}
	accept := computeAcceptKey(key)
	resp := "HTTP/1.1 101 Switching Protocols\r\n" +
		"Upgrade: websocket\r\n" +
		"Connection: Upgrade\r\n" +
		"Sec-WebSocket-Accept: " + accept + "\r\n\r\n"
	if _, err := conn.Write([]byte(resp)); err != nil {
		conn.Close()
		return nil, err
	}
	return &wsConn{conn: conn, br: buf.Reader}, nil
}

func computeAcceptKey(clientKey string) string {
	const magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
	h := sha1.New()
	h.Write([]byte(clientKey + magic))
	return base64.StdEncoding.EncodeToString(h.Sum(nil))
}

// WriteText sends one text frame with the given payload.
func (c *wsConn) WriteText(payload []byte) error {
	return c.writeFrame(0x1, payload)
}

// writeFrame writes a single unmasked server frame with the given opcode.
// Server frames MUST NOT be masked per RFC 6455 §5.1.
func (c *wsConn) writeFrame(opcode byte, payload []byte) error {
	c.writeMu.Lock()
	defer c.writeMu.Unlock()
	if c.closed {
		return errors.New("connection closed")
	}
	var header [14]byte
	header[0] = 0x80 | (opcode & 0x0f) // FIN + opcode
	n := len(payload)
	var hlen int
	switch {
	case n < 126:
		header[1] = byte(n)
		hlen = 2
	case n <= 0xffff:
		header[1] = 126
		binary.BigEndian.PutUint16(header[2:4], uint16(n))
		hlen = 4
	default:
		header[1] = 127
		binary.BigEndian.PutUint64(header[2:10], uint64(n))
		hlen = 10
	}
	_ = c.conn.SetWriteDeadline(time.Now().Add(10 * time.Second))
	if _, err := c.conn.Write(header[:hlen]); err != nil {
		return err
	}
	if n > 0 {
		if _, err := c.conn.Write(payload); err != nil {
			return err
		}
	}
	return nil
}

// ReadMessage reads a single message (possibly fragmented) and returns its
// full payload. Handles ping/pong/close control frames transparently.
// Returns io.EOF (or another error) when the peer closes.
func (c *wsConn) ReadMessage() ([]byte, error) {
	var out []byte
	for {
		hdr := make([]byte, 2)
		if _, err := io.ReadFull(c.br, hdr); err != nil {
			return nil, err
		}
		fin := hdr[0]&0x80 != 0
		opcode := hdr[0] & 0x0f
		masked := hdr[1]&0x80 != 0
		plen := int64(hdr[1] & 0x7f)
		switch plen {
		case 126:
			ext := make([]byte, 2)
			if _, err := io.ReadFull(c.br, ext); err != nil {
				return nil, err
			}
			plen = int64(binary.BigEndian.Uint16(ext))
		case 127:
			ext := make([]byte, 8)
			if _, err := io.ReadFull(c.br, ext); err != nil {
				return nil, err
			}
			plen = int64(binary.BigEndian.Uint64(ext))
		}
		var maskKey [4]byte
		if masked {
			if _, err := io.ReadFull(c.br, maskKey[:]); err != nil {
				return nil, err
			}
		}
		if plen < 0 || plen > 16*1024*1024 {
			return nil, fmt.Errorf("frame too large: %d", plen)
		}
		payload := make([]byte, plen)
		if _, err := io.ReadFull(c.br, payload); err != nil {
			return nil, err
		}
		if masked {
			for i := range payload {
				payload[i] ^= maskKey[i%4]
			}
		}
		switch opcode {
		case 0x0, 0x1, 0x2: // continuation / text / binary
			out = append(out, payload...)
			if fin {
				return out, nil
			}
		case 0x8: // close
			_ = c.writeFrame(0x8, nil)
			c.Close()
			return nil, io.EOF
		case 0x9: // ping
			_ = c.writeFrame(0xA, payload)
		case 0xA: // pong — ignore
		default:
			return nil, fmt.Errorf("unknown opcode %x", opcode)
		}
	}
}

// Close closes the underlying TCP connection exactly once.
func (c *wsConn) Close() error {
	c.closeMu.Lock()
	defer c.closeMu.Unlock()
	if c.closed {
		return nil
	}
	c.closed = true
	return c.conn.Close()
}

// ---------- hub ----------

// wsClient represents a connected viewer. The send channel is buffered;
// broadcasts are dropped (not queued) when the channel is full, so slow
// clients cannot stall the hub.
type wsClient struct {
	conn *wsConn
	send chan []byte
	done chan struct{}
}

type wsHub struct {
	logger *log.Logger

	mu      sync.RWMutex
	clients map[*wsClient]struct{}
}

func newWSHub(logger *log.Logger) *wsHub {
	return &wsHub{
		logger:  logger,
		clients: make(map[*wsClient]struct{}),
	}
}

func (h *wsHub) clientCount() int {
	h.mu.RLock()
	defer h.mu.RUnlock()
	return len(h.clients)
}

func (h *wsHub) register(conn *wsConn) *wsClient {
	c := &wsClient{
		conn: conn,
		send: make(chan []byte, 16),
		done: make(chan struct{}),
	}
	h.mu.Lock()
	h.clients[c] = struct{}{}
	h.mu.Unlock()
	go h.writePump(c)
	return c
}

func (h *wsHub) unregister(c *wsClient) {
	h.mu.Lock()
	if _, ok := h.clients[c]; ok {
		delete(h.clients, c)
		close(c.done)
	}
	h.mu.Unlock()
	_ = c.conn.Close()
}

func (h *wsHub) broadcast(b []byte) {
	h.mu.RLock()
	defer h.mu.RUnlock()
	for c := range h.clients {
		select {
		case c.send <- b:
		default:
			// drop-on-full: slow clients miss notifications but never block us
		}
	}
}

func (h *wsHub) closeAll() {
	h.mu.Lock()
	defer h.mu.Unlock()
	for c := range h.clients {
		_ = c.conn.Close()
		delete(h.clients, c)
		close(c.done)
	}
}

// writePump drains c.send and writes each message as a text frame.
func (h *wsHub) writePump(c *wsClient) {
	for {
		select {
		case <-c.done:
			return
		case msg, ok := <-c.send:
			if !ok {
				return
			}
			if err := c.conn.WriteText(msg); err != nil {
				return
			}
		}
	}
}
