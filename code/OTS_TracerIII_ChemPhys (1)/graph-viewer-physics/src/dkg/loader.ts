// DKG snapshot loader + WebSocket client.
//
// Falls back gracefully when the Go server is unavailable by fetching the
// static file that Vite serves from graph-viewer/public/dkg_snapshot.msgpack.
import { decode } from "@msgpack/msgpack";
import type { Snapshot } from "./snapshot";

const DEFAULT_SERVER = "http://localhost:8787";
const DEFAULT_WS = "ws://localhost:8787/ws";
const STATIC_FALLBACK = "/dkg_snapshot.msgpack";

export type SnapshotEvent = {
  event: "snapshot_updated" | "staging_updated" | "log_updated";
  path: string;
  etag: string;
  timestamp: string;
  source?: "main" | "staging";
};

export type SnapshotUpdateCallback = (snap: Snapshot, evt?: SnapshotEvent) => void;

export class DkgStore {
  private snapshot: Snapshot | null = null;
  private etag: string | null = null;
  private callbacks: SnapshotUpdateCallback[] = [];
  private statusCallbacks: ((s: ConnectionStatus) => void)[] = [];
  private ws: WebSocket | null = null;
  private serverAvailable = false;
  private reconnectDelay = 1000;
  private reconnectTimer: number | null = null;
  private disposed = false;

  constructor(private readonly serverBase: string = DEFAULT_SERVER) {}

  async init(): Promise<Snapshot> {
    this.serverAvailable = await this.checkServerHealth();
    const snap = await this.loadSnapshot();
    if (this.serverAvailable) this.connectWebSocket();
    return snap;
  }

  private async checkServerHealth(): Promise<boolean> {
    try {
      const res = await fetch(`${this.serverBase}/health`, {
        method: "GET",
        signal: AbortSignal.timeout(500),
      });
      return res.ok;
    } catch {
      return false;
    }
  }

  async loadSnapshot(): Promise<Snapshot> {
    const url = this.serverAvailable ? `${this.serverBase}/snapshot` : STATIC_FALLBACK;
    const headers: Record<string, string> = {};
    if (this.etag && this.serverAvailable) headers["If-None-Match"] = this.etag;
    const res = await fetch(url, { headers });
    if (res.status === 304 && this.snapshot) return this.snapshot;
    if (!res.ok) throw new Error(`Failed to load DKG snapshot: ${res.status} ${res.statusText}`);
    const newEtag = res.headers.get("ETag");
    if (newEtag) this.etag = newEtag;
    const buf = new Uint8Array(await res.arrayBuffer());
    const decoded = decode(buf) as unknown as Snapshot;
    this.snapshot = decoded;
    return decoded;
  }

  getCurrentSnapshot(): Snapshot | null {
    return this.snapshot;
  }

  onSnapshotUpdate(cb: SnapshotUpdateCallback): () => void {
    this.callbacks.push(cb);
    return () => {
      this.callbacks = this.callbacks.filter((c) => c !== cb);
    };
  }

  onStatusChange(cb: (s: ConnectionStatus) => void): () => void {
    this.statusCallbacks.push(cb);
    cb(this.currentStatus());
    return () => {
      this.statusCallbacks = this.statusCallbacks.filter((c) => c !== cb);
    };
  }

  private currentStatus(): ConnectionStatus {
    if (!this.serverAvailable) return "static";
    if (this.ws && this.ws.readyState === WebSocket.OPEN) return "connected";
    return "disconnected";
  }

  private emitStatus(): void {
    const s = this.currentStatus();
    for (const cb of this.statusCallbacks) cb(s);
  }

  private connectWebSocket(): void {
    if (this.disposed) return;
    try {
      this.ws = new WebSocket(DEFAULT_WS);
    } catch {
      this.scheduleReconnect();
      return;
    }
    this.ws.addEventListener("open", () => {
      this.reconnectDelay = 1000;
      this.emitStatus();
    });
    this.ws.addEventListener("message", (ev) => {
      try {
        const evt = JSON.parse(ev.data as string) as SnapshotEvent;
        if (evt.event === "snapshot_updated" || evt.event === "staging_updated") {
          void this.loadSnapshot().then((snap) => {
            for (const cb of this.callbacks) cb(snap, evt);
          });
        }
      } catch (e) {
        console.warn("DKG ws parse error", e);
      }
    });
    this.ws.addEventListener("close", () => {
      this.emitStatus();
      this.scheduleReconnect();
    });
    this.ws.addEventListener("error", () => {
      // close handler schedules reconnect
    });
  }

  private scheduleReconnect(): void {
    if (this.disposed) return;
    if (this.reconnectTimer !== null) return;
    const delay = Math.min(this.reconnectDelay, 30000);
    this.reconnectTimer = window.setTimeout(() => {
      this.reconnectTimer = null;
      this.reconnectDelay = Math.min(this.reconnectDelay * 2, 30000);
      this.connectWebSocket();
    }, delay);
  }

  async fetchHistory(): Promise<HistoryEntry[]> {
    if (!this.serverAvailable) return [];
    try {
      const res = await fetch(`${this.serverBase}/snapshot/history`);
      if (!res.ok) return [];
      return (await res.json()) as HistoryEntry[];
    } catch {
      return [];
    }
  }

  async fetchHistorical(timestamp: string): Promise<Snapshot | null> {
    if (!this.serverAvailable) return null;
    try {
      const res = await fetch(`${this.serverBase}/snapshot/history/${encodeURIComponent(timestamp)}`);
      if (!res.ok) return null;
      const buf = new Uint8Array(await res.arrayBuffer());
      return decode(buf) as unknown as Snapshot;
    } catch {
      return null;
    }
  }

  async fetchEnrichmentLogIndex(): Promise<LogFileEntry[]> {
    if (!this.serverAvailable) return [];
    try {
      const res = await fetch(`${this.serverBase}/enrichment-log`);
      if (!res.ok) return [];
      return (await res.json()) as LogFileEntry[];
    } catch {
      return [];
    }
  }

  async fetchEnrichmentLogFile(filename: string): Promise<AuditEntry[]> {
    if (!this.serverAvailable) return [];
    try {
      const res = await fetch(`${this.serverBase}/enrichment-log/${encodeURIComponent(filename)}`);
      if (!res.ok) return [];
      const text = await res.text();
      const lines = text.split("\n").filter((l) => l.trim().length > 0);
      return lines.map((l) => JSON.parse(l) as AuditEntry);
    } catch {
      return [];
    }
  }

  async promoteStaging(): Promise<boolean> {
    if (!this.serverAvailable) return false;
    try {
      const res = await fetch(`${this.serverBase}/staging/promote`, { method: "POST" });
      return res.ok;
    } catch {
      return false;
    }
  }

  async discardStaging(): Promise<boolean> {
    if (!this.serverAvailable) return false;
    try {
      const res = await fetch(`${this.serverBase}/staging/discard`, { method: "POST" });
      return res.ok;
    } catch {
      return false;
    }
  }

  dispose(): void {
    this.disposed = true;
    if (this.ws) {
      try {
        this.ws.close();
      } catch {
        /* empty */
      }
      this.ws = null;
    }
    if (this.reconnectTimer !== null) {
      window.clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
  }

  isServerAvailable(): boolean {
    return this.serverAvailable;
  }
}

export type ConnectionStatus = "connected" | "disconnected" | "static";

export type HistoryEntry = {
  timestamp: string;
  etag: string;
  source_sha256: string;
  size_bytes: number;
};

export type LogFileEntry = {
  filename: string;
  pass: number;
  start_timestamp: string;
  entry_count: number;
  size_bytes: number;
};

export type AuditEntry = {
  timestamp: string;
  pass: number;
  node_id: string;
  field: string;
  action: string;
  rag_query?: string;
  rag_chunks?: { chunk_id: string; score: number; text: string }[];
  llm_model?: string;
  llm_temperature?: number;
  prompt_hash?: string;
  prompt_preview?: string;
  response_hash?: string;
  response_preview?: string;
  validation?: { passed: boolean; checks?: { name: string; passed: boolean }[] };
  old_value?: unknown;
  new_value?: unknown;
  cost_usd?: number;
  duration_ms?: number;
  warnings?: string[];
};
