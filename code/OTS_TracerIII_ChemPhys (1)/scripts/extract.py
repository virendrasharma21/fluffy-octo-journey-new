#!/usr/bin/env python3
"""
Parse financial_functions_*.py into corpus_extracted.json (stdlib only).
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import textwrap
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RE_DOMAIN = re.compile(r"domain:\s*\['([^']+)'\]", re.IGNORECASE)
RE_DOMAIN_ALT = re.compile(r'domain:\s*\[\s*"([^"]+)"\s*\]', re.IGNORECASE)
RE_SUBDOMAIN = re.compile(r"subdomain:\s*\[([^\]]+)\]", re.IGNORECASE)
RE_FUNCTION = re.compile(r'function:\s*"([^"]*)"', re.IGNORECASE)
RE_Y_AS_X = re.compile(r"y_as_x:\s*\[([^\]]*)\]", re.IGNORECASE | re.DOTALL)
RE_PARAM = re.compile(r':param\s+(\w+):\s*"([^"]*)"', re.IGNORECASE)
RE_RETURN = re.compile(r':return:\s*"([^"]*)"', re.IGNORECASE)


def _unparse(node: ast.AST | None) -> str | None:
    if node is None:
        return None
    if hasattr(ast, "unparse"):
        return ast.unparse(node)
    raise RuntimeError("Python 3.9+ required for ast.unparse (default extraction)")


def _parse_subdomains(raw: str) -> list[str]:
    parts = re.findall(r"'([^']*)'|\"([^\"]*)\"", raw)
    out: list[str] = []
    for a, b in parts:
        s = (a or b).strip()
        if s:
            out.append(s)
    if not out:
        for chunk in raw.split(","):
            s = chunk.strip().strip("'\"")
            if s:
                out.append(s)
    return out


def _parse_y_as_x(raw: str) -> list[str]:
    out: list[str] = []
    for chunk in raw.split(","):
        s = chunk.strip().strip("'\"")
        if s and s != "''":
            out.append(s)
    return out


def _extract_doc_fields(doc: str | None) -> dict[str, Any]:
    if not doc:
        return {
            "domain": "",
            "subdomain": [],
            "function_desc": "",
            "y_as_x": [],
            "params_from_doc": {},
            "return_desc": "",
        }
    domain = ""
    if m := RE_DOMAIN.search(doc):
        domain = m.group(1).strip()
    elif m := RE_DOMAIN_ALT.search(doc):
        domain = m.group(1).strip()

    subdomain: list[str] = []
    if m := RE_SUBDOMAIN.search(doc):
        subdomain = _parse_subdomains(m.group(1))

    function_desc = ""
    if m := RE_FUNCTION.search(doc):
        function_desc = m.group(1).strip()

    y_as_x: list[str] = []
    if m := RE_Y_AS_X.search(doc):
        y_as_x = _parse_y_as_x(m.group(1))

    params_from_doc: dict[str, str] = {}
    for name, desc in RE_PARAM.findall(doc):
        params_from_doc[name] = desc

    return_desc = ""
    if m := RE_RETURN.search(doc):
        return_desc = m.group(1).strip()

    return {
        "domain": domain,
        "subdomain": subdomain,
        "function_desc": function_desc,
        "y_as_x": y_as_x,
        "params_from_doc": params_from_doc,
        "return_desc": return_desc,
    }


def _skip_docstring_lines(lines: list[str], start: int) -> int:
    """Advance index past optional docstring; start points at line after 'def ...:'."""
    i = start
    n = len(lines)
    while i < n and not lines[i].strip():
        i += 1
    if i >= n:
        return i
    stripped = lines[i].strip()
    if stripped in ("'''", '"""'):
        quote = stripped[:3]
        i += 1
        while i < n:
            if quote in lines[i]:
                i += 1
                break
            i += 1
        return i
    if stripped.startswith("'''") and stripped.endswith("'''") and len(stripped) >= 6:
        return i + 1
    if stripped.startswith('"""') and stripped.endswith('"""') and len(stripped) >= 6:
        return i + 1
    if stripped.startswith("'''") or stripped.startswith('"""'):
        quote = stripped[:3]
        if stripped.endswith(quote) and len(stripped) >= 6:
            return i + 1
        i += 1
        while i < n:
            if quote in lines[i]:
                i += 1
                break
            i += 1
    return i


def _extract_implementation(file_lines: list[str], node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    start = node.lineno - 1
    end = node.end_lineno
    chunk = file_lines[start:end]
    if not chunk:
        return ""
    rel = _skip_docstring_lines(chunk, 1)
    body = chunk[rel:]
    text = "\n".join(body)
    return textwrap.dedent(text).strip()


def _function_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = node.args
    parts: list[str] = []
    for a in args.args:
        if a.arg == "self":
            continue
        parts.append(a.arg)
    inner = ", ".join(parts)
    prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
    return f"{prefix}{node.name}({inner})"


def _params_and_defaults(node: ast.FunctionDef | ast.AsyncFunctionDef) -> tuple[list[str], dict[str, Any]]:
    raw_args = list(node.args.args)
    if raw_args and raw_args[0].arg == "self":
        raw_args = raw_args[1:]
    params = [a.arg for a in raw_args]
    defaults = list(node.args.defaults)
    n = len(params)
    d = len(defaults)
    param_defaults: dict[str, Any] = {p: None for p in params}
    for i, p in enumerate(params):
        di = i - (n - d)
        if di >= 0:
            param_defaults[p] = _unparse(defaults[di])
    return params, param_defaults


def _build_params_dict(
    params: list[str], param_defaults: dict[str, Any], params_from_doc: dict[str, str]
) -> tuple[dict[str, str], dict[str, Any]]:
    desc: dict[str, str] = {}
    defaults_out: dict[str, Any] = {}
    for p in params:
        desc[p] = params_from_doc.get(p, "")
        defaults_out[p] = param_defaults.get(p)
    return desc, defaults_out


def _sanitize_batch_id(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_") or "batch"


def _union_find(names: list[str], edges: list[tuple[str, str]]) -> dict[str, str]:
    parent = {n: n for n in names}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a, b in edges:
        if a in parent and b in parent:
            union(a, b)
    return parent


def _components(names: list[str], edges: list[tuple[str, str]]) -> list[list[str]]:
    parent = _union_find(names, edges)
    buckets: dict[str, list[str]] = defaultdict(list)
    for n in names:
        buckets[parent[n]].append(n)
    return list(buckets.values())


def _pack_batches(
    group_names: list[str],
    name_to_func: dict[str, dict[str, Any]],
    max_size: int = 20,
) -> list[list[str]]:
    if len(group_names) <= max_size:
        return [group_names]
    edges: list[tuple[str, str]] = []
    gset = set(group_names)
    for fn in group_names:
        f = name_to_func[fn]
        for t in f["y_as_x"]:
            if t in gset:
                edges.append((fn, t))
    comps = _components(group_names, edges)
    comps.sort(key=len, reverse=True)
    batches: list[list[str]] = []
    current: list[str] = []
    for comp in comps:
        if len(comp) > max_size:
            for i in range(0, len(comp), max_size):
                batches.append(comp[i : i + max_size])
            continue
        if len(current) + len(comp) <= max_size:
            current.extend(comp)
        else:
            if current:
                batches.append(current)
            if len(comp) == max_size:
                batches.append(comp)
                current = []
            else:
                current = list(comp)
    if current:
        batches.append(current)
    return batches


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract financial_functions corpus to JSON.")
    ap.add_argument("--input", required=True, help="Path to financial_functions_*.py")
    ap.add_argument("--output", required=True, help="Output corpus_extracted.json")
    args = ap.parse_args()

    path = Path(args.input)
    source = path.read_text(encoding="utf-8", errors="replace")
    file_lines = source.splitlines(keepends=True)
    # Normalize to lines without keepends for slicing alignment with ast lineno
    file_lines_nl = [ln.rstrip("\n\r") for ln in file_lines]

    parse_errors: list[str] = []
    functions: list[dict[str, Any]] = []

    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as e:
        print(f"FATAL: ast.parse failed: {e}", file=sys.stderr)
        sys.exit(1)

    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        try:
            doc = ast.get_docstring(node)
            fields = _extract_doc_fields(doc)
            params, param_defaults = _params_and_defaults(node)
            params_dict, defaults_out = _build_params_dict(
                params, param_defaults, fields["params_from_doc"]
            )
            impl = _extract_implementation(file_lines_nl, node)
            sig = _function_signature(node)
            functions.append(
                {
                    "function_name": node.name,
                    "domain": fields["domain"],
                    "subdomain": fields["subdomain"],
                    "function_desc": fields["function_desc"],
                    "y_as_x": fields["y_as_x"],
                    "params": params_dict,
                    "param_defaults": defaults_out,
                    "return_desc": fields["return_desc"],
                    "implementation": impl,
                    "signature": sig,
                }
            )
        except Exception as ex:  # noqa: BLE001
            parse_errors.append(f"{node.name}: {ex}")

    functions.sort(key=lambda f: f["function_name"])
    n_fn = len(functions)

    all_function_names = {f["function_name"] for f in functions}
    all_param_names: set[str] = set()
    shared_params: dict[str, list[str]] = {}
    for func in functions:
        for pname in func["params"]:
            all_param_names.add(pname)
            shared_params.setdefault(pname, []).append(func["function_name"])
    shared_params = {k: sorted(v) for k, v in shared_params.items() if len(v) >= 2}

    candidate_leaves = sorted(all_param_names - all_function_names)
    derived = sorted(all_param_names & all_function_names)

    dependency_edges: list[dict[str, str]] = []
    for func in functions:
        for target in func["y_as_x"]:
            dependency_edges.append({"from": func["function_name"], "to": target})

    name_to_func = {f["function_name"]: f for f in functions}

    groups: dict[tuple[str, str], list[str]] = defaultdict(list)
    for f in functions:
        dom = f["domain"] or "unspecified"
        sub0 = (f["subdomain"][0] if f["subdomain"] else "unspecified")
        groups[(dom, sub0)].append(f["function_name"])

    batch_seq: dict[str, int] = defaultdict(int)
    batches_out: list[dict[str, Any]] = []

    for (dom, sub0), names in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1])):
        names = sorted(names)
        packed = _pack_batches(names, name_to_func, 20)
        for subpack in packed:
            base_id = f"{_sanitize_batch_id(dom)}__{_sanitize_batch_id(sub0)}"
            batch_seq[base_id] += 1
            n = batch_seq[base_id]
            batch_id = base_id if n == 1 else f"{base_id}_{n}"

            intra: list[str] = []
            sset = set(subpack)
            for fn in subpack:
                for t in name_to_func[fn]["y_as_x"]:
                    if t in sset:
                        intra.append(f"{fn} -> {t}")

            batches_out.append(
                {
                    "batch_id": batch_id,
                    "domain": dom,
                    "subdomain": sub0,
                    "function_names": sorted(subpack),
                    "intra_batch_edges": intra,
                }
            )

    meta = {
        "source_file": path.name,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "function_count": n_fn,
        "unique_param_names": len(all_param_names),
        "candidate_leaf_count": len(candidate_leaves),
        "shared_param_count": len(shared_params),
        "dependency_edge_count": len(dependency_edges),
    }

    out = {
        "metadata": meta,
        "functions": functions,
        "variables": {
            "candidate_leaves": candidate_leaves,
            "derived": derived,
            "shared_params": shared_params,
        },
        "dependency_graph": {"edges": dependency_edges},
        "batches": batches_out,
    }

    Path(args.output).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"functions={n_fn} unique_params={len(all_param_names)} "
        f"candidate_leaves={len(candidate_leaves)} shared_params={len(shared_params)} "
        f"dependency_edges={len(dependency_edges)} batches={len(batches_out)} "
        f"parse_errors={len(parse_errors)}",
        file=sys.stderr,
    )
    for err in parse_errors:
        print(f"parse_error: {err}", file=sys.stderr)


if __name__ == "__main__":
    main()
