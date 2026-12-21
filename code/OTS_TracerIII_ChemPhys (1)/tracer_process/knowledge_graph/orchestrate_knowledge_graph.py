#!/usr/bin/env python3
"""
Knowledge Graph Pipeline Orchestrator
======================================

End-to-end orchestrator for the TRACER III knowledge-graph pipeline.
Covers every phase (A through J) from the graph_pipeline_report_combined.md.

Dependency graph
----------------
::

    Phase A  (S3 download + local source)
      |                          |
      v                          v
    Phase B  (doc extraction)  Phase F-basic  (Go parser, no enrichment)
      |                          |
      v                          |
    Phase C  (vector store)      |
      |                          |
      v                          |
    Phase D  (enrichment) <------+
      |
      v
    Phase E  (ghost protocol)
      |
      v
    Phase F-enriched  (re-run parser with enrichment bridge)
      |          |
      v          v
    Phase G    Phase H
      |          |
      +----+-----+
           |
           v
         Phase I  (artifact assembly + copy to viewer)
           |
           v
         Phase J  (TypeScript viewer / static HTML)

Every intermediate file is CREATED by a phase -- nothing is assumed to
pre-exist except the raw sources listed in config_knowledge_graph.json["sources"].

Usage (CLI)
-----------
::

    python orchestrate_knowledge_graph.py build                      # full pipeline A-J
    python orchestrate_knowledge_graph.py build --phase F            # single phase
    python orchestrate_knowledge_graph.py build --from-phase F       # F through J
    python orchestrate_knowledge_graph.py status                     # show which artifacts exist
    python orchestrate_knowledge_graph.py serve                      # start viewer dev server
    python orchestrate_knowledge_graph.py serve --build              # build static HTML then serve
    python orchestrate_knowledge_graph.py list                       # list all equations
    python orchestrate_knowledge_graph.py list --domain equity_valuation
    python orchestrate_knowledge_graph.py search "black scholes"
    python orchestrate_knowledge_graph.py detail calculate_black_scholes_call
    python orchestrate_knowledge_graph.py select func1 func2 --stack 0
    python orchestrate_knowledge_graph.py merge --stacks-file s.json # merge stacks -> markdown
    python orchestrate_knowledge_graph.py metrics calculate_dcf_valuation

Usage (Python API)
------------------
::

    from orchestrate_knowledge_graph import KnowledgeGraphPipeline

    pipe = KnowledgeGraphPipeline()
    pipe.build()                         # run full pipeline
    pipe.load_data()                     # load created artifacts
    pipe.select(["func_a", "func_b"])
    md = pipe.export("out.md")           # topo-sorted markdown
"""

from __future__ import annotations

import argparse
import collections
import copy
import datetime
import json
import logging
import os
import platform
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

LOG = logging.getLogger("kg_pipeline")
_handler = logging.StreamHandler(sys.stderr)
_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
LOG.addHandler(_handler)
LOG.setLevel(logging.INFO)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

_SELF_DIR = Path(__file__).resolve().parent

# Ordered list of all pipeline phases and their human-readable names.
PHASE_ORDER = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
PHASE_NAMES = {
    "A": "Raw Inputs (S3 download)",
    "B": "Document Extraction & RAG Index",
    "C": "Vector Store & Retrieval Infrastructure",
    "D": "Variable Enrichment (LLM + RAG)",
    "E": "Ghost Protocol (Hidden Constraint Discovery)",
    "F": "Graph IR Generation (Go Parser + Enrichment Bridge)",
    "G": "Constraint Graph Construction (Go Builder)",
    "H": "Rust Graph Analysis",
    "I": "Artifact Assembly (merge + copy to viewer)",
    "J": "TypeScript Viewer",
}
DETERMINISTIC = {"F", "G", "H", "I", "J"}
NON_DETERMINISTIC = {"B", "C", "D", "E"}


def _resolve_project_root(cfg: dict[str, Any]) -> Path:
    explicit = cfg.get("project_root", "")
    if explicit:
        return Path(explicit).resolve()
    return _SELF_DIR.parent


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    if config_path is None:
        config_path = _SELF_DIR / "config_knowledge_graph.json"
    config_path = Path(config_path).resolve()
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")
    with open(config_path, encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg["_root"] = _resolve_project_root(cfg)
    return cfg


def _p(cfg: dict[str, Any], *rel_parts: str) -> Path:
    """Resolve a relative path against project root."""
    return (cfg["_root"] / Path(*rel_parts)).resolve()


def _artifact(cfg: dict[str, Any], phase: str, key: str) -> Path:
    """Resolve an artifact path: config['artifacts'][phase][key] -> absolute."""
    rel = cfg["artifacts"][f"phase_{phase}"][key]
    return _p(cfg, rel)


def _script(cfg: dict[str, Any], key: str) -> Path:
    return _p(cfg, cfg["scripts"][key])


def _source(cfg: dict[str, Any], key: str) -> Path:
    return _p(cfg, cfg["sources"][key])


# ═══════════════════════════════════════════════════════════════════════════
# Subprocess helper
# ═══════════════════════════════════════════════════════════════════════════

def _run(
    cmd: list[str] | str,
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    check: bool = True,
    shell: bool = False,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    merged_env = {**os.environ, **(env or {})}
    display = cmd if isinstance(cmd, str) else " ".join(cmd)
    LOG.info("RUN  %s  (cwd=%s)", display, cwd)
    result = subprocess.run(
        cmd, cwd=str(cwd) if cwd else None, env=merged_env,
        capture_output=True, text=True, check=False, shell=shell,
        timeout=timeout,
    )
    if result.stdout.strip():
        LOG.debug("STDOUT:\n%s", result.stdout[:4000])
    if result.stderr.strip():
        # Many tools write progress to stderr — show at info for non-errors
        level = logging.WARNING if result.returncode != 0 else logging.DEBUG
        LOG.log(level, "STDERR:\n%s", result.stderr[:4000])
    if check and result.returncode != 0:
        LOG.error("FAILED (rc=%d): %s\n%s", result.returncode, display, result.stderr[:4000])
        result.check_returncode()
    return result


def _exists(path: Path) -> bool:
    """Check file/dir existence and log."""
    ok = path.exists()
    LOG.debug("  exists? %-5s  %s", ok, path)
    return ok


def _ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def _has_tool(name: str) -> bool:
    """Check whether a CLI tool (go, cargo, rustc, …) is on PATH."""
    return shutil.which(name) is not None


def _force_recompute(cfg: dict[str, Any], phase: str) -> bool:
    """Return True if config says to force-recompute this phase."""
    return cfg.get("force_recompute", {}).get(f"phase_{phase}", False)


def _backup_file(path: Path) -> Path | None:
    """Rename an existing file by inserting _YYYY-MM-DD before the extension.

    Example: foo.json -> foo_2026-04-26.json
    Returns the backup path, or None if the file didn't exist.
    """
    if not path.exists():
        return None
    today = datetime.date.today().isoformat()  # e.g. 2026-04-26
    backup = path.with_name(f"{path.stem}_{today}{path.suffix}")
    # If backup already exists (ran twice same day), add a counter
    counter = 1
    while backup.exists():
        backup = path.with_name(f"{path.stem}_{today}_{counter}{path.suffix}")
        counter += 1
    LOG.info("Backing up %s -> %s", path.name, backup.name)
    shutil.copy2(str(path), str(backup))
    return backup


def _backup_dir(path: Path) -> Path | None:
    """Copy an existing directory with _YYYY-MM-DD appended to the name.

    Example: lancedb/ -> lancedb_2026-04-26/
    Returns the backup path, or None if the directory didn't exist.
    """
    if not path.exists():
        return None
    today = datetime.date.today().isoformat()
    backup = path.with_name(f"{path.name}_{today}")
    counter = 1
    while backup.exists():
        backup = path.with_name(f"{path.name}_{today}_{counter}")
        counter += 1
    LOG.info("Backing up dir %s -> %s", path.name, backup.name)
    shutil.copytree(str(path), str(backup))
    return backup


def _phase_artifacts(cfg: dict[str, Any], phase: str) -> list[Path]:
    """Return all artifact paths for a phase."""
    arts = cfg.get("artifacts", {}).get(f"phase_{phase}", {})
    return [_p(cfg, rel) for rel in arts.values()]


def _all_phase_artifacts_exist(cfg: dict[str, Any], phase: str) -> bool:
    """Return True if every artifact for the phase exists on disk."""
    paths = _phase_artifacts(cfg, phase)
    return bool(paths) and all(p.exists() for p in paths)


def _backup_phase_artifacts(cfg: dict[str, Any], phase: str) -> None:
    """Backup all existing artifacts for a phase before recompute."""
    for path in _phase_artifacts(cfg, phase):
        if path.is_dir():
            _backup_dir(path)
        elif path.is_file():
            _backup_file(path)


def _should_skip_phase(cfg: dict[str, Any], phase: str) -> bool:
    """Return True if the phase should be skipped (outputs exist and no force).

    If force_recompute is set, backs up existing artifacts and returns False.
    """
    if _force_recompute(cfg, phase):
        _backup_phase_artifacts(cfg, phase)
        return False
    if _all_phase_artifacts_exist(cfg, phase):
        LOG.info("Phase %s: all outputs exist, skipping (set force_recompute.phase_%s=true to recompute)", phase, phase)
        return True
    return False


# ═══════════════════════════════════════════════════════════════════════════
# Service lifecycle (sidecar, Go fan-out)
# ═══════════════════════════════════════════════════════════════════════════

class ServiceManager:
    """Start / health-check / stop long-running helper services."""

    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self._procs: dict[str, subprocess.Popen[str]] = {}

    def _health_ok(self, url: str, retries: int = 8, delay: float = 1.5) -> bool:
        for i in range(retries):
            try:
                resp = urllib.request.urlopen(url, timeout=3)
                if resp.status == 200:
                    return True
            except (urllib.error.URLError, OSError):
                pass
            time.sleep(delay)
        return False

    def start_retriever_sidecar(self) -> None:
        if "sidecar" in self._procs and self._procs["sidecar"].poll() is None:
            return
        svc = self.cfg["services"]["retriever_sidecar"]
        port = svc["port"]
        script = _script(self.cfg, "retriever_sidecar")
        LOG.info("Starting retriever sidecar on port %d ...", port)
        self._procs["sidecar"] = subprocess.Popen(
            [sys.executable, str(script), "--port", str(port)],
            cwd=str(self.cfg["_root"]),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        if not self._health_ok(svc["health_url"]):
            LOG.warning("Sidecar health check failed — may not be ready")

    def start_go_rag_fanout(self) -> None:
        if "go_rag" in self._procs and self._procs["go_rag"].poll() is None:
            return
        svc = self.cfg["services"]["go_rag_fanout"]
        go_root = _p(self.cfg, self.cfg["go"]["module_root"])
        LOG.info("Starting Go RAG fan-out on port %d ...", svc["port"])
        self._procs["go_rag"] = subprocess.Popen(
            ["go", "run", "./tracer_kb/cmd/dkg_rag/main.go"],
            cwd=str(go_root),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        if not self._health_ok(svc["health_url"]):
            LOG.warning("Go RAG fan-out health check failed — may not be ready")

    def stop_all(self) -> None:
        for name, proc in self._procs.items():
            if proc.poll() is None:
                LOG.info("Stopping %s (PID %d) ...", name, proc.pid)
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
        self._procs.clear()

    def ensure_services_for_phase(self, phase: str) -> None:
        """Start the services required by a given phase."""
        if phase in ("C", "D", "E"):
            self.start_retriever_sidecar()
        if phase in ("D",):
            self.start_go_rag_fanout()


# ═══════════════════════════════════════════════════════════════════════════
# API key validation
# ═══════════════════════════════════════════════════════════════════════════

def _check_api_keys(cfg: dict[str, Any], phase: str) -> list[str]:
    """Return list of missing env vars required for *phase*.  Empty = OK."""
    required = cfg.get("api", {}).get("required_env_vars", {}).get(f"phase_{phase}", [])
    return [v for v in required if not os.environ.get(v)]


# ═══════════════════════════════════════════════════════════════════════════
# Build Pipeline — Phases A through I
# ═══════════════════════════════════════════════════════════════════════════

class BuildPipeline:
    """Creates every intermediate artifact from scratch.

    Each ``phase_X()`` method:
    1. Verifies prerequisites (outputs of prior phases).
    2. Checks API keys for non-deterministic phases.
    3. Runs the appropriate commands/scripts.
    4. Returns the primary output path(s).
    """

    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.root: Path = cfg["_root"]
        self.services = ServiceManager(cfg)

    def _go_root(self) -> Path:
        return _p(self.cfg, self.cfg["go"]["module_root"])

    def _go_binary(self) -> Path:
        """Resolve the Go binary, checking both with and without .exe on Windows."""
        p = _p(self.cfg, self.cfg["go"]["binary"])
        if platform.system() == "Windows":
            p_exe = p.with_suffix(".exe")
            # Prefer the .exe version, but fall back to the name as-is
            # (the pre-built binary may have been cross-compiled without .exe)
            if p_exe.exists():
                return p_exe
            if p.exists():
                return p
            # Neither exists yet — return .exe so Go builds it correctly
            return p_exe
        return p

    # -- Phase A: Raw Inputs ------------------------------------------------

    def phase_A(self) -> Path:
        """Download RAG checkpoints from S3 and verify the Python source exists.

        Creates: data/rag_checkpoints/ (synced from S3)
        Requires: AWS CLI configured, financial_functions.py present locally.


        Phase A is fully deterministic. It does two things:
        1. Check a local file exists (financial_functions.py) — deterministic
        2. aws s3 sync — deterministic (same S3 contents always produce the
        same local files; sync is a byte-level copy, no LLM, no embeddings, no
        randomness)

        """
        LOG.info("=== Phase A: Raw Inputs (S3 download) ===")
        if _should_skip_phase(self.cfg, "A"):
            return _artifact(self.cfg, "A", "rag_checkpoints_dir")

        # S3 sync — command template from config
        s3_cfg = self.cfg["sources"]
        bucket = s3_cfg["s3_bucket"]
        prefix = s3_cfg["s3_rag_prefix"]
        local_dir = _artifact(self.cfg, "A", "rag_checkpoints_dir")
        local_dir.mkdir(parents=True, exist_ok=True)

        # Always run s3 sync — it is incremental (only downloads missing/changed files)
        cmd_tpl = s3_cfg["s3_sync_command"]
        cmd = cmd_tpl.format(bucket=bucket, prefix=prefix, local_dir=local_dir)
        existing_before = len(list(local_dir.glob("*.json")))
        LOG.info("S3 sync s3://%s/%s -> %s  (%d local files before sync)",
                 bucket, prefix, local_dir, existing_before)
        result = _run(cmd, cwd=self.root, shell=True, check=False)
        existing_after = len(list(local_dir.glob("*.json")))
        if result.returncode != 0:
            LOG.warning("S3 sync had errors (rc=%d) — some files may have failed to download. "
                        "Continuing since the Python source exists.", result.returncode)
        LOG.info("S3 sync done: %d files before, %d files after", existing_before, existing_after)
        LOG.info("Phase A complete.  RAG checkpoints: %s", local_dir)
        return local_dir

    # -- Phase B: Document Extraction & RAG Index ---------------------------

    def phase_B(self) -> Path:
        """Extract documents and build rag_index.json.
        Creates: rag_index.json
        Requires: Phase A (rag_checkpoints/ + OPENROUTER_API_KEY + GOOGLE_GEMINI_API_KEY)

        NON-DETERMINISTIC (Gemini vision OCR + Qwen3 embeddings)
        How deterministic is it?
        Not fully. It's more deterministic than before, but
        still not guaranteed bitwise identical across runs
        because:

        1. Gemini seed: 42 + temperature: 0 — Google
        documents this as "best effort" determinism, not
        strict. Server-side GPU non-determinism can still
        cause slight variations in OCR output.
        2. Qwen3 seed: 42 — The OpenRouter embedding API may
        or may not honor the seed parameter. Embedding
        models have inherent floating-point non-determinism
        from GPU parallelism.

        So the phase is now practically near-deterministic
        (you'll get very similar results across runs), but
        not bitwise deterministic. For true determinism,
        use force_recompute.phase_B = false in config_knowledge_graph.json.
        """
        LOG.info("=== Phase B: Document Extraction & RAG Index ===")
        if _should_skip_phase(self.cfg, "B"):
            return _artifact(self.cfg, "B", "rag_index")

        missing = _check_api_keys(self.cfg, "B")
        if missing:
            raise EnvironmentError(f"Phase B requires env vars: {missing}")

        # B1: extract_documents.py
        """
        extract_documents.py doesn't create any files.
        It's a library module, not a standalone script.
        
        It exposes async def process_pdf() which is an  
        async generator — it yields extracted blocks
        (dicts with text, page number, block type,      
        formula density) one at a time to the caller. It
        writes nothing to disk.
        
        The caller — build_rag.py — is what collects
        those blocks, chunks them, embeds them, and
        saves the output to the --output path (the
        rag_index.json file), with optional per-PDF
        checkpoints in --checkpoint-dir.
        """
        _run([sys.executable, str(_script(self.cfg, "extract_documents"))], cwd=self.root)

        # B2: build_rag.py -> rag_index.json
        _run([sys.executable, str(_script(self.cfg, "build_rag"))], cwd=self.root)

        out = _artifact(self.cfg, "B", "rag_index")
        if not _exists(out):
            raise RuntimeError(f"Phase B failed to create {out}")
        LOG.info("Phase B complete: %s", out)
        return out

    # -- Phase C: Vector Store Build ----------------------------------------

    def phase_C(self) -> Path:
        """Build LanceDB vector store from rag_index.json + IR.

        Creates: lancedb/ directory with 14+ tables
        Requires: Phase B (rag_index.json) + Phase F-basic (finance_graph_ir.json)
        NON-DETERMINISTIC (Qwen3 embeddings for new tables)
        How deterministic is it?
        near-deterministic, not
        guaranteed bitwise identical. The Qwen3 embedding
        API may or may not honor the seed, and GPU
        floating-point non-determinism remains.
        However, Phase C has one advantage over B: no LLM
        generative calls and no async ordering issues. The
        only non-determinism source is the embedding API. So
        it's closer to deterministic than B.

        description:
        ------------
        ● Phase C runs build_vector_store.py, which creates
          the LanceDB persistent vector store — the retrieval
          infrastructure that Phases D and E query to find
          relevant information.

          - It basically builds the connection between the equations and their relevant rag chunks

          What does lancedb does:
              LanceDB is a vector database. It stores data rows
              alongside embedding vectors (arrays of floats) and
              lets you query by similarity — "find the 10 rows
              whose embedding is closest to this query embedding"
              using cosine distance.

              In this project it works like this:

              1. Store: Phase C writes ~813 function descriptions,
               ~2325 params, etc., each with a 4096-dim Qwen3
              embedding vector
              2. Query: Phase D/E embed a query string (e.g.
              "risk-free rate") into the same vector space, then
              ask LanceDB: "which stored rows are most similar?"
              3. Return: LanceDB returns the top-k nearest
              neighbors ranked by cosine similarity


          Phase C step by step:
          --------------------
          1. Opens/creates lancedb/ directory at the project
          root
          2. Drops and rebuilds 4 data tables (each with
          embeddings):

          Table: chunks
          Source file: rag_index.json (Phase B)
          Rows: All document chunks from PDFs
          What gets embedded: Nothing — reuses embeddings
            already computed in Phase B
          API cost: $0
          ────────────────────────────────────────
          Table: functions
          Source file: finance_graph_ir.json (Phase F)
          Rows: ~813 equations
          What gets embedded: "{func_name}: {description}
            Formula: {formula}"
          API cost: ~$0.02
          ────────────────────────────────────────
          Table: variables - optional (if variable_enrichment_with_rag.json exists)
          Source file: variable_enrichment_with_rag.json
          (Phase
            D)
          Rows: All variable candidates
          What gets embedded: "{canonical_name}
            ({economic_type}, {source_type})"
          API cost: ~$0.01
          ────────────────────────────────────────
          Table: params - optional (if variable_enrichment_with_rag.json exists)
          Source file: variable_enrichment_with_rag.json
          (Phase
            D)
          Rows: ~2325 param slots
          What gets embedded: "{canonical_name}
            ({economic_type}): {precise_description}"
          API cost: ~$0.10



          3. Creates 8 empty scaffold tables (schemas only,
          filled by later phases):
          ---------------------
          ┌───────────────┬──────┬────────────────────────┐
          │               │ Fill │                        │
          │     Table     │ ed   │        Purpose         │
          │               │  by  │                        │
          ├───────────────┼──────┼────────────────────────┤
          │               │ Phas │ Hidden constraints     │
          │ ghost_nodes   │ e E  │ discovered by ghost    │
          │               │      │ protocol               │
          ├───────────────┼──────┼────────────────────────┤
          │               │ Phas │ Source citations       │
          │ citations     │ e E  │ linking enrichment to  │
          │               │      │ textbook passages      │
          ├───────────────┼──────┼────────────────────────┤
          │               │ Phas │ LLM-generated formal   │
          │ panel_content │ e E  │ definitions, use       │
          │               │      │ cases, common errors   │
          ├───────────────┼──────┼────────────────────────┤
          │ grounding_qa  │ Phas │ Grounding quality      │
          │               │ e E  │ scores per param       │
          ├───────────────┼──────┼────────────────────────┤
          │ cross_validat │ Phas │ Cross-validation       │
          │ ion           │ e E  │ verdicts and fix       │
          │               │      │ suggestions            │
          ├───────────────┼──────┼────────────────────────┤
          │ source_extrac │ Phas │ Extracted formulas/def │
          │ ts            │ e E  │ initions/tables from   │
          │               │      │ textbooks              │
          ├───────────────┼──────┼────────────────────────┤
          │ golden_vector │ Futu │ Test vectors for       │
          │ s             │ re   │ formula verification   │
          ├───────────────┼──────┼────────────────────────┤
          │ novel_equatio │ Futu │ Equations found in     │
          │ ns            │ re   │ textbooks but not in   │
          │               │      │ the Python source      │
          └───────────────┴──────┴────────────────────────┘

          4. Records provenance — logs which input files were
          used and how many rows were written

          How embedding works

          - Each text is prefixed with "Instruct: Represent
          this financial concept for retrieval\nDocument: "
          (the instruction prefix Qwen3 expects)
          - Texts are embedded in batches of 32 via Qwen3-8B
          on OpenRouter
          - Each embedding is a 4096-dimensional float32
          vector
          - Stored in PyArrow columnar format inside LanceDB

          The bootstrap problem

          - chunks and functions tables are always available
          (they depend on Phase B and F, which run before D)
          - variables and params tables only get built if
          Phase D has already run — if
          variable_enrichment_with_rag.json doesn't exist,
          those tables are skipped with a warning

          This is why the 3-round cycle matters:
          - C₁ (round 1): builds chunks + functions only — no
          variables/params
          - C₂ (round 2): builds all 4 tables — D₁'s
          enrichment is now available, and F₂'s is more enriched (not yet to the fullest, as D is not to the fullest)
          - C₃ (round 3): rebuilds all 4 tables with D₂'s
          improved enrichment and F₃'s richer function
          descriptions
        """
        LOG.info("=== Phase C: Vector Store & Retrieval Infrastructure ===")
        if _should_skip_phase(self.cfg, "C"):
            return _artifact(self.cfg, "C", "lancedb_dir")

        missing = _check_api_keys(self.cfg, "C")
        if missing:
            raise EnvironmentError(f"Phase C requires env vars: {missing}")

        rag_index = _artifact(self.cfg, "B", "rag_index")
        if not _exists(rag_index):
            raise FileNotFoundError(f"Phase C needs rag_index.json from Phase B: {rag_index}")

        _run([sys.executable, str(_script(self.cfg, "build_vector_store"))], cwd=self.root)

        out = _artifact(self.cfg, "C", "lancedb_dir")
        if not _exists(out):
            raise RuntimeError(f"Phase C failed to create {out}")
        LOG.info("Phase C complete: %s", out)
        return out

    # -- Phase D: Variable Enrichment ---------------------------------------

    def phase_D(self) -> Path:
        """Enrich equations with LLM + RAG.

        Creates: variable_enrichment.json, variable_enrichment_with_rag.json, batch_queries.json
        Requires: Phase F-basic (finance_graph_ir.json), Phase B (rag_index.json),
                  Phase C (lancedb/), retriever sidecar running, Go RAG fan-out running
        NON-DETERMINISTIC (Claude + RAG)
        set temperature to 0 (default) and seed to 42. same fix as for phases B and C.


        ● The full description of Phase D:
          ---
          Phase D: Variable Enrichment (LLM + RAG)

          Phase D takes the raw equation IR (from Phase F) and enriches every
          equation's parameters with structured metadata using Claude + RAG retrieval.
          It runs in two steps.

          ---
          D1: Go Enrichment (go run ./tracer_kb/cmd/enrich)

          Inputs:
          - finance_graph_ir.json (Phase F) — 813 equations with params, formulas,
          edges
          - rag_index.json (Phase B) — embedded textbook chunks
          - batch_queries.json — pre-computed query embeddings per batch

          What it does step by step:

          1. Load IR — parses all 813 equations, their params, edges, and layers
          2. Load RAG index — loads all textbook chunks with their embeddings into
          memory
          3. Load query index — pre-computed embedding vectors per batch (one batch =
          one domain/subdomain group)
          4. Build batches — groups equations by domain/subdomain (e.g. all equity
          valuation functions together)
          5. For each batch (5 concurrent workers):
            - Check if checkpoint exists (resume on crash)
            - Use the batch's query embedding to search RAG index via cosine similarity
           → top-k textbook passages
            - Build an LLM prompt containing: the equations, their params, formulas,
          computation steps, and the RAG passages
            - Call Claude (temperature=0) with a system prompt asking it to produce
          structured JSON for each function:
                - function_context — what this function does in the financial domain
              - Per-param enrichment:
                    - precise_description — what the param really means
                - canonical_names — standard names (e.g. "risk-free rate", "rf", "r_f")
                - source_type — market_observable / contractual / derived /
          model_parameter
                - economic_type — rate / price / ratio / count / time / etc.
                - is_not — confusion pairs (what this param is NOT)
                - valid_range / edge_range — numeric bounds
                - invalid_conditions — when the param makes no sense
              - implicit_constraints — hidden rules (e.g. "rates must be annualized")
              - edge_case_behavior — what happens at boundaries
            - Save checkpoint per batch (allows resume)
          6. Merge all checkpoints into a single variable_enrichment.json:
            - Deduplicate variables across functions by canonical name → build
          variable_candidates list
            - Compute orbit (graph distance from leaves) and leaf status
            - Build variable_dag — FEEDS_INTO edges between functions via shared
          variables
            - Record defining_equations — which function computes which variable

          Output: variable_enrichment.json — 813 enriched functions + deduplicated
          variable universe + DAG

          ---
          D2: RAG Augmentation (scripts/enrich_cases_with_rag.py)

          Inputs:
          - RLVR test cases (from data/rlvr/)  - examples to instruct how to execute (yeses and nos)
          - LanceDB vector store (Phase C) via retriever sidecar (port 8790)

          What it does:

          1. For each test case, for each equation in the ground truth steps:
            - Query the retriever for relevant textbook passages ("{human_name} formula
           calculation definition financial")
            - Score and extract the best passages (by keyword relevance to the equation
           name)
            - Collect formula quotes and convention notes
          2. For each input variable:
            - Query the retriever for definitions ("{var_name} definition meaning
          finance")
            - Extract the best definition passage
          3. Inject a "Reference Materials" section into the test case prompt with:
            - Key term definitions with citations
            - Relevant textbook passages with source citations

          Output: variable_enrichment_with_rag.json — the enrichment augmented with
          grounded textbook citations

          ---
          Why Phase D matters

          Phase D transforms the raw IR from Phase F (which only has whatever metadata
          the Go parser extracted from Python docstrings) into a structured, grounded
          variable universe. Without D:
          - Params are just name + desc from docstrings
          - No canonical names, no confusion pairs, no valid ranges
          - No cross-function variable deduplication
          - No textbook-grounded citations

        """
        LOG.info("=== Phase D: Variable Enrichment (LLM + RAG) ===")
        if _should_skip_phase(self.cfg, "D"):
            return _artifact(self.cfg, "D", "variable_enrichment_with_rag")

        missing = _check_api_keys(self.cfg, "D")
        if missing:
            raise EnvironmentError(f"Phase D requires env vars: {missing}")

        ir = _artifact(self.cfg, "F", "finance_graph_ir")
        if not _exists(ir):
            raise FileNotFoundError(f"Phase D needs finance_graph_ir.json from Phase F: {ir}")

        # Start services
        """
          D1 (line 817-824): Runs the Go enrich
          command — calls Claude (temperature=0) with
          RAG context to produce structured enrichment
           for all 813 equations. Creates
          variable_enrichment.json.
        
          D2 (line 826-832): Runs
          enrich_cases_with_rag.py — takes D1's
          output, queries the LanceDB vector store via
           the retriever sidecar to add textbook
          citations and grounded references. Creates
          variable_enrichment_with_rag.json.
        
          D1 does the heavy LLM work (param
          classification, canonical names,
          constraints). D2 adds RAG-sourced textbook
          quotes on top.
        """

        self.services.ensure_services_for_phase("D")

        # D0: Embed batch queries -> batch_queries.json
        batch_queries = _artifact(self.cfg, "D", "batch_queries")
        _run([
            sys.executable, str(_script(self.cfg, "embed_queries")),
            "--ir", str(ir),
            "--output", str(batch_queries),
        ], cwd=self.root)
        if not _exists(batch_queries):
            raise RuntimeError(f"Phase D failed to create {batch_queries}")
        LOG.info("Phase D complete: %s", batch_queries)


        # D1: Go enrichment -> variable_enrichment.json
        go_root = self._go_root()
        rag_index = _artifact(self.cfg, "B", "rag_index")

        cmd_tpl = self.cfg["go"]["commands"]["enrich"]
        cmd = cmd_tpl.format(ir=ir, rag_index=rag_index, queries=batch_queries)
        _run(cmd, cwd=go_root, shell=True)

        # D2: RAG augmentation -> variable_enrichment_with_rag.json
        ve = _artifact(self.cfg, "D", "variable_enrichment")
        ve_with_rag = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        _run([
            sys.executable, str(_script(self.cfg, "enrich_cases_with_rag")),
            "--cases", str(ve),
            "--output", str(ve_with_rag),
        ], cwd=self.root)

        out = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        if not _exists(out):
            raise RuntimeError(f"Phase D failed to create {out}")
        LOG.info("Phase D complete: %s", out)
        return out

    # -- Phase E: Ghost Protocol --------------------------------------------

    def phase_E(self) -> Path:
        """
        Phase E discovers constraints that are true about the domain but
        never explicitly stated in the equation source code.
        These become NEVER_STATED nodes in the constraint graph —
        ----------------------------------------------------------
        the model must satisfy them without being told they exist.
        -----------------------------------------------------------
        Phase E  discovers hidden constraints via 5 ghost passes + merge.
        Creates: data/ghost_enrichment/ghost_pass{1-5}.json + ghost_nodes.json
        Requires: Phase D (variable_enrichment_with_rag.json), Phase C (lancedb/)
        NON-DETERMINISTIC (Claude + Qwen3 embeddings)

        Phase E is what makes TRACER's training data harder than simple Q&A.
        The ghost nodes become NEVER_STATED constraints in the final
        constraint graph — they're graded in the rubric but never appear in
        the scenario text. A model trained on this data must learn to infer
        implicit domain knowledge, not just follow instructions.


        Phase E has the same categories of non-determinism as B/C/D. From
        the earlier analysis:

          ┌────────────────────┬────────────────────┬────────────────────┐
          │       Source       │       Where        │        Fix         │
          ├────────────────────┼────────────────────┼────────────────────┤
          │                    │ ghost_protocol.py  │                    │
          │ Qwen3 embeddings   │ _embed(),          │ Add "seed": 42 to  │
          │ (no seed)          │ ghost_pass3,       │ embedding payloads │
          │                    │ ghost_pass4        │                    │
          ├────────────────────┼────────────────────┼────────────────────┤
          │ Claude LLM calls   │ All passes         │ Already            │
          │                    │                    │ temperature: 0     │
          ├────────────────────┼────────────────────┼────────────────────┤
          │                    │                    │ Replace with       │
          │ ThreadPoolExecutor │ ghost_protocol.py  │ executor.map() to  │
          │  + as_completed()  │ pass 2 and pass 6  │ preserve           │
          │                    │                    │ submission order   │
          ├────────────────────┼────────────────────┼────────────────────┤
          │                    │ ghost_pass2,       │ Set                │
          │ Dict/set iteration │ ghost_pass3,       │ PYTHONHASHSEED=0   │
          │  order             │ ghost_pass5,       │ or sort before     │
          │                    │ ghost_merge        │ iterating          │
          ├────────────────────┼────────────────────┼────────────────────┤
          │ sorted()           │ ghost_pass1        │ Add secondary sort │
          │ tie-breaking       │ (collision scores) │  key (e.g.         │
          │                    │                    │ alphabetical)      │
          └────────────────────┴────────────────────┴────────────────────┘

        Same fixes as the other phases — seed: 42 on embeddings,
        deterministic ordering instead of as_completed, and
        PYTHONHASHSEED=0. The LLM side is already handled.

        Phase E is now near-deterministic but not
        guaranteed:

        - Claude LLM calls — temperature=0 (already set), but no strict
        guarantee from the API
        - Qwen3 embeddings — seed=42 added (best effort)
        - ThreadPoolExecutor ordering — fixed (no more as_completed)
        - Dict/set iteration — still depends on PYTHONHASHSEED
        - Sorted tie-breaking — some calls lack secondary keys

        Phase E is heavier than the others (11 scripts, multiple LLM +
        embedding calls per pass), so it has more surface area for drift.
        But the same "near-deterministic, cache for true determinism"
        conclusion applies.
        """
        LOG.info("=== Phase E: Ghost Protocol (Hidden Constraint Discovery) ===")
        if _should_skip_phase(self.cfg, "E"):
            return _artifact(self.cfg, "E", "ghost_nodes_merged")

        missing = _check_api_keys(self.cfg, "E")
        if missing:
            raise EnvironmentError(f"Phase E requires env vars: {missing}")

        enrichment = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        if not _exists(enrichment):
            raise FileNotFoundError(f"Phase E needs enrichment from Phase D: {enrichment}")

        self.services.ensure_services_for_phase("E")

        # E1: Ghost protocol 6 passes -
        #   Ground the enrichment in textbook sources (citations, QA scores, panel content)
        #   and discover ghost nodes (missing concepts, regime conditions).
        """
          Stage 1: ghost_protocol.py passes 1-6

          These run against LanceDB (Phase C) and the enrichment (Phase D):
        
          Pass: 1
          Name: Citation Grounding
          What it discovers: Embeds each param description, retrieves top-3 RAG
          chunks, attaches citations (cosine sim > 0.6). Writes to LanceDB
          citations + params tables.
          ────────────────────────────────────────
          Pass: 2
          Name: Ghost Node Discovery
          What it discovers: Per domain batch, Claude identifies textbook
          concepts implied but absent from the equation corpus. Creates
          ghost nodes with embeddings.
          ────────────────────────────────────────
          Pass: 3
          Name: Term Disambiguation
          What it discovers: Top-20 collision params (same name, different
          meaning across functions) clustered by distinct economic meaning.
          Creates TERM_DISTINCTION entries.
          ────────────────────────────────────────
          Pass: 4
          Name: QA Grounding Score
          What it discovers: Cosine score per param vs best RAG chunk. 
          Writes grounding_qa table + qa_report.json.
          ────────────────────────────────────────
          Pass: 5
          Name: Regime Activation Graph
          What it discovers: Extracts conditional activations + regime
          constraints into a directed activation graph.
          ────────────────────────────────────────
          Pass: 6
          Name: LLM-Perfected Panel Content
          What it discovers: Grounded formal_definition, use_case,
          common_errors, exception_cases with citations per field. 
          Writes panel_content table.
        """
        ghost_script = _script(self.cfg, "ghost_protocol")
        for pass_num in range(1, 7):
            LOG.info("Running ghost_protocol.py --pass %d ...", pass_num)
            _run(
                [sys.executable, str(ghost_script), "--pass", str(pass_num)],
                cwd=self.root,
            )

        # E2-E6: Standalone ghost passes -
        #   Create typed ghost nodes — term distinctions, branch conditions, textbook-only concepts,
        #   implicit constraints, and confusion traps.
        #   Each pass targets a specific kind of hidden knowledge.
        """
          Stage 2: Standalone ghost passes 1-5

          These are separate, more focused scripts that build on Stage 1's outputs:
        
          Script: ghost_pass1_term_distinction.py
          Ghost node type: TERM_DISTINCTION
          What it does: For params with name collisions across 10+ functions,
          clusters distinct economic meanings, grounds each in textbook
          citations via Claude.
          ────────────────────────────────────────
          Script: ghost_pass2_regimes.py
          Ghost node type: BRANCH_CONDITION
          What it does: Parses if/elif conditions from all 803 functions'
          implementation code, groups semantically similar conditions,
          classifies each group with Claude.
          ────────────────────────────────────────
          Script: ghost_pass3_concepts.py
          Ghost node type: GHOST_CONCEPT
          What it does: Per domain, queries top-20 textbook passages from
          LanceDB, asks Claude to identify canonical financial concepts in
          textbooks that have no corresponding function in the corpus.
          ────────────────────────────────────────
          Script: ghost_pass4_constraints.py
          Ghost node type: CONSTRAINT
          What it does: Extracts ~2851 implicit constraints from enrichment,
          embeds with Qwen3, clusters by cosine similarity (threshold 0.85),
          Claude writes canonical constraint statements for clusters with 3+
          bound functions. Types: mathematical, convention, instrument_scope,
          regime, joint_parameter, precondition.
          ────────────────────────────────────────
          Script: ghost_pass5_traps.py
          Ghost node type: CONFUSION_TRAP
          What it does: Extracts all is_not fields from enrichment (8,700+
          entries), groups by (param_key, is_not_value), for groups with 2+
          bound functions Claude writes canonical disambiguation statements.
        """
        for pass_key in ("ghost_pass1", "ghost_pass2", "ghost_pass3", "ghost_pass4", "ghost_pass5"):
            script = _script(self.cfg, pass_key)
            LOG.info("Running %s ...", script.name)
            _run([sys.executable, str(script)], cwd=self.root)

        # E7: Merge all passes
        """
          Stage 3: ghost_merge.py
          1. Reads all 5 ghost pass output files
          2. Deduplicates on ghost_id (later pass wins on collision)
          3. Collects all edge types into a unified edges list
          4. Annotates each node with its source pass
          5. Writes summary statistics by node_type
          6. adds the ghost_nodes.json keys and values to finance_graph_ir.json 
          this way phase E is passed to phases G and H
        """
        merge_cmd = [sys.executable, str(_script(self.cfg, "ghost_merge"))]
        if self.cfg.get("phase_E_options", {}).get("extend_ir", False):
            merge_cmd.append("--extend-ir")
        _run(merge_cmd, cwd=self.root)

        out = _artifact(self.cfg, "E", "ghost_nodes_merged")
        if not _exists(out):
            raise RuntimeError(f"Phase E failed to create {out}")
        LOG.info("Phase E complete: %s", out)
        return out

    # -- Phase F: Graph IR Generation (Go Parser) ---------------------------

    def phase_F(self) -> Path:
        """Parse financial functions -> IR (Intermediate Representation),
        optionally with enrichment bridge.

        Creates: data/graph/finance_graph_ir.json
                 data/enriched/enriched_graph.json (if enrichment available)
        Requires: Phase A (financial_functions.py)
                  Optional: Phase D (variable_enrichment_with_rag.json) for enriched re-run
        In base mode it creates finance_graph_ir.json without enrichment from the rag files
        In enriched mode it adds the enrichments  from the rag files
        DETERMINISTIC
        """
        LOG.info("=== Phase F: Graph IR Generation (Go Parser) ===")
        if _should_skip_phase(self.cfg, "F"):
            return _artifact(self.cfg, "F", "finance_graph_ir")

        py_src = _source(self.cfg, "financial_functions_py")

        # Try downloading the equations file from S3 first
        s3_cfg = self.cfg["sources"]
        s3_bucket = s3_cfg.get("s3_equations_bucket", "equations_file")
        s3_key = s3_cfg.get("s3_equations_key", "financial_functions_03-04-2026_1 (4).py")
        _ensure_parent(py_src)
        s3_cmd_tpl = s3_cfg.get(
            "s3_equations_download_command",
            "aws s3 cp s3://{bucket}/{key} {local_path}",
        )
        s3_cmd = s3_cmd_tpl.format(bucket=s3_bucket, key=s3_key, local_path=py_src)
        LOG.info("Checking S3 for equations file: s3://%s/%s", s3_bucket, s3_key)
        s3_result = _run(s3_cmd, cwd=self.root, shell=True, check=False)
        if s3_result.returncode != 0:
            LOG.warning(
                "S3 download failed (rc=%d) — falling back to local file",
                s3_result.returncode,
            )

        if not _exists(py_src):
            raise FileNotFoundError(f"Python source not found: {py_src}")

        binary = self._go_binary()
        ir_out = _artifact(self.cfg, "F", "finance_graph_ir")
        _ensure_parent(ir_out)

        # If Go is not installed, reuse existing IR if available
        if not _has_tool("go") and not _exists(binary):
            if _exists(ir_out):
                LOG.warning(
                    "Go toolchain not found and no pre-built binary — "
                    "reusing existing IR: %s (%d bytes)",
                    ir_out.name, ir_out.stat().st_size,
                )
                return ir_out
            raise RuntimeError(
                "Go toolchain is not installed and no existing "
                f"finance_graph_ir.json found at {ir_out}. "
                "Install Go (https://go.dev/dl/) or provide a pre-built IR."
            )

        # Build Go binary if it doesn't exist
        if not _exists(binary):
            LOG.info("Building Go financegraph binary ...")
            _ensure_parent(binary)
            cmd_tpl = self.cfg["go"]["commands"]["financegraph_build"]
            _run(cmd_tpl.format(binary=binary), cwd=self._go_root(), shell=True)

        # Check if enrichment is available (from Phase D) for enriched run
        enrichment_with_rag = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        enriched_graph = _artifact(self.cfg, "F", "enriched_graph")

        if _exists(enrichment_with_rag):
            # Run enrichment bridge first: enrichment_with_rag -> enriched_graph.json
            LOG.info("Running enrichment bridge ...")
            _ensure_parent(enriched_graph)
            bridge_cmd = self.cfg["go"]["commands"]["enrichment_bridge"]
            _run(
                bridge_cmd.format(
                    enrichment_with_rag=enrichment_with_rag,
                    enriched_graph_out=enriched_graph,
                ),
                cwd=self._go_root(), shell=True,
            )

            # Run parser WITH enrichment
            run_cmd = self.cfg["go"]["commands"]["financegraph_run_enriched"]
            _run(
                run_cmd.format(binary=binary, py_src=py_src, enriched=enriched_graph, ir_out=ir_out),
                cwd=self.root, shell=True,
            )
        else:
            # Run parser WITHOUT enrichment (basic IR)
            LOG.info("No enrichment available — running basic IR parse")
            run_cmd = self.cfg["go"]["commands"]["financegraph_run"]
            """
            The ir_out variable is set to
            _artifact(self.cfg, "F", "finance_graph_ir") (line 682), which resolves to
            data/graph/finance_graph_ir.json. The Go binary
            writes its output to the path passed as -out {ir_out}, so that command saves
            finance_graph_ir.json.
            """
            _run(
                run_cmd.format(binary=binary, py_src=py_src, ir_out=ir_out),
                cwd=self.root, shell=True,
            )

        if not _exists(ir_out):
            raise RuntimeError(f"Phase F failed to create {ir_out}")
        LOG.info("Phase F complete: %s (%d bytes)", ir_out.name, ir_out.stat().st_size)
        return ir_out

    # -- Phase G: Constraint Graph Construction -----------------------------

    def phase_G(self) -> Path:
        """Build constraint graph from IR + enrichment.

        Creates: data/graph/constraint_graph_ir.json
        Requires: Phase F (finance_graph_ir.json), Phase D (variable_enrichment_with_rag.json)
        DETERMINISTIC

        Phase G is the bridge between enrichment and evaluation.
        It transforms human-readable enrichment (descriptions, ranges, constraints)
        -------------------------------------------------------------
        into a machine-traversable graph with typed nodes and edges.
        -------------------------------------------------------------
        This graph is what the slicer (future) will sample from to
        create test cases, and what the Rust analyzer (Phase H) computes
        centrality metrics over.


        In constraint_graph_ir.json:
          Nodes are the constraint objects — each represents something that
          must be true or satisfied. There are 8 types:

          ┌────────────────────────┬───────────────────────────────────────┐
          │       Node type        │          What it represents           │
          ├────────────────────────┼───────────────────────────────────────┤
          │ PROCEDURE_STEP         │ One equation/function (813 of these)  │
          ├────────────────────────┼───────────────────────────────────────┤
          │ BRANCH_CONDITION       │ An if/elif/else in the code           │
          ├────────────────────────┼───────────────────────────────────────┤
          │ EDGE_CASE              │ A boundary behavior                   │
          ├────────────────────────┼───────────────────────────────────────┤
          │ THRESHOLD              │ A numeric bound on a parameter        │
          │                        │ (min/max)                             │
          ├────────────────────────┼───────────────────────────────────────┤
          │ TERM_DISTINCTION       │ Same param name, different meanings   │
          │                        │ across functions                      │
          ├────────────────────────┼───────────────────────────────────────┤
          │ CROSS_PROCEDURE        │ Same param across domains with        │
          │                        │ different canonical names             │
          ├────────────────────────┼───────────────────────────────────────┤
          │ COMMON_ERROR_AVOIDANCE │ A known mistake to avoid              │
          ├────────────────────────┼───────────────────────────────────────┤
          │ OVERLAY                │ A domain convention or instrument     │
          │                        │ scope rule                            │
          └────────────────────────┴───────────────────────────────────────┘

          Edges are directed relationships between nodes. There are 12 types:

          ┌───────────────────┬────────────────────────────────────────────┐
          │     Edge type     │               What it means                │
          ├───────────────────┼────────────────────────────────────────────┤
          │ FEEDS_INTO        │ Output of one function is input to another │
          ├───────────────────┼────────────────────────────────────────────┤
          │ SHARED_INPUT      │ Two functions use the same parameter       │
          ├───────────────────┼────────────────────────────────────────────┤
          │ USES_PARAMETER    │ Function uses a parameter                  │
          ├───────────────────┼────────────────────────────────────────────┤
          │ DEPENDENCY        │ Function calls another function            │
          ├───────────────────┼────────────────────────────────────────────┤
          │ CONSISTENCY       │ Shared param must be consistent across     │
          │                   │ functions                                  │
          ├───────────────────┼────────────────────────────────────────────┤
          │ ENABLES           │ Convention/overlay enables a function      │
          ├───────────────────┼────────────────────────────────────────────┤
          │ REQUIRES          │ Function requires a threshold to hold      │
          ├───────────────────┼────────────────────────────────────────────┤
          │ CONFLICTS         │ Mutual exclusion (regime constraint)       │
          ├───────────────────┼────────────────────────────────────────────┤
          │ TEMPORAL_BEFORE   │ Function A must run before function B      │
          ├───────────────────┼────────────────────────────────────────────┤
          │ EQUATION_CONTAINS │ Branch condition or edge case belongs to   │
          │                   │ an equation                                │
          ├───────────────────┼────────────────────────────────────────────┤
          │ BLOCK_IMPLEMENTS  │ Links to common error avoidance            │
          ├───────────────────┼────────────────────────────────────────────┤
          │ OVERRIDES         │ One constraint overrides another           │
          └───────────────────┴────────────────────────────────────────────┘

          Together, nodes + edges form the constraint graph — the structure
          that the slicer will sample from to create RLVR test cases.

          Example:
            "nodes": [
                {
                  "id": "py://financial_functions_03-04-2026_1__4_.py#abnormal_earnings_growth",
                  "node_type": "PROCEDURE_STEP",
                  "visibility": "implicit",
                  "verification": "formula",
                  "d_c_weight": 0.5,
                  "never_stated": false,
                  "func_name": "abnormal_earnings_growth",
                  "domain": "Equity valuation & asset pricing",
                  "sub_domain": "Equity Valuation, Earnings-Based Valuation"
                },
                {
                  "id": "py://financial_functions_03-04-2026_1__4_.py#abs_pool_factor",
                  "node_type": "PROCEDURE_STEP",
                  "visibility": "implicit",
                  "verification": "formula",
                  "d_c_weight": 0.5,
                  "never_stated": false,
                  "func_name": "abs_pool_factor",
                  "domain": "Structured finance & securitization",
                  "sub_domain": "Asset-Backed Securities, Pool Performance"
                },


          "edges": [
            {
              "from": "py://financial_functions_03-04-2026_1__4_.py#accrued_interest",
              "to": "py://financial_functions_03-04-2026_1__4_.py#dirty_price",
              "edge_type": "FEEDS_INTO"
            },
            {
              "from": "py://financial_functions_03-04-2026_1__4_.py#accrued_interest",
              "to": "py://financial_functions_03-04-2026_1__4_.py#clean_price",
              "edge_type": "FEEDS_INTO"
            },

            So in this phase the graph connections are formed.
            It is the bridge between human-readable enrichment to a machine-traversable
            graph with typed nodes and edges.

            Where are the edges and nodes created in the human readable way?

              In Phase F (finance_graph_ir.json) — the Go parser reading Python source code
              ----------

              ┌─────────────────────────────────┬─────────────────────────────┐
              │   What the Go parser extracts   │     Becomes in Phase G      │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ Each Python function definition │ PROCEDURE_STEP node         │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ Function A's output used as     │ FEEDS_INTO edge             │
              │ Function B's input (via y_as_x) │                             │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ Two functions sharing the same  │ SHARED_INPUT edge           │
              │ parameter name                  │                             │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ Function using a parameter      │ USES_PARAMETER edge         │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ if/elif/else in                 │ BRANCH_CONDITION node +     │
              │ computation_steps               │ EQUATION_CONTAINS edge      │
              ├─────────────────────────────────┼─────────────────────────────┤
              │ Function calling another        │ DEPENDENCY edge             │
              │ function in computation_steps   │                             │
              └─────────────────────────────────┴─────────────────────────────┘

              in Phase D (variable_enrichment_with_rag.json) — Claude's LLM enrichment
              --------------

              ┌──────────────────────────────────┬────────────────────────────┐
              │       What Claude produced       │     Becomes in Phase G     │
              ├──────────────────────────────────┼────────────────────────────┤
              │ edge_case_behavior[] per         │ EDGE_CASE node             │
              │ function                         │                            │
              ├──────────────────────────────────┼────────────────────────────┤
              │ valid_range (min/max) per param  │ THRESHOLD node + REQUIRES  │
              │                                  │ edge                       │
              ├──────────────────────────────────┼────────────────────────────┤
              │                                  │ COMMON_ERROR_AVOIDANCE     │
              │ common_errors[] per param        │ node + BLOCK_IMPLEMENTS    │
              │                                  │ edge                       │
              ├──────────────────────────────────┼────────────────────────────┤
              │ implicit_constraints type        │ OVERLAY node + ENABLES     │
              │ convention/instrument_scope      │ edge                       │
              ├──────────────────────────────────┼────────────────────────────┤
              │ implicit_constraints type        │ TEMPORAL_BEFORE edge       │
              │ precondition                     │                            │
              ├──────────────────────────────────┼────────────────────────────┤
              │ implicit_constraints type regime │ CONFLICTS edge             │
              ├──────────────────────────────────┼────────────────────────────┤
              │ implicit_constraints type        │ CONSISTENCY edge           │
              │ mathematical/joint_parameter     │                            │
              ├──────────────────────────────────┼────────────────────────────┤
              │ Same param_key with 2+ different │ TERM_DISTINCTION node      │
              │  canonical_names                 │                            │
              ├──────────────────────────────────┼────────────────────────────┤
              │ Same param_key in 2+ domains     │ CROSS_PROCEDURE node       │
              │ with different canonical names   │                            │
              └──────────────────────────────────┴────────────────────────────┘

            and Phase E creates ghost nodes and ghost edges directly (ghost_nodes.json) - this is in finance_graph_ir.json
            -----------
          ---
          Inputs:
          - finance_graph_ir.json (Phase F) — 813 equations with params, edges, computation steps
          - variable_enrichment_with_rag.json (Phase D) — enriched params with
           canonical names, valid ranges, implicit constraints, edge cases, common errors, is_not fields

          Output:
          - constraint_graph_ir.json v2.0 — the constraint graph with 8 node
          types, 12 edge types, visibility rules, and difficulty weights

          ---
          What it builds — 5 passes

          Pass 1: PROCEDURE_STEP nodes
          - One node per equation (813 nodes). Each gets a func_name, domain, sub_domain.

          Pass 2: Re-emit existing edges
          - Copies all FEEDS_INTO, SHARED_INPUT, USES_PARAMETER edges from the IR directly.

          Pass 3: Per-equation enrichment-derived nodes and edges
          - Scans each equation's computation_steps and enrichment to extract:

          Node type: BRANCH_CONDITION
          Source: computation_steps containing if/elif/else/match
          What it captures: Branching logic in the code
          ────────────────────────────────────────
          Node type: EDGE_CASE
          Source: edge_case_behavior[] from enrichment
          What it captures: Boundary behaviors
          ────────────────────────────────────────
          Node type: THRESHOLD
          Source: valid_range from enrichment params
          What it captures: Numeric bounds (min/max) on params
          ────────────────────────────────────────
          Node type: COMMON_ERROR_AVOIDANCE
          Source: common_errors[] from enrichment params
          What it captures: Known mistakes + detection strategies
          ────────────────────────────────────────
          Node type: OVERLAY
          Source: implicit_constraints of type convention/instrument_scope
          What it captures: Domain conventions

          - Also derives edges:
            - DEPENDENCY — when a computation step calls another known function
            - TEMPORAL_BEFORE — from precondition constraints (function A must run before B)
            - CONFLICTS — from regime constraints (mutual exclusion between functions)
            - CONSISTENCY — when a mathematical/joint_parameter constraint binds params shared across functions

          Pass 4: TERM_DISTINCTION nodes
          - For params with the same param_key but 2+ distinct canonical_names
           across functions. These are params that look the same but mean
          different things (e.g. "rate" as annual vs periodic).

          Pass 5: CROSS_PROCEDURE nodes
          - For params in 2+ domains with different canonical names. These
          capture cross-domain consistency obligations (e.g. "spread" in fixed
           income vs derivatives).

          ---
          Node visibility and verification

          ┌────────────────────────┬──────────────┬──────────────┬─────────┐
          │       Node type        │  Visibility  │ Verification │  D_C    │
          │                        │              │              │ weight  │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ PROCEDURE_STEP         │ implicit     │ formula      │ 0.5     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ BRANCH_CONDITION       │ implicit     │ formula      │ 0.3     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ EDGE_CASE              │ implicit     │ formula      │ 0.4     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ THRESHOLD              │ configurable │ formula      │ 0.3     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ TERM_DISTINCTION       │ never_stated │ formula      │ 0.6     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ CROSS_PROCEDURE        │ never_stated │ formula      │ 0.7     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ COMMON_ERROR_AVOIDANCE │ never_stated │ formula      │ 0.5     │
          ├────────────────────────┼──────────────┼──────────────┼─────────┤
          │ OVERLAY                │ stated       │ llm_judge    │ 0.2     │
          └────────────────────────┴──────────────┴──────────────┴─────────┘

          never_stated nodes are graded but never appear in the scenario text
          — the model must infer them.

          ● D_C weights are difficulty contribution weights — they quantify how
          much each node type contributes to the structural difficulty of a
          test case.

          They're defined in go/tracer_kb/internal/constraint/types.go lines
          63-84:

          func DCWeight(nt NodeType) float64 {
              switch nt {
              case NodeProcedureStep:        return 0.5
              case NodeBranchCondition:      return 0.3
              case NodeEdgeCase:             return 0.4
              case NodeThreshold:            return 0.3
              case NodeTermDistinction:      return 0.6  // high:
          disambiguation difficulty
              case NodeCrossProcedure:       return 0.7  // high: cross-domain
           consistency
              case NodeCommonErrorAvoidance: return 0.5
              case NodeOverlay:              return 0.2
              }
          }

          NEVER_STATED nodes (TERM_DISTINCTION 0.6, CROSS_PROCEDURE 0.7) have
          the highest weights because the model must satisfy them without
          being told they exist — that's harder than explicit constraints.

          These weights feed into the D_C (structural difficulty) score
          described in CLAUDE.md's slice algorithms section: conflict edges
          (×0.40) + cascade chains (×0.25) + consistency clusters (×0.20) +
          overlay/emergent (×0.15).
        """
        LOG.info("=== Phase G: Constraint Graph Construction ===")
        if _should_skip_phase(self.cfg, "G"):
            return _artifact(self.cfg, "G", "constraint_graph_ir")

        ir = _artifact(self.cfg, "F", "finance_graph_ir")
        if not _exists(ir):
            raise FileNotFoundError(f"Phase G needs IR from Phase F: {ir}")

        enrichment = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        if not _exists(enrichment):
            raise FileNotFoundError(f"Phase G needs enrichment from Phase D: {enrichment}")

        cg_out = _artifact(self.cfg, "G", "constraint_graph_ir")
        _ensure_parent(cg_out)

        if not _has_tool("go"):
            if _exists(cg_out):
                LOG.warning(
                    "Go toolchain not found — reusing existing constraint graph: %s",
                    cg_out.name,
                )
                return cg_out
            raise RuntimeError(
                "Go toolchain is not installed and no existing "
                f"constraint_graph_ir.json found at {cg_out}. "
                "Install Go (https://go.dev/dl/) or provide a pre-built artifact."
            )

        cmd_tpl = self.cfg["go"]["commands"]["constraint_graph"]
        _run(
            cmd_tpl.format(ir=ir, enrichment=enrichment, cg_out=cg_out),
            cwd=self._go_root(), shell=True,
        )

        if not _exists(cg_out):
            raise RuntimeError(f"Phase G failed to create {cg_out}")
        LOG.info("Phase G complete: %s", cg_out.name)
        return cg_out

    # -- Phase H: Rust Graph Analysis ---------------------------------------

    def phase_H(self) -> Path:
        """Run centrality analysis (PageRank, Katz, Betweenness, etc.).

        Creates: data/graph/finance_graph_analyzed.json
        Requires: Phase F (finance_graph_ir.json)
                  Optional: Phase D (variable_enrichment_with_rag.json)
        DETERMINISTIC

        Phase H produces the scoring data that the future slicer
        will use to select which equations to include in a test
        case. The centrality scores determine:
        - Which functions are most important (PageRank) → core of
        the test case
        - Which functions bridge domains (betweenness, brokerage) →
        cross-domain cases
        - How deep the dependency chain is (orbit) → cascade
        difficulty
        - How hard the test case is (D_C) → difficulty targeting

        The output also feeds the TypeScript graph viewer (Phase I
        copies it to graph-viewer/public/), where all these metrics
        are displayed per equation.

        in more details:
        --------------
          Phase H is a deterministic Rust program that computes graph
          centrality metrics and structural analysis over the IR. No
          LLM, no embeddings — pure math on the graph topology.

          ---
          Inputs

          - finance_graph_ir.json (Phase F + E - optional) — equations + edges
          - variable_enrichment_with_rag.json (Phase D) — optional,
          adds enrichment overlay

          Output

          - finance_graph_analyzed.json — the IR augmented with
          per-function centrality scores, orbits, and enrichment
          metadata

          ---
          What it computes

          9 centrality algorithms (over the FEEDS_INTO + DEPENDENCY
          subgraph):

          ┌────────────────────┬──────────────────────────────────┐
          │     Algorithm      │         What it measures         │
          ├────────────────────┼──────────────────────────────────┤
          │ PageRank           │ Recursive importance (which      │
          │                    │ functions are most depended on)  │
          ├────────────────────┼──────────────────────────────────┤
          │ Katz centrality    │ Dampened path-count centrality   │
          │                    │ (stable for sparse graphs)       │
          ├────────────────────┼──────────────────────────────────┤
          │ Betweenness        │ Functions that sit on shortest   │
          │ (undirected)       │ paths between others (bridge     │
          │                    │ nodes)                           │
          ├────────────────────┼──────────────────────────────────┤
          │                    │ Recursive centrality — high if   │
          │ Eigenvector        │ connected to other               │
          │                    │ high-centrality nodes            │
          ├────────────────────┼──────────────────────────────────┤
          │ Harmonic           │ Average inverse distance to all  │
          │                    │ other nodes (reachability)       │
          ├────────────────────┼──────────────────────────────────┤
          │ k-core             │ Innermost core a node belongs to │
          │ decomposition      │  (dense subgraph membership)     │
          ├────────────────────┼──────────────────────────────────┤
          │ Burt               │ Over CONSISTENCY + SHARED_INPUT  │
          │ structural-hole    │ edges — functions that broker    │
          │ brokerage          │ between otherwise disconnected   │
          │                    │ groups                           │
          ├────────────────────┼──────────────────────────────────┤
          │ In-degree /        │ How many functions feed into /   │
          │ Out-degree         │ are fed by this function         │
          └────────────────────┴──────────────────────────────────┘

          Structural analysis:

          ┌────────────────┬──────────────────────────────────────┐
          │     Metric     │           What it computes           │
          ├────────────────┼──────────────────────────────────────┤
          │ SCC orbits     │ Strongly connected components +      │
          │ (Tarjan's      │ topological orbit level per          │
          │ algorithm)     │ function. Cyclic functions (mutual   │
          │                │ dependency) get a shared orbit.      │
          ├────────────────┼──────────────────────────────────────┤
          │                │ Per-node difficulty contribution:    │
          │ D_C score      │ 0.25 × out_degree_norm + 0.20 ×      │
          │                │ burt_norm                            │
          ├────────────────┼──────────────────────────────────────┤
          │ Weakly         │ How many disconnected subgraphs      │
          │ connected      │ exist                                │
          │ components     │                                      │
          ├────────────────┼──────────────────────────────────────┤
          │ Shared param   │ Params used by 2+ functions          │
          │ collision      │ (collision = potential confusion)    │
          │ counts         │                                      │
          └────────────────┴──────────────────────────────────────┘

          Enrichment overlay (if variable_enrichment_with_rag.json
          exists):

          Copies enrichment data into the output for the viewer:
          - function_contexts — what each function does
          - implicit_constraints_by_func — per-function constraint
          objects
          - edge_case_behavior_by_func — per-function edge cases
          - param_economic_types, param_canonical_primary,
          param_precise_descriptions — per-param metadata
          - variable_candidates — the deduplicated variable universe
          - top_by_constraint_density — functions with most
          constraints per parameter

          Ranked top-32 lists: top_by_pagerank, top_by_orbit,
          top_by_d_c, top_by_constraint_density



        """
        LOG.info("=== Phase H: Rust Graph Analysis ===")
        if _should_skip_phase(self.cfg, "H"):
            return _artifact(self.cfg, "H", "finance_graph_analyzed")

        ir = _artifact(self.cfg, "F", "finance_graph_ir")
        if not _exists(ir):
            raise FileNotFoundError(f"Phase H needs IR from Phase F: {ir}")

        enrichment = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        analyzed_out = _artifact(self.cfg, "H", "finance_graph_analyzed")
        _ensure_parent(analyzed_out)

        if not _has_tool("cargo"):
            if _exists(analyzed_out):
                LOG.warning(
                    "Rust toolchain (cargo) not found — reusing existing "
                    "analyzed graph: %s",
                    analyzed_out.name,
                )
                return analyzed_out
            raise RuntimeError(
                "Rust toolchain (cargo) is not installed and no existing "
                f"finance_graph_analyzed.json found at {analyzed_out}. "
                "Install Rust (https://rustup.rs/) or provide a pre-built artifact."
            )

        cmd_tpl = self.cfg["rust"]["analyze_command"]
        _run(
            cmd_tpl.format(ir=ir, enrichment=enrichment, analyzed_out=analyzed_out),
            cwd=self.root, shell=True,
        )

        if not _exists(analyzed_out):
            raise RuntimeError(f"Phase H failed to create {analyzed_out}")
        LOG.info("Phase H complete: %s", analyzed_out.name)
        return analyzed_out

    # -- Phase I: Artifact Assembly -----------------------------------------

    def phase_I(self) -> list[Path]:
        """Merge all outputs and copy to graph-viewer/public/.

        Creates: tracer_kb_graph_full.json, tracer_kb_variable_graph.json,
                 and copies all 4 JSONs into graph-viewer/public/
        Requires: Phases F, G (optional), H
        DETERMINISTIC

        What Phase I does:
        ------------------
          Phase I is a deterministic assembly step that merges all
          pipeline outputs into viewer-ready artifacts and copies them
           to the graph viewer's public directory. No LLM, no
          embeddings — just reading, merging, and copying JSON files.

          ---
          Inputs

          - finance_graph_ir.json (Phase F + E - optional)
          - finance_graph_analyzed.json (Phase H)
          - constraint_graph_ir.json (Phase G)

          Outputs

          - data/graph/tracer_kb_graph_full.json — unified export
          - data/graph/tracer_kb_variable_graph.json —
          variable-centric graph
          - 4 JSON files copied to graph-viewer/public/

          ---
          What it does — 3 steps

          I1: build_graph_export.py → tracer_kb_graph_full.json

          Merges the IR, analyzed graph, and constraint graph into a
          single unified JSON with:
          - meta — provenance, schema versions, counts
          - equations — every equation enriched with per-function
          analysis, parameter bindings, constraint graph
          procedure-step node, and all satellite nodes (edge cases,
          thresholds, overlays)
          - parameter_nodes — all variable binding records,
          cross-referenced to equations
          - ir_edges — all IR edges grouped by edge_type
          - constraint_nodes — all non-PROCEDURE_STEP constraint graph
           nodes, grouped by node_type
          - cg_edges — all constraint graph edges grouped by edge_type
          - analysis — graph topology summary, ranked lists, algorithm
           scores, variable candidates

          This is the master artifact — everything the viewer needs in
           one file.

          I2: build_variable_graph.py → tracer_kb_variable_graph.json

          Reads the full export and builds a variable-centric view:
          - Primary nodes are canonical variables (from
          variable_candidates)
          - Edges represent equation↔variable bindings, FEEDS_INTO at
           equation level, and SHARED_INPUT with resolved variable
          names
          - Used by the viewer's variable graph mode

          I3: Copy to viewer

          Copies 4 artifacts to graph-viewer/public/:

          ┌────────────────────┬──────────────────────────────────┐
          │       Source       │      Destination in viewer       │
          ├────────────────────┼──────────────────────────────────┤
          │ finance_graph_ir.j │ graph-viewer/public/finance_grap │
          │ son (Phase F)      │ h_ir.json                        │
          ├────────────────────┼──────────────────────────────────┤
          │ finance_graph_anal │ graph-viewer/public/finance_grap │
          │ yzed.json (Phase   │ h_analyzed.json                  │
          │ H)                 │                                  │
          ├────────────────────┼──────────────────────────────────┤
          │ constraint_graph_i │ graph-viewer/public/constraint_g │
          │ r.json (Phase G)   │ raph_ir.json                     │
          ├────────────────────┼──────────────────────────────────┤
          │ tracer_kb_variable │ graph-viewer/public/tracer_kb_va │
          │ _graph.json (Phase │ riable_graph.json                │
          │  I)                │                                  │
          └────────────────────┴──────────────────────────────────┘
        """
        LOG.info("=== Phase I: Artifact Assembly ===")
        if _should_skip_phase(self.cfg, "I"):
            return [_artifact(self.cfg, "I", k) for k in self.cfg["artifacts"]["phase_I"]]

        # I1: build_graph_export.py -> tracer_kb_graph_full.json
        export_script = _script(self.cfg, "build_graph_export")
        if _exists(export_script):
            LOG.info("Running build_graph_export.py ...")
            _run([sys.executable, str(export_script)], cwd=self.root)

        # I2: build_variable_graph.py -> tracer_kb_variable_graph.json
        var_script = _script(self.cfg, "build_variable_graph")
        if _exists(var_script):
            LOG.info("Running build_variable_graph.py ...")
            _run([sys.executable, str(var_script)], cwd=self.root)

        # I3: Copy artifacts to graph-viewer/public/
        viewer_public = _p(self.cfg, "graph-viewer/public")
        viewer_public.mkdir(parents=True, exist_ok=True)

        copy_map = [
            (_artifact(self.cfg, "F", "finance_graph_ir"), "finance_graph_ir.json"),
            (_artifact(self.cfg, "H", "finance_graph_analyzed"), "finance_graph_analyzed.json"),
            (_artifact(self.cfg, "G", "constraint_graph_ir"), "constraint_graph_ir.json"),
            (_artifact(self.cfg, "I", "variable_graph"), "tracer_kb_variable_graph.json"),
        ]

        copied: list[Path] = []
        for src, filename in copy_map:
            dst = viewer_public / filename
            if _exists(src):
                shutil.copy2(str(src), str(dst))
                copied.append(dst)
                LOG.info("Copied %s -> %s", src.name, dst)
            else:
                LOG.warning("Artifact not found, skipping copy: %s", src)

        LOG.info("Phase I complete: %d artifacts copied to viewer", len(copied))
        return copied

    # -- Full pipeline orchestration ----------------------------------------

    def build_all(self) -> dict[str, Any]:
        """Run the full pipeline A through I with 3 convergence rounds.

        The F ↔ C ↔ D cycle has a bootstrap dependency: C needs F's IR,
        D needs C's vector store, and F-enriched needs D's enrichment.
        Each round improves quality:

          Round 1: F-basic → B → C₁ → D₁   (partial vector store, first enrichment)
          Round 2: F₂ → C₂ → D₂             (full vector store, improved enrichment)
          Round 3: F₃ → C₃ → D₃             (converged enrichment)

        After convergence: E → G → H → I
        """
        results: dict[str, Any] = {}
        _exc_types = (subprocess.CalledProcessError, FileNotFoundError,
                      EnvironmentError, RuntimeError, OSError)

        # ── Phase A: download raw inputs ──────────────────────────────────
        try:
            results["A"] = self.phase_A()
        except _exc_types as exc:
            LOG.warning("Phase A: %s", exc)

        # ── Round 1: F-basic → B → C₁ → D₁ ──────────────────────────────
        LOG.info("╔══ Round 1/3: bootstrap (F-basic → B → C → D) ══╗")

        try:
            results["F_r1"] = self.phase_F()
        except _exc_types as exc:
            LOG.warning("Phase F (round 1, basic): %s", exc)

        try:
            results["B"] = self.phase_B()
        except _exc_types as exc:
            LOG.warning("Phase B: %s", exc)

        try:
            results["C_r1"] = self.phase_C()
        except _exc_types as exc:
            LOG.warning("Phase C (round 1): %s", exc)

        try:
            results["D_r1"] = self.phase_D()
        except _exc_types as exc:
            LOG.warning("Phase D (round 1): %s", exc)

        # ── Round 2: F₂ → C₂ → D₂ (full vector store) ───────────────────
        enrichment = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        if _exists(enrichment):
            LOG.info("╔══ Round 2/3: full vector store (F → C → D) ══╗")

            try:
                results["F_r2"] = self.phase_F()
            except _exc_types as exc:
                LOG.warning("Phase F (round 2): %s", exc)

            try:
                results["C_r2"] = self.phase_C()
            except _exc_types as exc:
                LOG.warning("Phase C (round 2): %s", exc)

            try:
                results["D_r2"] = self.phase_D()
            except _exc_types as exc:
                LOG.warning("Phase D (round 2): %s", exc)


        # ── Round 3: F₃ → C₃ → D₃ (convergence) ─────────────────────────
        enrichment = _artifact(self.cfg, "D", "variable_enrichment_with_rag")
        if _exists(enrichment):
            LOG.info("╔══ Round 3/3: convergence (F → C → D) ══╗")

            try:
                results["F_r3"] = self.phase_F()
            except _exc_types as exc:
                LOG.warning("Phase F (round 3): %s", exc)

            try:
                results["C_r3"] = self.phase_C()
            except _exc_types as exc:
                LOG.warning("Phase C (round 3): %s", exc)

            try:
                results["D_r3"] = self.phase_D()
            except _exc_types as exc:
                LOG.warning("Phase D (round 3): %s", exc)


        # ── Post-convergence: E → G → H → I ──────────────────────────────
        LOG.info("╔══ Post-convergence: E → G → H → I ══╗")

        for phase_id, phase_fn in [("E", self.phase_E), ("G", self.phase_G),
                                    ("H", self.phase_H), ("I", self.phase_I)]:
            try:
                results[phase_id] = phase_fn()
            except _exc_types as exc:
                LOG.warning("Phase %s: %s", phase_id, exc)

        self.services.stop_all()
        LOG.info("Build pipeline complete.  Phases run: %s", list(results.keys()))
        return results

    def build_from_phase(self, start_phase: str) -> dict[str, Any]:
        """Run from *start_phase* through J, obeying dependencies."""
        start_idx = PHASE_ORDER.index(start_phase)
        results: dict[str, Any] = {}
        for phase_letter in PHASE_ORDER[start_idx:]:
            if phase_letter == "J":
                break  # viewer is started separately
            fn = getattr(self, f"phase_{phase_letter}", None)
            if fn is None:
                continue
            try:
                results[phase_letter] = fn()
            except (subprocess.CalledProcessError, FileNotFoundError,
                    EnvironmentError, RuntimeError) as exc:
                LOG.warning("Phase %s: %s", phase_letter, exc)
        self.services.stop_all()
        return results

    def build_single_phase(self, phase: str) -> Any:
        fn = getattr(self, f"phase_{phase}", None)
        if fn is None:
            raise ValueError(f"Unknown phase: {phase}. Valid: {PHASE_ORDER}")
        return fn()

    def status(self) -> dict[str, dict[str, bool]]:
        """Check which phase artifacts exist."""
        result: dict[str, dict[str, bool]] = {}
        for phase_key, artifacts in self.cfg["artifacts"].items():
            if phase_key.startswith("_"):
                continue
            phase_status: dict[str, bool] = {}
            for name, rel_path in artifacts.items():
                phase_status[name] = _exists(_p(self.cfg, rel_path))
            result[phase_key] = phase_status
        return result


# ═══════════════════════════════════════════════════════════════════════════
# Graph Data Loader
# ═══════════════════════════════════════════════════════════════════════════

class GraphData:
    """In-memory representation of the four JSON graph artifacts produced by
    Phases F, G, H, I.  Provides indexed lookups matching the TypeScript
    viewer's data model (types.ts: IR, Analyzed, ConstraintGraphIR, VariableGraphIR).
    """

    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.ir: dict[str, Any] | None = None
        self.analyzed: dict[str, Any] | None = None
        self.constraint_graph: dict[str, Any] | None = None
        self.variable_graph: dict[str, Any] | None = None

        self._eq_by_id: dict[str, dict[str, Any]] = {}
        self._eq_by_func: dict[str, dict[str, Any]] = {}
        self._param_by_id: dict[str, dict[str, Any]] = {}
        self._edges_by_type: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        self._cg_nodes_by_func: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)

    @staticmethod
    def _load_json(path: Path) -> dict[str, Any] | None:
        if not path.exists():
            LOG.warning("Artifact not found (not yet created?): %s", path)
            return None
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    def load(self) -> "GraphData":
        """Load the four artifacts created by Phases F/G/H/I."""
        self.ir = self._load_json(_artifact(self.cfg, "F", "finance_graph_ir"))
        self.analyzed = self._load_json(_artifact(self.cfg, "H", "finance_graph_analyzed"))
        self.constraint_graph = self._load_json(_artifact(self.cfg, "G", "constraint_graph_ir"))
        self.variable_graph = self._load_json(_artifact(self.cfg, "I", "variable_graph"))

        self._build_indexes()
        loaded = [k for k, v in [("ir", self.ir), ("analyzed", self.analyzed),
                                   ("constraint_graph", self.constraint_graph),
                                   ("variable_graph", self.variable_graph)] if v]
        LOG.info("Graph data loaded: %s", loaded)
        return self

    def _build_indexes(self) -> None:
        if self.ir:
            for eq in self.ir.get("equations", []):
                self._eq_by_id[eq["id"]] = eq
                self._eq_by_func[eq["func_name"]] = eq
            for p in (self.ir.get("parameter_nodes") or self.ir.get("variables") or []):
                self._param_by_id[p["id"]] = p
            self._edges_by_type.clear()
            for e in self.ir.get("edges", []):
                self._edges_by_type[e["edge_type"]].append(e)
        if self.constraint_graph:
            self._cg_nodes_by_func.clear()
            for n in self.constraint_graph.get("nodes", []):
                fn = n.get("func_name", "")
                if fn:
                    self._cg_nodes_by_func[fn].append(n)

    @property
    def equations(self) -> list[dict[str, Any]]:
        return self.ir.get("equations", []) if self.ir else []

    def equation_by_func(self, func_name: str) -> dict[str, Any] | None:
        return self._eq_by_func.get(func_name)

    def equation_by_id(self, eq_id: str) -> dict[str, Any] | None:
        return self._eq_by_id.get(eq_id)

    def edges(self, edge_type: str | None = None) -> list[dict[str, Any]]:
        if edge_type:
            return self._edges_by_type.get(edge_type, [])
        return self.ir.get("edges", []) if self.ir else []

    def constraint_nodes_for(self, func_name: str) -> list[dict[str, Any]]:
        return self._cg_nodes_by_func.get(func_name, [])

    def feeds_into_neighbors(self, func_name: str) -> dict[str, list[str]]:
        eq = self._eq_by_func.get(func_name)
        if not eq:
            return {"out": [], "in": []}
        eq_id = eq["id"]
        out_fns, in_fns = [], []
        for e in self._edges_by_type.get("FEEDS_INTO", []):
            if e["from"] == eq_id:
                tgt = self._eq_by_id.get(e["to"])
                if tgt:
                    out_fns.append(tgt["func_name"])
            elif e["to"] == eq_id:
                src = self._eq_by_id.get(e["from"])
                if src:
                    in_fns.append(src["func_name"])
        return {"out": out_fns, "in": in_fns}

    def list_equations(self, *, domain: str | None = None,
                       sub_domain: str | None = None, limit: int = 0) -> list[dict[str, Any]]:
        results = []
        for eq in self.equations:
            if domain and domain.lower() not in eq.get("domain", "").lower():
                continue
            if sub_domain and sub_domain.lower() not in eq.get("sub_domain", "").lower():
                continue
            results.append(eq)
        return results[:limit] if limit > 0 else results

    def search_equations(self, query: str, *, limit: int = 25) -> list[dict[str, Any]]:
        q = query.lower()
        scored: list[tuple[int, dict[str, Any]]] = []
        for eq in self.equations:
            score = 0
            fn = eq.get("func_name", "").lower()
            hn = eq.get("human_name", "").lower()
            if q == fn: score += 100
            elif q in fn: score += 40
            if q in hn: score += 30
            if q in eq.get("domain", "").lower(): score += 10
            if q in eq.get("sub_domain", "").lower(): score += 10
            if q in eq.get("formula", "").lower(): score += 5
            if q in (eq.get("description") or "").lower(): score += 5
            for word in q.split():
                if word in fn: score += 8
                if word in hn: score += 5
            if score > 0:
                scored.append((score, eq))
        scored.sort(key=lambda t: t[0], reverse=True)
        return [eq for _, eq in scored[:limit]]

    def get_domains(self) -> dict[str, int]:
        c: dict[str, int] = collections.Counter()
        for eq in self.equations:
            c[eq.get("domain", "unknown")] += 1
        return dict(collections.Counter(c).most_common())

    def get_metrics(self, func_name: str) -> dict[str, Any]:
        if not self.analyzed:
            return {}
        result: dict[str, Any] = {}
        algo = self.analyzed.get("algorithm_scores", {})
        for m in ("pagerank", "katz", "betweenness_undirected", "out_degree",
                   "in_degree", "eigenvector", "harmonic", "k_core", "burt_brokerage"):
            scores = algo.get(m) or self.analyzed.get(m, {})
            if scores and func_name in scores:
                result[m] = scores[func_name]
        for key in ("d_c_score", "scc_id_by_func", "orbit_by_func"):
            d = self.analyzed.get(key, {})
            if func_name in d:
                result[key.replace("_by_func", "")] = d[func_name]
        nbrs = self.feeds_into_neighbors(func_name)
        result["feeds_out_count"] = len(nbrs["out"])
        result["feeds_in_count"] = len(nbrs["in"])
        return result

    def get_equation_detail(self, func_name: str) -> dict[str, Any] | None:
        eq = self._eq_by_func.get(func_name)
        if not eq:
            return None
        detail = copy.deepcopy(eq)
        detail["metrics"] = self.get_metrics(func_name)
        detail["feeds_into_neighbors"] = self.feeds_into_neighbors(func_name)
        detail["constraint_nodes"] = self.constraint_nodes_for(func_name)
        if self.analyzed:
            detail["implicit_constraints"] = self.analyzed.get(
                "implicit_constraints_by_func", {}).get(func_name, [])
            detail["edge_case_behaviors"] = self.analyzed.get(
                "edge_case_behavior_by_func", {}).get(func_name, [])
            detail["function_context"] = self.analyzed.get(
                "function_contexts", {}).get(func_name, "")
        return detail


# ═══════════════════════════════════════════════════════════════════════════
# Stack Management & Topological Sort
# ═══════════════════════════════════════════════════════════════════════════

class EquationStacks:
    """Equation stacks — mirrors graph-viewer/src/main.ts stack logic
    and combine.ts markdown export."""

    def __init__(self, graph: GraphData, num_stacks: int = 2) -> None:
        self.graph = graph
        self.stacks: list[list[str]] = [[] for _ in range(num_stacks)]

    def add(self, func_name: str, stack_index: int = 0) -> bool:
        if stack_index < 0 or stack_index >= len(self.stacks):
            raise IndexError(f"Stack {stack_index} out of range (have {len(self.stacks)})")
        if not self.graph.equation_by_func(func_name):
            LOG.warning("Equation not found in IR: %s", func_name)
            return False
        if func_name in self.stacks[stack_index]:
            return False
        self.stacks[stack_index].append(func_name)
        return True

    def add_many(self, func_names: list[str], stack_index: int = 0) -> int:
        return sum(1 for fn in func_names if self.add(fn, stack_index))

    def remove(self, func_name: str, stack_index: int = 0) -> bool:
        if func_name in self.stacks[stack_index]:
            self.stacks[stack_index].remove(func_name)
            return True
        return False

    def clear(self, stack_index: int | None = None) -> None:
        if stack_index is not None:
            self.stacks[stack_index] = []
        else:
            self.stacks = [[] for _ in range(len(self.stacks))]

    def new_stack(self) -> int:
        self.stacks.append([])
        return len(self.stacks) - 1

    def summary(self) -> list[dict[str, Any]]:
        return [{"index": i, "count": len(s), "func_names": list(s)}
                for i, s in enumerate(self.stacks)]

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.stacks, fh, indent=2)

    def load(self, path: str | Path) -> None:
        with open(Path(path), encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, list) and all(isinstance(s, list) for s in data):
            self.stacks = data
        else:
            raise ValueError(f"Invalid stacks format in {path}")

    # -- Kahn topological sort (exact match to combine.ts:topoSortFeedsInto)

    def topo_sort_feeds_into(self, func_names: set[str]) -> list[str]:
        if not func_names:
            return []
        id2fn: dict[str, str] = {}
        if self.graph.ir:
            for eq in self.graph.ir.get("equations", []):
                id2fn[eq["id"]] = eq["func_name"]
        in_count: dict[str, int] = {f: 0 for f in func_names}
        outs: dict[str, list[str]] = {f: [] for f in func_names}
        for e in self.graph.edges("FEEDS_INTO"):
            frm = id2fn.get(e["from"])
            to = id2fn.get(e["to"])
            if not frm or not to or frm not in func_names or to not in func_names:
                continue
            outs[frm].append(to)
            in_count[to] = in_count.get(to, 0) + 1
        queue = sorted(f for f in func_names if in_count.get(f, 0) == 0)
        result: list[str] = []
        while queue:
            u = queue.pop(0)
            result.append(u)
            for w in outs.get(u, []):
                in_count[w] -= 1
                if in_count[w] == 0:
                    queue.append(w)
                    queue.sort()
        if len(result) < len(func_names):
            result.extend(sorted(f for f in func_names if f not in result))
        return result

    # -- Markdown (exact match to combine.ts:formatStackedCombinedReport)

    def format_stacked_combined_report(self) -> str:
        lines: list[str] = ["# Stacked equation sets", ""]
        for i, stack in enumerate(self.stacks):
            layer = list(dict.fromkeys(fn for fn in stack if fn))
            if not layer:
                continue
            order = self.topo_sort_feeds_into(set(layer))
            lines.append(f"## Layer {i + 1} ({len(layer)} equations)")
            lines.append("")
            for fname in order:
                eq = self.graph.equation_by_func(fname)
                if not eq:
                    continue
                lines.append(f"### {eq['human_name']} \u2014 `{fname}`")
                lines.append("")
                lines.append(f"**Formula:** {eq.get('formula', '')}")
                if eq.get("return_description"):
                    lines.append(f"**Return:** {eq['return_description']}")
                if eq.get("description"):
                    lines.append(f"**Description:** {eq['description']}")
                lines.append("")
        union = set()
        for stack in self.stacks:
            union.update(fn for fn in stack if fn)
        if union:
            merged = self.topo_sort_feeds_into(union)
            lines.append("## Merged execution order (FEEDS_INTO over all layers)")
            lines.append("")
            for step, fname in enumerate(merged, 1):
                eq = self.graph.equation_by_func(fname)
                if not eq:
                    continue
                lines.append(f"{step}. **{eq['human_name']}** (`{fname}`) \u2014 {eq.get('formula', '')}")
            lines.append("")
        return "\n".join(lines)

    def format_detailed_report(self) -> str:
        """Extended markdown with params, enrichment, metrics — feeds
        full_evaluation_package.json assembly."""
        md_cfg = self.graph.cfg.get("markdown", {})
        lines: list[str] = ["# Stacked Equation Sets \u2014 Detailed Report", ""]
        for i, stack in enumerate(self.stacks):
            layer = list(dict.fromkeys(fn for fn in stack if fn))
            if not layer:
                continue
            order = self.topo_sort_feeds_into(set(layer))
            lines.append(f"## Layer {i + 1} ({len(layer)} equations)")
            lines.append("")
            for fname in order:
                d = self.graph.get_equation_detail(fname)
                if not d:
                    continue
                lines.append(f"### {d['human_name']} \u2014 `{fname}`")
                lines.append("")
                lines.append(f"- **Domain:** {d.get('domain', '')} / {d.get('sub_domain', '')}")
                if md_cfg.get("include_formula", True):
                    lines.append(f"- **Formula:** {d.get('formula', '')}")
                if md_cfg.get("include_return_description", True) and d.get("return_description"):
                    lines.append(f"- **Return:** {d['return_description']}")
                if md_cfg.get("include_description", True) and d.get("description"):
                    lines.append(f"- **Description:** {d['description']}")
                if md_cfg.get("include_params", False):
                    for p in d.get("params", []):
                        lines.append(f"  - `{p['name']}`: {p.get('definition') or p.get('desc', '')}")
                if md_cfg.get("include_computation_steps", False):
                    for si, s in enumerate(d.get("computation_steps", []), 1):
                        lines.append(f"  {si}. {s}")
                if md_cfg.get("include_enrichment", False):
                    en = d.get("enrichment") or {}
                    for k in ("formal_definition", "use_case", "common_errors", "exception_cases"):
                        if en.get(k):
                            lines.append(f"**{k.replace('_', ' ').title()}:** {en[k]}")
                m = d.get("metrics", {})
                parts = [f"{k}={m[k]:.6f}" for k in ("pagerank", "d_c_score", "katz") if k in m]
                if parts:
                    lines.append(f"**Metrics:** {', '.join(parts)}")
                nbrs = d.get("feeds_into_neighbors", {})
                if nbrs.get("out"):
                    lines.append(f"**Feeds into:** {', '.join(f'`{x}`' for x in nbrs['out'])}")
                if nbrs.get("in"):
                    lines.append(f"**Fed by:** {', '.join(f'`{x}`' for x in nbrs['in'])}")
                lines.append("")
        union = set()
        for stack in self.stacks:
            union.update(fn for fn in stack if fn)
        if union:
            merged = self.topo_sort_feeds_into(union)
            lines.append("## Merged execution order (FEEDS_INTO over all layers)")
            lines.append("")
            for step, fname in enumerate(merged, 1):
                eq = self.graph.equation_by_func(fname)
                if eq:
                    lines.append(f"{step}. **{eq['human_name']}** (`{fname}`) \u2014 {eq.get('formula', '')}")
            lines.append("")
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# Viewer Manager (Phase J)
# ═══════════════════════════════════════════════════════════════════════════

class ViewerManager:
    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.viewer_root = _p(cfg, cfg["viewer"]["root"])
        self._dev_proc: subprocess.Popen[str] | None = None

    def _npm(self) -> str:
        return "npm.cmd" if platform.system() == "Windows" else "npm"

    def install(self) -> None:
        if not (self.viewer_root / "node_modules").exists():
            LOG.info("npm install ...")
            subprocess.run([self._npm(), "install"], cwd=str(self.viewer_root), check=True)

    def dev(self, *, port: int | None = None) -> subprocess.Popen[str]:
        self.install()
        p = port or self.cfg["services"]["viewer"]["port"]
        self._dev_proc = subprocess.Popen(
            [self._npm(), "run", "dev"],
            cwd=str(self.viewer_root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        LOG.info("Viewer dev server PID %d -> http://localhost:%d/", self._dev_proc.pid, p)
        return self._dev_proc

    def stop_dev(self) -> None:
        if self._dev_proc and self._dev_proc.poll() is None:
            self._dev_proc.terminate()
            self._dev_proc.wait(timeout=10)
            self._dev_proc = None

    def build_static(self) -> Path:
        # build_static is where the html.index file is first created
        """
          How the 4 JSON files from Phases A-I flow into the viewer

          At runtime (when a user opens index.html in a browser), the
          viewer fetches 4 JSON files. These were placed in
          graph-viewer/public/ by Phase I:

          ---
          File 1: finance_graph_ir.json (Phase F — required)

          Produced by: Go parser reading financial_functions.py
          Data path: Phase A (download Python source) → Phase F (Go
          parser) → Phase I (copy to viewer)

          What the viewer uses it for:

          ┌─────────────────────────┬─────────────────────────────┐
          │        IR field         │       Viewer feature        │
          ├─────────────────────────┼─────────────────────────────┤
          │                         │ Main graph nodes — each     │
          │ equations[] (813        │ equation is a circle with   │
          │ objects)                │ func_name, domain, formula, │
          │                         │  description, params        │
          ├─────────────────────────┼─────────────────────────────┤
          │ parameter_nodes[]       │ Parameter nodes shown as    │
          │ (~2325 objects)         │ smaller circles, linked to  │
          │                         │ equations                   │
          ├─────────────────────────┼─────────────────────────────┤
          │ edges[] (FEEDS_INTO,    │ Lines connecting nodes —    │
          │ SHARED_INPUT,           │ color-coded by edge type    │
          │ USES_PARAMETER)         │                             │
          ├─────────────────────────┼─────────────────────────────┤
          │ stats                   │ Status bar counts           │
          └─────────────────────────┴─────────────────────────────┘

          ---
          File 2: finance_graph_analyzed.json (Phase H — optional)

          Produced by: Rust centrality analyzer
          Data path: Phase F (IR) + Phase D (enrichment) → Phase H
          (Rust analysis) → Phase I (copy to viewer)

          What the viewer uses it for:

          Analyzed field: algorithm_scores.pagerank/katz/betweenness/e
          igenvector/harmonic/k_core/burt_brokerage
          Viewer feature: Highlight dropdown — select an algorithm,
            top-N nodes glow by score
          ────────────────────────────────────────
          Analyzed field: d_c_score
          Viewer feature: D_C difficulty column in detail panel
          ────────────────────────────────────────
          Analyzed field: orbit_by_func, scc_id_by_func, cyclic_funcs
          Viewer feature: Orbit badge, SCC grouping, cycle detection
            display
          ────────────────────────────────────────
          Analyzed field: function_contexts (from Phase D via H)
          Viewer feature: "Context" tab in equation detail panel
          ────────────────────────────────────────
          Analyzed field: implicit_constraints_by_func (from Phase D
            via H)
          Viewer feature: "Constraints" tab — lists implicit
            constraints with type/binding
          ────────────────────────────────────────
          Analyzed field: edge_case_behavior_by_func (from Phase D via

            H)
          Viewer feature: "Edge Cases" tab
          ────────────────────────────────────────
          Analyzed field: param_canonical_primary,
          param_economic_types
            (from Phase D via H)
          Viewer feature: Parameter tooltips showing canonical names
            and economic types
          ────────────────────────────────────────
          Analyzed field: variable_candidates (from Phase D via H)
          Viewer feature: Variable mode — canonical variables with
            aliases, orbits, defining equations
          ────────────────────────────────────────
          Analyzed field: top_by_pagerank, top_by_d_c, top_by_orbit
          Viewer feature: Ranked top-32 lists in sidebar
          ────────────────────────────────────────
          Analyzed field: shared_param_collision_counts
          Viewer feature: Collision count badge on parameters

          ---
          File 3: constraint_graph_ir.json (Phase G — optional)

          Produced by: Go constraint graph builder
          Data path: Phase F (IR) + Phase D (enrichment) → Phase G (Go
           builder) → Phase I (copy to viewer)

          What the viewer uses it for:

          ┌────────────────────────────┬──────────────────────────┐
          │          CG field          │      Viewer feature      │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Orange satellite circles │
          │ EDGE_CASE                  │  around parent equation  │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Amber circles showing    │
          │ THRESHOLD                  │ min/max bounds           │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Purple circles for       │
          │ OVERLAY                    │ conventions/instrument   │
          │                            │ scope                    │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Green circles for        │
          │ BRANCH_CONDITION           │ if/elif conditions       │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Blue circles             │
          │ TERM_DISTINCTION           │ (never_stated) for param │
          │                            │  name collisions         │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Cyan circles             │
          │ CROSS_PROCEDURE            │ (never_stated) for       │
          │                            │ cross-domain params      │
          ├────────────────────────────┼──────────────────────────┤
          │ nodes[] with node_type =   │ Never_stated error       │
          │ COMMON_ERROR_AVOIDANCE     │ avoidance nodes          │
          ├────────────────────────────┼──────────────────────────┤
          │ edges[] (REQUIRES,         │ Additional colored lines │
          │ CONFLICTS, CONSISTENCY,    │  between constraint      │
          │ TEMPORAL_BEFORE, etc.)     │ nodes                    │
          ├────────────────────────────┼──────────────────────────┤
          │ never_stated flag          │ Dashed border on         │
          │                            │ never_stated nodes       │
          ├────────────────────────────┼──────────────────────────┤
          │                            │ Size scaling of          │
          │ d_c_weight                 │ constraint nodes by      │
          │                            │ difficulty weight        │
          └────────────────────────────┴──────────────────────────┘

          ---
          File 4: tracer_kb_variable_graph.json (Phase I — optional)

          Produced by: build_variable_graph.py reading
          tracer_kb_graph_full.json
          Data path: Phases F+G+H → Phase I (build_graph_export.py
          merges all → build_variable_graph.py extracts variable view)
           → Phase I (copy to viewer)

          What the viewer uses it for:

          ┌────────────────────────────────┬──────────────────────┐
          │      Variable graph field      │    Viewer feature    │
          ├────────────────────────────────┼──────────────────────┤
          │                                │ Primary nodes in     │
          │ variables[]                    │ variable mode — each │
          │                                │  canonical variable  │
          │                                │ as a circle          │
          ├────────────────────────────────┼──────────────────────┤
          │ edges[] with edge_type =       │ Links from equations │
          │ EQUATION_USES_VARIABLE         │  to variables        │
          ├────────────────────────────────┼──────────────────────┤
          │ edges[] with edge_type =       │ Links from equations │
          │ EQUATION_PRODUCES_VARIABLE     │  to output variables │
          ├────────────────────────────────┼──────────────────────┤
          │ edges[] with edge_type =       │ Data flow at         │
          │ FEEDS_INTO                     │ equation level       │
          ├────────────────────────────────┼──────────────────────┤
          │                                │ Equations sharing    │
          │ edges[] with edge_type =       │ variables, with      │
          │ SHARED_INPUT                   │ resolved variable    │
          │                                │ name                 │
          ├────────────────────────────────┼──────────────────────┤
          │                                │ Tooltip showing      │
          │ input_bindings,                │ which equations      │
          │ output_bindings per variable   │ use/produce this     │
          │                                │ variable             │
          └────────────────────────────────┴──────────────────────┘

        """

        self.install()
        subprocess.run([self._npm(), "run", "build"], cwd=str(self.viewer_root), check=True)
        dist = self.viewer_root / "dist"
        out_html = _p(self.cfg, self.cfg["output"]["html"])
        _ensure_parent(out_html)
        src_html = dist / "index.html"
        if src_html.exists():
            shutil.copy2(str(src_html), str(out_html))
            assets_src, assets_dst = dist / "assets", out_html.parent / "assets"
            if assets_src.exists():
                if assets_dst.exists():
                    shutil.rmtree(str(assets_dst))
                shutil.copytree(str(assets_src), str(assets_dst))
        LOG.info("Static build -> %s", out_html)
        return dist

    def serve_static(self, *, port: int | None = None) -> subprocess.Popen[str]:
        p = port or self.cfg["services"]["viewer"]["port"]
        proc = subprocess.Popen(
            [self._npm(), "run", "preview", "--", "--port", str(p)],
            cwd=str(self.viewer_root), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        LOG.info("Static server PID %d -> http://localhost:%d/", proc.pid, p)
        return proc


# ═══════════════════════════════════════════════════════════════════════════
# Markdown Export
# ═══════════════════════════════════════════════════════════════════════════

def export_markdown(stacks: EquationStacks, output_path: str | Path | None = None,
                    *, detailed: bool = False) -> str:
    md = stacks.format_detailed_report() if detailed else stacks.format_stacked_combined_report()
    if output_path:
        output_path = Path(output_path)
        _ensure_parent(output_path)
        output_path.write_text(md, encoding="utf-8")
        LOG.info("Markdown -> %s (%d chars)", output_path, len(md))
    return md


# ═══════════════════════════════════════════════════════════════════════════
# Top-Level Facade
# ═══════════════════════════════════════════════════════════════════════════
"""This class manages the entire operation of the graph"""
class KnowledgeGraphPipeline:
    """Top-level facade.

    ::

        pipe = KnowledgeGraphPipeline()
        pipe.build()                         # full A-J pipeline
        pipe.load_data()                     # load created artifacts
        pipe.select(["func_a", "func_b"])
        md = pipe.export("out.md")
    """

    def __init__(self, config_path: str | Path | None = None) -> None:
        self.cfg = load_config(config_path)
        self.builder = BuildPipeline(self.cfg)
        self.graph = GraphData(self.cfg)
        self.stacks: EquationStacks | None = None
        self.viewer = ViewerManager(self.cfg)

    def build(self, *, phase: str | None = None, from_phase: str | None = None) -> Any:
        if phase:
            return self.builder.build_single_phase(phase)
        if from_phase:
            return self.builder.build_from_phase(from_phase)
        return self.builder.build_all()

    def status(self) -> dict[str, dict[str, bool]]:
        return self.builder.status()

    def load_data(self) -> GraphData:
        self.graph.load()
        self.stacks = EquationStacks(self.graph)
        return self.graph

    def _ensure_loaded(self) -> None:
        if self.graph.ir is None:
            self.load_data()

    def list_equations(self, **kw: Any) -> list[dict[str, Any]]:
        self._ensure_loaded()
        return self.graph.list_equations(**kw)

    def search(self, query: str, **kw: Any) -> list[dict[str, Any]]:
        self._ensure_loaded()
        return self.graph.search_equations(query, **kw)

    def detail(self, func_name: str) -> dict[str, Any] | None:
        self._ensure_loaded()
        return self.graph.get_equation_detail(func_name)

    def domains(self) -> dict[str, int]:
        self._ensure_loaded()
        return self.graph.get_domains()

    def metrics(self, func_name: str) -> dict[str, Any]:
        self._ensure_loaded()
        return self.graph.get_metrics(func_name)

    def select(self, func_names: list[str], stack: int = 0) -> int:
        self._ensure_loaded()
        assert self.stacks is not None
        return self.stacks.add_many(func_names, stack)

    def clear_stacks(self) -> None:
        if self.stacks:
            self.stacks.clear()

    def save_stacks(self, path: str | Path) -> None:
        if self.stacks:
            self.stacks.save(path)

    def load_stacks(self, path: str | Path) -> None:
        self._ensure_loaded()
        assert self.stacks is not None
        self.stacks.load(path)

    def merge(self, *, detailed: bool = False) -> str:
        self._ensure_loaded()
        assert self.stacks is not None
        return self.stacks.format_detailed_report() if detailed else self.stacks.format_stacked_combined_report()

    def export(self, output_path: str | Path | None = None, *, detailed: bool = False) -> str:
        self._ensure_loaded()
        assert self.stacks is not None
        if output_path is None:
            output_path = _p(self.cfg, self.cfg["output"]["markdown"])
        return export_markdown(self.stacks, output_path, detailed=detailed)

    def serve(self, *, port: int | None = None, build_static: bool = False) -> Any:
        if build_static:
            self.viewer.build_static()
            return self.viewer.serve_static(port=port)
        return self.viewer.dev(port=port)

    def build_html(self) -> Path:
        return self.viewer.build_static()


# ═══════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════

def _fmt_eq(eq: dict[str, Any], metrics: dict[str, Any] | None = None) -> str:
    fn = eq["func_name"]
    hn = eq.get("human_name", "")
    dm = eq.get("domain", "")
    pr = f"  PR={metrics['pagerank']:.6f}" if metrics and "pagerank" in metrics else ""
    return f"  {fn:<50s} {hn:<40s} [{dm}]{pr}"


def cli_main(argv: list[str] | None = None) -> Any:
    parser = argparse.ArgumentParser(
        prog="orchestrate_knowledge_graph",
        description="TRACER III Knowledge Graph Pipeline Orchestrator (Phases A-J)",
    )
    parser.add_argument("--config", "-c", default=None)
    parser.add_argument("--verbose", "-v", action="store_true")
    sub = parser.add_subparsers(dest="command")

    p_build = sub.add_parser("build", help="Run pipeline (all phases or specific)")
    p_build.add_argument("--phase", choices=PHASE_ORDER[:10], help="Run single phase")
    p_build.add_argument("--from-phase", choices=PHASE_ORDER[:10], help="Run from this phase onward")

    sub.add_parser("status", help="Show which artifacts exist per phase")

    p_serve = sub.add_parser("serve", help="Start graph viewer")
    p_serve.add_argument("--port", type=int, default=None)
    p_serve.add_argument("--build", action="store_true", dest="build_static")

    sub.add_parser("build-html", help="Build static HTML to output location")

    p_list = sub.add_parser("list", help="List equations")
    p_list.add_argument("--domain", "-d", default=None)
    p_list.add_argument("--sub-domain", "-s", default=None)
    p_list.add_argument("--limit", "-n", type=int, default=0)

    sub.add_parser("domains", help="List domains with counts")

    p_search = sub.add_parser("search", help="Search equations")
    p_search.add_argument("query")
    p_search.add_argument("--limit", "-n", type=int, default=25)

    p_detail = sub.add_parser("detail", help="Full detail for one equation")
    p_detail.add_argument("func_name")

    p_metrics = sub.add_parser("metrics", help="Graph metrics for one equation")
    p_metrics.add_argument("func_name")

    p_select = sub.add_parser("select", help="Add equations to a stack")
    p_select.add_argument("func_names", nargs="+")
    p_select.add_argument("--stack", type=int, default=0)
    p_select.add_argument("--stacks-file", default=None)

    p_merge = sub.add_parser("merge", help="Merge stacks -> markdown")
    p_merge.add_argument("--stacks-file", required=True)
    p_merge.add_argument("--output", "-o", default=None)
    p_merge.add_argument("--detailed", action="store_true")

    p_topo = sub.add_parser("topo", help="Topological sort via FEEDS_INTO")
    p_topo.add_argument("func_names", nargs="+")

    args = parser.parse_args(argv)
    if args.verbose:
        LOG.setLevel(logging.DEBUG)
    if not args.command:
        parser.print_help()
        return

    pipe = KnowledgeGraphPipeline(args.config)

    if args.command == "build":
        pipe.build(phase=args.phase, from_phase=args.from_phase)

    elif args.command == "status":
        st = pipe.status()
        for phase_key, artifacts in st.items():
            phase_letter = phase_key.replace("phase_", "")
            name = PHASE_NAMES.get(phase_letter, "")
            det = "DET" if phase_letter in DETERMINISTIC else "NON-DET"
            all_ok = all(artifacts.values())
            mark = "OK" if all_ok else "MISSING"
            print(f"  {phase_key}  [{det:7s}]  {mark:7s}  {name}")
            for art_name, exists in artifacts.items():
                sym = "+" if exists else "-"
                print(f"    {sym} {art_name}")

    elif args.command == "serve":
        proc = pipe.serve(port=args.port, build_static=args.build_static)
        print(f"Viewer PID {proc.pid}.  Ctrl+C to stop.")
        try:
            proc.wait()
        except KeyboardInterrupt:
            proc.terminate()
            proc.wait()

    elif args.command == "build-html":
        pipe.build_html()

    elif args.command == "list":
        pipe.load_data()
        eqs = pipe.list_equations(domain=args.domain, sub_domain=args.sub_domain, limit=args.limit)
        print(f"Equations: {len(eqs)}")
        for eq in eqs:
            print(_fmt_eq(eq, pipe.metrics(eq["func_name"]) if pipe.graph.analyzed else None))
        return eqs

    elif args.command == "domains":
        import pandas as pd
        pipe.load_data()
        domain_counts = pipe.domains()
        total = sum(domain_counts.values())
        df = pd.DataFrame([
            {"domain": dom, "equations": cnt, "probability": cnt / total}
            for dom, cnt in domain_counts.items()
        ])
        print(df.to_string(index=False))
        return df

    elif args.command == "search":
        pipe.load_data()
        for eq in pipe.search(args.query, limit=args.limit):
            print(_fmt_eq(eq))

    elif args.command == "detail":
        pipe.load_data()
        d = pipe.detail(args.func_name)
        if not d:
            print(f"Not found: {args.func_name}")
            sys.exit(1)
        print(json.dumps(d, indent=2, default=str))

    elif args.command == "metrics":
        pipe.load_data()
        m = pipe.metrics(args.func_name)
        for k, v in sorted(m.items()):
            print(f"  {k:<30s} {v}")

    elif args.command == "select":
        pipe.load_data()
        assert pipe.stacks is not None
        if args.stacks_file and Path(args.stacks_file).exists():
            pipe.load_stacks(args.stacks_file)
        added = pipe.select(args.func_names, stack=args.stack)
        print(f"Added {added} to stack {args.stack}")
        for s in pipe.stacks.summary():
            print(f"  Stack {s['index']}: {s['count']} — {s['func_names']}")
        if args.stacks_file:
            pipe.save_stacks(args.stacks_file)

    elif args.command == "merge":
        pipe.load_data()
        assert pipe.stacks is not None
        pipe.load_stacks(args.stacks_file)
        out = args.output or str(_p(pipe.cfg, pipe.cfg["output"]["markdown"]))
        md = pipe.export(out, detailed=args.detailed)
        print(f"Markdown -> {out} ({len(md)} chars)")
        for line in md.split("\n")[:80]:
            print(line)

    elif args.command == "topo":
        pipe.load_data()
        assert pipe.stacks is not None
        order = pipe.stacks.topo_sort_feeds_into(set(args.func_names))
        for i, fn in enumerate(order, 1):
            eq = pipe.graph.equation_by_func(fn)
            print(f"  {i}. {fn} — {eq['human_name'] if eq else '?'}")


if __name__ == "__main__":
    """Follow the high level graph in section 1 (High-Level Pipeline Flowchart)
    product_analysis\knowledge_graph_creation\graph_pipeline_report_combined.md
    """
    cli_main()

    """
    1.
    to build the required files start with (this is done once while the equation and rag do not change):
      run python orchestrate_knowledge_graph.py build
    2.
    to build the html view:       
      python orchestrate_knowledge_graph.py serve --build 
    3.
    to only get access to html
      run python orchestrate_knowledge_graph.py serve    
    4.
    to get equations use list/search - 
    "equations should be chosen in a smart way using the file constraint_graph_ir.json
    it has a lot of information within it - not necessarily used in GraphData
    constraint_graph_ir.json has rich typed data that the current GraphData class 
    doesn't fully expose. But it does load it
    "
      run python orchestrate_knowledge_graph.py list (give domain, subdomain to limit the search. will print them)   
      run python orchestrate_knowledge_graph.py search (give description. will print them)
    5.
    to add them to the stack
      run python orchestrate_knowledge_graph.py select names of nodes in a list wise (for simple visualization simply names the functions and they will be added automatically as a list)   
    6.
    to create the markdown file (this is the output that feeds 
    the full_evaluation_package.json process) - needs a list of equations names (of the 803) , outputs the markdown file required
        run python orchestrate_knowledge_graph.py merge --stacks-file stacks.json --output out.md
    """



"""
Command: build
  What it does: Runs the full pipeline A through J —
    downloads from S3, extracts docs, builds vector store,
   
    enriches, runs ghost protocol, parses with Go,        
  analyzes        
     with Rust, assembles artifacts, copies to viewer
  Example: build (all phases) or build --phase F (just Go
    parser) or build --from-phase G (G onward)
  ────────────────────────────────────────
  Command: status
  What it does: Checks every artifact from every phase and

    reports which exist on disk and which are missing — so

    you know what's been built and what hasn't
  Example: status
  ────────────────────────────────────────
  Command: serve
  What it does: Starts the graph viewer (npm dev server on

    port 5179) so you can open http://localhost:5179/ in a

    browser and interact with the knowledge graph visually
  Example: serve or serve --build (static HTML first)
  ────────────────────────────────────────
  Command: list
  What it does: Prints all 813 equations from the IR with
    func_name, human_name, domain, PageRank
  Example: list or list --domain equity_valuation or list
    --limit 20
  ────────────────────────────────────────
  Command: search
  What it does: Full-text search across equation names,
    domains, formulas, descriptions — ranked by relevance
  Example: search "black scholes" or search "dcf
  valuation"
  ────────────────────────────────────────
  Command: detail
  What it does: Prints the full JSON detail for one
    equation — all 6 tabs worth (formula, params, steps,
    Python code, metrics, enrichment, constraint nodes)
  Example: detail calculate_black_scholes_call
  ────────────────────────────────────────
  Command: metrics
  What it does: Shows graph centrality scores for one
    equation — PageRank, Katz, betweenness, D_C, orbit,
    feeds in/out counts
  Example: metrics calculate_dcf_valuation
  ────────────────────────────────────────
  Command: select
  What it does: Adds equations to a stack (persisted to a
    JSON file) — this is the "choose nodes" step
  Example: select func_a func_b --stack 0 --stacks-file
    stacks.json
  ────────────────────────────────────────
  Command: merge
  What it does: Loads stacks, topologically sorts by
    FEEDS_INTO, generates markdown, writes to disk — this
    is the output that feeds the
    full_evaluation_package.json process
  Example: merge --stacks-file stacks.json --output out.md
  ────────────────────────────────────────
  Command: topo
  What it does: Just shows the topological sort order for
    given functions without writing anything
  Example: topo func_a func_b func_c
  ────────────────────────────────────────
  Command: build-html
  What it does: Builds the static HTML viewer (runs npm
  run
    build) and copies index.html + assets to the output
    directory
  Example: build-html

  The typical workflow in order:

  1. build — create all the data from scratch
  2. status — verify everything was created
  3. list or search — find the equations you want
  4. select — pick them into stacks
  5. merge — produce the markdown for
  full_evaluation_package.json assembly
  
  * In pycharm, for example: In the Parameters field, type: build - no need for any calling string. simply build
"""