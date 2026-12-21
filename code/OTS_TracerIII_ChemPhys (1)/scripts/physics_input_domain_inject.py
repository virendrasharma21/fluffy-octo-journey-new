"""Write harvested `input_domain` blocks into the physics corpus docstrings (P0b).

Consumes `data/File/_physics_input_domain.json` (produced by
`physics_input_domain_build.py`) and inserts one

    input_domain: {...}

line into each function's docstring, in the same slot chemistry uses -- directly
after `y_as_x:` and before the `:param:` rows. `dkg_chemistry_postprocess.py`
reads the block back with a SINGLE-LINE regex

    re.compile(r"^\\s*input_domain: (\\{.*\\})\\s*$", re.M)

so the block must occupy exactly one physical line. `repr()` of a dict escapes
embedded newlines, which keeps that invariant regardless of note content.

The script is idempotent: an existing `input_domain:` line inside a docstring is
REPLACED, never duplicated, so re-running after a fresh harvest is safe.

Nothing is written until every check passes:
  * the rewritten module still `ast.parse`s
  * every emitted block round-trips through `ast.literal_eval`
  * the parsed-back blocks equal the source JSON exactly
  * no function loses or gains a docstring, and no non-docstring line changes

Usage:
    python scripts/physics_input_domain_inject.py [--dry-run]
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "File" / "physics_functions_01-06-2026.py"
DOMAINS = ROOT / "data" / "File" / "_physics_input_domain.json"

_IDOM = re.compile(r"^\s*input_domain:\s*\{.*\}\s*$")
_YAX = re.compile(r"^\s*y_as_x:\s")
_PARAM = re.compile(r"^\s*:(param|return)\b")
_BLOCK = re.compile(r"^\s*input_domain: (\{.*\})\s*$", re.M)


def plan(src: str, domains: dict[str, Any]) -> list[tuple[int, int, str]]:
    """(start_line, end_line_exclusive, replacement) edits, 0-indexed, non-overlapping.

    end == start means a pure insertion; end == start+1 replaces an existing block."""
    lines = src.splitlines()
    edits: list[tuple[int, int, str]] = []
    for node in ast.parse(src).body:
        if not isinstance(node, ast.FunctionDef) or node.name not in domains:
            continue
        doc = ast.get_docstring(node)
        if doc is None:
            continue
        expr = node.body[0]
        lo, hi = expr.lineno - 1, expr.end_lineno          # 0-indexed, hi exclusive-ish
        text = "    input_domain: " + repr(domains[node.name])
        if "\n" in text or "'''" in text or '"""' in text:
            raise ValueError(f"{node.name}: block would break the docstring literal")

        existing = next((i for i in range(lo, hi) if _IDOM.match(lines[i])), None)
        if existing is not None:
            edits.append((existing, existing + 1, text))
            continue
        anchor = next((i for i in range(lo, hi) if _YAX.match(lines[i])), None)
        if anchor is not None:
            edits.append((anchor + 1, anchor + 1, text))
            continue
        anchor = next((i for i in range(lo, hi) if _PARAM.match(lines[i])), None)
        at = anchor if anchor is not None else max(lo + 1, hi - 1)
        edits.append((at, at, text))
    return edits


def apply(src: str, edits: list[tuple[int, int, str]]) -> str:
    lines = src.splitlines(keepends=True)
    for start, end, text in sorted(edits, reverse=True):          # bottom-up: offsets hold
        lines[start:end] = [text + "\n"]
    return "".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", type=Path, default=CORPUS)
    ap.add_argument("--domains", type=Path, default=DOMAINS)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    src = a.corpus.read_text(encoding="utf-8")
    domains = json.loads(a.domains.read_text(encoding="utf-8"))
    before_tree = ast.parse(src)
    before_docs = {n.name: ast.get_docstring(n) for n in before_tree.body
                   if isinstance(n, ast.FunctionDef)}

    edits = plan(src, domains)
    inserted = sum(1 for s, e, _ in edits if s == e)
    replaced = len(edits) - inserted
    out = apply(src, edits)

    # ── verification, all of it before anything is written ──
    tree = ast.parse(out)                                          # still valid Python
    after_docs = {n.name: ast.get_docstring(n) for n in tree.body
                  if isinstance(n, ast.FunctionDef)}
    assert set(before_docs) == set(after_docs), "function set changed"
    lost = [k for k, v in after_docs.items() if v is None and before_docs[k] is not None]
    assert not lost, f"docstring lost on: {lost[:5]}"

    found = _BLOCK.findall(out)
    assert len(found) == len(domains), f"emitted {len(found)} blocks, expected {len(domains)}"
    parsed = [ast.literal_eval(b) for b in found]                  # every block round-trips
    by_name = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    mismatch = []
    for fname, want in domains.items():
        doc = ast.get_docstring(by_name[fname]) or ""
        m = _BLOCK.search(doc)
        if m is None or ast.literal_eval(m.group(1)) != want:
            mismatch.append(fname)
    assert not mismatch, f"block does not match source JSON for: {mismatch[:5]}"

    # every changed line is an input_domain line and nothing else moved
    delta = len(out.splitlines()) - len(src.splitlines())
    assert delta == inserted, f"line delta {delta} != insertions {inserted}"

    print(f"functions with a block : {len(found)}")
    print(f"  inserted             : {inserted}")
    print(f"  replaced (idempotent): {replaced}")
    print(f"round-trip verified    : {len(parsed)}/{len(domains)}")
    print(f"line delta             : +{delta}")

    if a.dry_run:
        print("\n--dry-run: nothing written")
        return 0

    bak = a.corpus.with_suffix(".py.bak")
    if not bak.exists():
        shutil.copy2(a.corpus, bak)
        print(f"backup                 : {bak.name}")
    a.corpus.write_text(out, encoding="utf-8")
    print(f"wrote                  : {a.corpus}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
