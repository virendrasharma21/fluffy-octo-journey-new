#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== Rust: unit + integration + conformance =="
cargo test

echo "== Rust: Criterion bench (quick, warms caches; see target/criterion for full reports) =="
cargo bench --bench serde_roundtrip -- --quick

echo "== Go: unit + bench (short) =="
( cd go && go test -bench=. -benchtime=50ms ./... )

echo "== Node: typecheck + unit =="
npm test

echo "== Python: default markers (excludes performance + e2e subprocess) =="
if [[ -x "${ROOT}/.venv/bin/python" ]]; then
  PY="${ROOT}/.venv/bin/python"
else
  PY="python3"
fi
${PY} -m pip install -e ".[dev,grpc,data,schema]" >/dev/null
${PY} -m pytest tests/python \
  -m "not performance and not e2e" \
  --tb=short -q

echo "== Python: performance (pytest-benchmark; not a regression gate) =="
${PY} -m pytest tests/python/performance -m performance -q

echo "== Optional: E2E subprocess matrix (TRACER_E2E_SUBPROCESS=1) =="
if [[ "${TRACER_E2E_SUBPROCESS:-}" == "1" ]]; then
  ${PY} -m pytest tests/python/e2e -m e2e -q
else
  echo "Skipping (export TRACER_E2E_SUBPROCESS=1 to enable)."
fi

echo "== Optional: buf lint (when installed) =="
if command -v buf >/dev/null 2>&1; then
  ( cd proto && buf lint )
else
  echo "Skipping buf (brew install buf)."
fi

echo "All selected tiers finished."
