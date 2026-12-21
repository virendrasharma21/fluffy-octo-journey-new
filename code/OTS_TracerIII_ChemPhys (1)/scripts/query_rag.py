#!/usr/bin/env python3
"""
query_rag.py — God-Tier CLI for Tracer III RAG/Semantic Search.

Subcommands:
  search  "query"          — vector search (default)
  ircot   "query"          — agentic IRCoT multi-hop
  repl                     — interactive REPL with mode switching
  snippet CHUNK_ID         — fetch full chunk text
  cite    "query"          — citation list only
  explain FUNC_NAME        — graph-aware function explanation
  tables                   — list LanceDB tables

Flags for search:
  --hybrid        BM25 + vector RRF
  --graph         FEEDS_INTO edge expansion
  --hops N        graph hop depth (default 1)
  --raptor        RAPTOR hierarchical context
  --level N       RAPTOR level (1=section, 2=doc)
  --propositions  atomic claim search
  --multi-query   decompose → parallel RRF
  --hyde          hypothetical document embedding
  --rerank        Cohere Rerank 4 Pro
  --chunk-type T  filter: text|table|formula|definition
  --top-k N       results (default 5)
  --threshold F   min score (default 0.0)
  --output FMT    rich|json|table|citations (default rich)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "python"))

from python.tracer_kb.retrieval.retriever import Retriever, ChunkHit, rrf_merge
from python.tracer_kb.retrieval.query_processor import QueryProcessor
from python.tracer_kb.retrieval.ircot import IRCoTAgent

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich import print as rprint
    _RICH = True
    console = Console()
except ImportError:
    _RICH = False
    console = None  # type: ignore

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _retriever() -> Retriever:
    return Retriever(repo_root=REPO_ROOT, lancedb_dir=REPO_ROOT / "lancedb")

def _processor() -> QueryProcessor:
    return QueryProcessor()

def _score_bar(score: float, width: int = 20) -> str:
    filled = int(score * width)
    return "█" * filled + "░" * (width - filled)

def _chunk_type_color(ct: str) -> str:
    return {"formula": "yellow", "table": "cyan", "definition": "green", "text": "white"}.get(ct, "white")

def _render_hit_rich(i: int, hit: ChunkHit) -> None:
    if not _RICH:
        _render_hit_plain(i, hit)
        return
    ct_color = _chunk_type_color(hit.chunk_type)
    score_bar = _score_bar(min(hit.score, 1.0))
    header = (
        f"[bold][{i}][/bold] [{ct_color}]{hit.citation}[/{ct_color}]  "
        f"score: [bold green]{hit.score:.3f}[/bold green]  "
        f"type: [{ct_color}]{hit.chunk_type}[/{ct_color}]"
    )
    body = hit.text[:600] + ("…" if len(hit.text) > 600 else "")
    scores = f"[dim]Vector: {hit.vector_score:.3f}  BM25: {hit.bm25_score:.3f}  Rerank: {hit.rerank_score:.3f}[/dim]"
    console.print(Panel(f"{body}\n\n{scores}", title=header, border_style="dim"))

def _render_hit_plain(i: int, hit: ChunkHit) -> None:
    print(f"\n[{i}] {hit.citation}  score={hit.score:.3f}  type={hit.chunk_type}")
    print("-" * 60)
    print(hit.text[:600])

def _render_hits(hits: list[ChunkHit], fmt: str) -> None:
    if fmt == "json":
        print(json.dumps([{
            "chunk_id": h.chunk_id, "source": h.source, "pages": h.pages,
            "text": h.text, "citation": h.citation, "score": h.score,
            "chunk_type": h.chunk_type, "vector_score": h.vector_score,
            "bm25_score": h.bm25_score, "rerank_score": h.rerank_score,
        } for h in hits], indent=2))
        return

    if fmt == "citations":
        for h in hits:
            print(f"{h.citation}  ({h.score:.3f})")
        return

    if fmt == "table" and _RICH:
        tbl = Table(show_header=True, header_style="bold")
        tbl.add_column("#", style="dim", width=3)
        tbl.add_column("Citation")
        tbl.add_column("Score", justify="right")
        tbl.add_column("Type")
        tbl.add_column("Excerpt")
        for i, h in enumerate(hits, 1):
            tbl.add_row(str(i), h.citation, f"{h.score:.3f}", h.chunk_type, h.text[:120])
        console.print(tbl)
        return

    # Default: rich panels
    for i, h in enumerate(hits, 1):
        _render_hit_rich(i, h)

# ─── Search command ────────────────────────────────────────────────────────────

async def cmd_search(args: argparse.Namespace) -> None:
    r = _retriever()
    query = args.query

    hits: list[ChunkHit] = []

    if args.ircot:
        agent = IRCoTAgent(r, max_iterations=6)
        result = await agent.run(query)
        print(f"\nFinal answer:\n{result.final_answer}")
        if result.citations:
            print(f"\nCitations: {', '.join(result.citations)}")
        return

    if args.propositions:
        phits = await r.search_propositions(query, top_k=args.top_k)
        for i, p in enumerate(phits, 1):
            print(f"\n[{i}] {p.citation}  score={p.score:.3f}")
            print(p.text)
        return

    if args.raptor:
        rhits = await r.search_raptor(query, level=args.level, top_k=args.top_k)
        for i, h in enumerate(rhits, 1):
            print(f"\n[{i}] {h.source} (L{h.level})  score={h.score:.3f}")
            print(h.summary[:400])
        return

    if args.multi_query:
        hits = await r.multi_query_search(query, top_k=args.top_k)
    elif args.graph:
        hits = await r.graph_search(query, top_k=args.top_k, hop_depth=args.hops)
    elif args.hybrid:
        hits = await r.hybrid_search(query, top_k=args.top_k * 2,
                                     chunk_type=args.chunk_type)
        if args.rerank:
            hits = await r.rerank(query, hits, top_k=args.top_k)
        else:
            hits = hits[:args.top_k]
    elif args.hyde:
        proc = _processor()
        hyde_doc = proc.q2d(query)
        hits = await r.search_chunks(hyde_doc, top_k=args.top_k,
                                     chunk_type=args.chunk_type,
                                     threshold=args.threshold)
    else:
        hits = await r.search_chunks(query, top_k=args.top_k,
                                     chunk_type=args.chunk_type,
                                     threshold=args.threshold)
        if args.rerank and hits:
            hits = await r.rerank(query, hits, top_k=args.top_k)

    if not hits:
        print("No results found.")
        return

    _render_hits(hits, args.output)

# ─── Snippet / cite / explain ─────────────────────────────────────────────────

async def cmd_snippet(chunk_id: str) -> None:
    r = _retriever()
    db = r.db
    if "chunks" not in db.list_tables():
        print("No chunks table found.")
        return
    tbl = db.open_table("chunks")
    rows = tbl.search(None).where(f"chunk_id = '{chunk_id}'").limit(1).to_list()
    if not rows:
        print(f"Chunk {chunk_id!r} not found.")
        return
    row = rows[0]
    print(f"\nSource: {row['source']}  Pages: {row.get('pages_json', '')}")
    print(f"Type: {row.get('chunk_type', '?')}  Formula: {row.get('has_formula', False)}")
    print("\n" + row["text"])
    if row.get("parent_text"):
        print("\n--- Parent context ---")
        print(row["parent_text"])

async def cmd_cite(query: str, top_k: int = 10) -> None:
    r = _retriever()
    hits = await r.hybrid_search(query, top_k=top_k)
    hits = await r.rerank(query, hits, top_k=top_k)
    for i, h in enumerate(hits, 1):
        print(f"{i:2}. {h.citation}  ({h.score:.3f})")

async def cmd_explain(func_name: str) -> None:
    r = _retriever()
    hits = await r.graph_search(func_name, top_k=8, hop_depth=2)
    func_hits = await r.search_functions(func_name, top_k=5)
    if func_hits:
        f = func_hits[0]
        print(f"\nFunction: {f.func_name}")
        print(f"Domain:   {f.domain}")
        print(f"Desc:     {f.description}\n")
    print("Related textbook passages:")
    for i, h in enumerate(hits, 1):
        print(f"  [{i}] {h.citation}  {h.text[:150]}")

# ─── Tables command ──────────────────────────────────────────────────────────

def cmd_tables() -> None:
    r = _retriever()
    tables = r.db.list_tables()
    print(f"LanceDB at: {REPO_ROOT / 'lancedb'}")
    print(f"Tables ({len(tables)}):")
    for t in sorted(tables):
        try:
            n = r.db.open_table(t).count_rows()
        except Exception:
            n = "?"
        print(f"  {t:<30} {n} rows")

# ─── REPL ────────────────────────────────────────────────────────────────────

async def cmd_repl() -> None:
    r = _retriever()
    proc = _processor()
    mode = "simple"
    rerank_on = False
    chunk_type: str | None = None
    hops = 1
    top_k = 5

    if _RICH:
        console.print("[bold cyan]Tracer III RAG REPL[/bold cyan]  (type :help for commands, Ctrl-C to exit)")
    else:
        print("Tracer III RAG REPL — :help for commands")

    while True:
        try:
            line = input(f"[{mode}{'|rerank' if rerank_on else ''}]> ").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break

        if not line:
            continue

        if line.startswith(":"):
            parts = line[1:].split()
            cmd = parts[0] if parts else ""
            arg = parts[1] if len(parts) > 1 else ""

            if cmd == "help":
                print("Commands: :mode [simple|hybrid|graph|multi|hyde]  :rerank [on|off]")
                print("          :chunk-type [text|table|formula|definition|off]")
                print("          :hops N  :top-k N  :quit")
            elif cmd == "mode" and arg:
                mode = arg
                print(f"Mode → {mode}")
            elif cmd == "rerank":
                rerank_on = arg == "on"
                print(f"Rerank → {'on' if rerank_on else 'off'}")
            elif cmd == "chunk-type":
                chunk_type = None if arg == "off" else arg
                print(f"chunk-type → {chunk_type}")
            elif cmd == "hops" and arg.isdigit():
                hops = int(arg)
                print(f"Hops → {hops}")
            elif cmd in ("top-k", "topk") and arg.isdigit():
                top_k = int(arg)
                print(f"top-k → {top_k}")
            elif cmd == "quit":
                break
            else:
                print(f"Unknown command: {cmd}")
            continue

        # Execute query based on mode
        if mode == "hybrid":
            hits = await r.hybrid_search(line, top_k=top_k * 2, chunk_type=chunk_type)
        elif mode == "graph":
            hits = await r.graph_search(line, top_k=top_k, hop_depth=hops)
        elif mode == "multi":
            hits = await r.multi_query_search(line, top_k=top_k)
        elif mode == "hyde":
            hyde_doc = proc.q2d(line)
            hits = await r.search_chunks(hyde_doc, top_k=top_k, chunk_type=chunk_type)
        else:
            hits = await r.search_chunks(line, top_k=top_k, chunk_type=chunk_type)

        if rerank_on and hits:
            hits = await r.rerank(line, hits, top_k=top_k)
        else:
            hits = hits[:top_k]

        if not hits:
            print("No results.")
        else:
            _render_hits(hits, "rich" if _RICH else "plain")

# ─── CLI entry ───────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Tracer III RAG CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = ap.add_subparsers(dest="cmd")

    # search
    sp = sub.add_parser("search", help="Semantic search")
    sp.add_argument("query")
    sp.add_argument("--hybrid",       action="store_true")
    sp.add_argument("--graph",        action="store_true")
    sp.add_argument("--hops",         type=int, default=1)
    sp.add_argument("--raptor",       action="store_true")
    sp.add_argument("--level",        type=int, default=1)
    sp.add_argument("--propositions", action="store_true")
    sp.add_argument("--multi-query",  action="store_true", dest="multi_query")
    sp.add_argument("--hyde",         action="store_true")
    sp.add_argument("--rerank",       action="store_true")
    sp.add_argument("--ircot",        action="store_true")
    sp.add_argument("--chunk-type",   default=None, dest="chunk_type",
                    choices=["text", "table", "formula", "definition"])
    sp.add_argument("--top-k",        type=int, default=5, dest="top_k")
    sp.add_argument("--threshold",    type=float, default=0.0)
    sp.add_argument("--output",       default="rich",
                    choices=["rich", "json", "table", "citations"])

    # ircot
    ip = sub.add_parser("ircot", help="IRCoT agentic multi-hop")
    ip.add_argument("query")

    # repl
    sub.add_parser("repl", help="Interactive REPL")

    # snippet
    snp = sub.add_parser("snippet", help="Fetch full chunk text")
    snp.add_argument("chunk_id")

    # cite
    ctp = sub.add_parser("cite", help="Citation list for query")
    ctp.add_argument("query")
    ctp.add_argument("--top-k", type=int, default=10, dest="top_k")

    # explain
    exp = sub.add_parser("explain", help="Graph-aware function explanation")
    exp.add_argument("func_name")

    # tables
    sub.add_parser("tables", help="List LanceDB tables")

    args = ap.parse_args()

    if args.cmd in ("search", None):
        if not hasattr(args, "query"):
            ap.print_help()
            return
        asyncio.run(cmd_search(args))
    elif args.cmd == "ircot":
        class _Args:
            query = args.query
            propositions = False
            raptor = False
            multi_query = False
            graph = False
            hops = 1
            hybrid = False
            hyde = False
            rerank = False
            chunk_type = None
            top_k = 5
            threshold = 0.0
            output = "rich"
            ircot = True
        asyncio.run(cmd_search(_Args()))
    elif args.cmd == "repl":
        asyncio.run(cmd_repl())
    elif args.cmd == "snippet":
        asyncio.run(cmd_snippet(args.chunk_id))
    elif args.cmd == "cite":
        asyncio.run(cmd_cite(args.query, args.top_k))
    elif args.cmd == "explain":
        asyncio.run(cmd_explain(args.func_name))
    elif args.cmd == "tables":
        cmd_tables()
    else:
        ap.print_help()

if __name__ == "__main__":
    main()
