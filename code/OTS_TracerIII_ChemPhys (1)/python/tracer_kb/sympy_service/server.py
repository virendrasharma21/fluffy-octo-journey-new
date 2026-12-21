"""HTTP/JSON server wrapping the SymPy rendering service.

Exposes one endpoint:
  POST /render  { "formula": "...", "domain": "..." }
             → RenderResult JSON

The Go pipeline's SympyClient calls this endpoint. HTTP/JSON is used instead
of gRPC to avoid requiring buf/protoc at development time; switching to gRPC
requires only updating sympy_client.go and this server once buf is available.

Start with:
  python -m tracer_kb.sympy_service.server --port 50051
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer

from tracer_kb.sympy_service.renderer import render, GoldenVector, RenderResult

logger = logging.getLogger(__name__)


def _to_dict(result: RenderResult) -> dict:
    """Convert RenderResult to a JSON-serialisable dict."""
    d = dataclasses.asdict(result)
    # golden_vectors contains GoldenVector dataclasses — already dicts via asdict.
    return d


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/render":
            self._send(404, {"error": f"unknown path {self.path}"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            req = json.loads(body)
            formula = req.get("formula", "")
            domain = req.get("domain", "")
            result = render(formula, domain)
            self._send(200, _to_dict(result))
        except Exception as exc:  # noqa: BLE001
            logger.exception("render error")
            self._send(500, {"error": str(exc)})

    def _send(self, code: int, data: dict) -> None:
        payload = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args: object) -> None:  # noqa: N802
        logger.info(fmt, *args)


def serve(port: int) -> None:
    """Start the HTTP rendering server on the given port."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    addr = ("", port)
    server = HTTPServer(addr, _Handler)
    logger.info("SymPy rendering service listening on port %d", port)
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="SymPy rendering service")
    parser.add_argument("--port", type=int, default=50051, help="HTTP port to listen on")
    args = parser.parse_args()
    serve(args.port)


if __name__ == "__main__":
    main()
