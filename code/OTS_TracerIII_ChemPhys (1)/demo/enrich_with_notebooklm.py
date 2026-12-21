#!/usr/bin/env python3
"""
Enrich financial equation nodes via NotebookLM.

Parses the first N functions from financial_functions_*.py, sends grounding
queries to the NotebookLM notebook via `nlm notebook query`, and writes
enriched nodes + edges under the enrichment output directory (default
`data/enriched/`: enriched_graph.json + enriched_graph.html). Override with
`TRACER_ENRICHMENT_OUTPUT_DIR` or `--output-dir`.

Usage:
    python3 demo/enrich_with_notebooklm.py [--fast-llm] [--limit N] [--py PATH] ...

Speed: **--fast-llm** uses OpenAI + Anthropic only (no `nlm`), defaults to
gpt-4o-mini and claude-haiku-4-5, 8 parallel equations, merge=longest. Override with
ENRICHMENT_OPENAI_MODEL / ENRICHMENT_ANTHROPIC_MODEL.

NLM path: one combined JSON per equation by default; --four-queries is slower.

Multi-model: --swarm / --swarm-merge / --swarm-nlm (see demo/enrichment_swarm.py).

Requires:
    OPENAI_API_KEY + ANTHROPIC_API_KEY for --fast-llm or --swarm; `nlm login` for NLM.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

NOTEBOOK_ID = "b4558f75-10ee-4525-8c16-1f9dd15cf210"
NLM_BIN = os.environ.get("NLM_BIN", "nlm")
DEMO_DIR = Path(__file__).parent


def repo_root() -> Path:
    """Repository root (parent of ``demo/``)."""
    return Path(__file__).resolve().parents[1]


def enrichment_output_dir() -> Path:
    """Canonical directory for enrichment artifacts (JSON + HTML graph)."""
    override = os.environ.get("TRACER_ENRICHMENT_OUTPUT_DIR")
    if override:
        return Path(override).expanduser().resolve()
    return (repo_root() / "data" / "enriched").resolve()


def load_repo_dotenv() -> None:
    """Populate os.environ from repo-root ``.env`` for keys not already set (no extra deps)."""
    path = repo_root() / ".env"
    if not path.is_file():
        return
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError:
        return
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            continue
        key, _, val = s.partition("=")
        key = key.strip()
        if not key or key in os.environ:
            continue
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        os.environ[key] = val

# ── Python function parser ──────────────────────────────────────────────

RE_DEF = re.compile(r"^def\s+(\w+)\s*\(([^)]*)\)\s*:")
RE_DOMAIN = re.compile(r"domain:\s*\[(.+?)\]", re.I)
RE_SUBDOMAIN = re.compile(r"subdomain:\s*\[(.+?)\]", re.I)
RE_FUNCTION = re.compile(r'function:\s*"(.+?)"', re.I)
RE_Y_AS_X = re.compile(r"y_as_x:\s*\[(.+?)\]", re.I)
RE_PARAM = re.compile(r':param\s+(\w+):\s*"(.+?)"', re.I)
RE_RETURN = re.compile(r':return:\s*"(.+?)"', re.I)


@dataclass
class PyFunc:
    name: str
    params: List[Tuple[str, str]]  # (name, description)
    domain: str = ""
    sub_domain: str = ""
    description: str = ""
    y_as_x: List[str] = field(default_factory=list)
    return_desc: str = ""
    body_lines: List[str] = field(default_factory=list)


def parse_py_functions(path: str, limit: int = 0) -> List[PyFunc]:
    fns: List[PyFunc] = []
    current: Optional[PyFunc] = None
    in_doc = False
    doc_lines: List[str] = []
    body_lines: List[str] = []

    def commit():
        nonlocal current, in_doc, doc_lines, body_lines
        if current is None:
            return
        _parse_docstring(current, doc_lines)
        current.body_lines = body_lines
        fns.append(current)
        current = None
        doc_lines = []
        body_lines = []
        in_doc = False

    with open(path, encoding="utf-8") as f:
        for line in f:
            stripped = line.rstrip("\n\r")
            trimmed = stripped.strip()

            m = RE_DEF.match(stripped)
            if m:
                commit()
                if 0 < limit <= len(fns):
                    break
                func_name = m.group(1)
                raw_params = m.group(2)
                params = []
                for p in raw_params.split(","):
                    p = p.strip()
                    if "=" in p:
                        p = p[: p.index("=")].strip()
                    if p and p != "self":
                        params.append((p, ""))
                current = PyFunc(name=func_name, params=params)
                continue

            if current is None:
                continue

            if not in_doc and trimmed in ("'''", '"""'):
                in_doc = True
                continue
            if in_doc:
                if trimmed in ("'''", '"""'):
                    in_doc = False
                    continue
                doc_lines.append(stripped)
                continue

            body_lines.append(stripped)

    commit()
    return fns


def _parse_docstring(fn: PyFunc, lines: List[str]):
    joined = "\n".join(lines)
    m = RE_DOMAIN.search(joined)
    if m:
        fn.domain = _clean_list(m.group(1))
    m = RE_SUBDOMAIN.search(joined)
    if m:
        fn.sub_domain = _clean_list(m.group(1))
    m = RE_FUNCTION.search(joined)
    if m:
        fn.description = m.group(1)
    m = RE_Y_AS_X.search(joined)
    if m:
        fn.y_as_x = _bracket_list(m.group(1))
    m = RE_RETURN.search(joined)
    if m:
        fn.return_desc = m.group(1)
    for pm in RE_PARAM.findall(joined):
        pname, pdesc = pm
        for i, (n, _) in enumerate(fn.params):
            if n == pname:
                fn.params[i] = (pname, pdesc)
                break


def _clean_list(raw: str) -> str:
    return ", ".join(_bracket_list(raw))


def _bracket_list(raw: str) -> List[str]:
    items = []
    for item in raw.split(","):
        item = item.strip().strip("'\"").strip()
        if item:
            items.append(item)
    return items


def snake_to_title(s: str) -> str:
    return " ".join(w.capitalize() for w in s.split("_"))


# ── NotebookLM query ────────────────────────────────────────────────────

_auth_failed = False
_relogin_lock = threading.Lock()


def _relogin() -> bool:
    """Attempt headless re-authentication."""
    global _auth_failed
    print("  [REAUTH] Attempting `nlm login`...", file=sys.stderr)
    try:
        r = subprocess.run([NLM_BIN, "login"], capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and "Successfully" in r.stdout:
            print("  [REAUTH] Success.", file=sys.stderr)
            _auth_failed = False
            return True
    except Exception:
        pass
    _auth_failed = True
    print("  [REAUTH] Failed. Continuing with remaining queries empty.", file=sys.stderr)
    return False


def nlm_query(
    notebook_id: str,
    question: str,
    _retried: bool = False,
    *,
    timeout_s: int = 120,
) -> str:
    """Call `nlm notebook query` and return the answer text. Auto-reauths on expiry."""
    global _auth_failed
    if _auth_failed:
        return ""

    def _auth_recovery() -> str:
        global _auth_failed
        with _relogin_lock:
            if _auth_failed:
                return ""
            if _retried:
                return ""
            if not _relogin():
                return ""
        return nlm_query(notebook_id, question, _retried=True, timeout_s=timeout_s)

    cmd = [NLM_BIN, "notebook", "query", notebook_id, question, "--json"]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout_s
        )
    except subprocess.TimeoutExpired:
        print(f"  [TIMEOUT] {question[:60]}...", file=sys.stderr)
        return ""

    combined = (result.stderr or "") + (result.stdout or "")

    if result.returncode != 0:
        if "Authentication" in combined or "expired" in combined or "RPC Error 16" in combined:
            return _auth_recovery()
        print(f"  [ERROR] {combined.strip()[:120]}", file=sys.stderr)
        return ""

    try:
        data = json.loads(result.stdout)
        if data.get("status") == "error":
            err_msg = data.get("error", "")
            if "Authentication" in err_msg or "expired" in err_msg:
                return _auth_recovery()
            print(f"  [NLM_ERROR] {err_msg[:120]}", file=sys.stderr)
            return ""
        answer = data.get("value", {}).get("answer", "")
        if not answer:
            answer = data.get("answer", "")
        return answer
    except json.JSONDecodeError:
        return result.stdout.strip()


# ── Enrichment pipeline ─────────────────────────────────────────────────

@dataclass
class EnrichedEquation:
    id: str
    func_name: str
    human_name: str
    formula: str
    domain: str
    sub_domain: str
    params: List[Tuple[str, str]]
    y_as_x: List[str]
    # enriched fields
    formal_definition: str = ""
    use_case: str = ""
    common_errors: str = ""
    exception_cases: str = ""
    review_status: str = "DRAFT"
    provenance: Dict[str, Any] = field(default_factory=dict)


def _json_candidate_chunks(text: str) -> List[str]:
    """Extract JSON-shaped substrings from a model reply (fenced or raw)."""
    text = text.strip()
    chunks: List[str] = []
    if text:
        chunks.append(text)
    for m in re.finditer(r"```(?:json)?\s*([\s\S]*?)```", text, re.IGNORECASE):
        inner = m.group(1).strip()
        if inner:
            chunks.append(inner)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        chunks.append(text[start : end + 1])
    return chunks


def parse_combined_nlm_answer(raw: str) -> Dict[str, str]:
    """Parse the four enrichment fields from a single NotebookLM response."""
    keys = ("formal_definition", "use_case", "common_errors", "exception_cases")
    empty: Dict[str, str] = {k: "" for k in keys}
    if not raw.strip():
        return empty
    for chunk in _json_candidate_chunks(raw):
        try:
            obj: Any = json.loads(chunk)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        out = {k: str(obj.get(k, "") or "").strip() for k in keys}
        if any(out.values()):
            return out
    return empty


def enrich_one_combined(fn: PyFunc, notebook_id: str, idx: int, total: int) -> EnrichedEquation:
    """One NotebookLM call per equation (JSON with four fields). ~4× fewer round-trips."""
    human = snake_to_title(fn.name)
    formula = fn.return_desc or fn.description
    eq = EnrichedEquation(
        id=str(uuid.uuid4()),
        func_name=fn.name,
        human_name=human,
        formula=formula,
        domain=fn.domain,
        sub_domain=fn.sub_domain,
        params=fn.params,
        y_as_x=fn.y_as_x,
    )
    row_ctx = (
        f"Equation: {human}\n"
        f"Formula: {formula}\n"
        f"Domain: {fn.domain} — {fn.sub_domain}\n"
        f"Description: {fn.description}\n"
    )
    prompt = (
        f"Context: {row_ctx}\n\n"
        "Respond with ONLY a single JSON object (no markdown fences, no text before or after) "
        "with exactly these string keys:\n"
        '  "formal_definition" — precise formal definition: mathematical formula, each variable, notation.\n'
        '  "use_case" — primary financial scenarios (corporate finance, portfolio, risk); concrete examples.\n'
        '  "common_errors" — frequent mistakes, wrong variables, domain pitfalls.\n'
        '  "exception_cases" — invalid regimes, boundary conditions, misleading results.\n'
        "Each value is one JSON string. Escape embedded double quotes. Be thorough but avoid repetition."
    )
    print(f"  [{idx}/{total}] {human} — combined (1× NLM)", flush=True)
    raw = nlm_query(notebook_id, prompt, timeout_s=180)
    fields = parse_combined_nlm_answer(raw)
    eq.formal_definition = fields["formal_definition"]
    eq.use_case = fields["use_case"]
    eq.common_errors = fields["common_errors"]
    eq.exception_cases = fields["exception_cases"]
    if eq.formal_definition or eq.use_case:
        eq.review_status = "ENRICHED"
    else:
        eq.review_status = "NEEDS_GROUNDING"
    return eq


def enrich_one_sequential(fn: PyFunc, notebook_id: str, idx: int, total: int) -> EnrichedEquation:
    human = snake_to_title(fn.name)
    formula = fn.return_desc or fn.description
    eq = EnrichedEquation(
        id=str(uuid.uuid4()),
        func_name=fn.name,
        human_name=human,
        formula=formula,
        domain=fn.domain,
        sub_domain=fn.sub_domain,
        params=fn.params,
        y_as_x=fn.y_as_x,
    )

    row_ctx = (
        f"Equation: {human}\n"
        f"Formula: {formula}\n"
        f"Domain: {fn.domain} — {fn.sub_domain}\n"
        f"Description: {fn.description}\n"
    )

    # Query 1: formal definition
    print(f"  [{idx}/{total}] {human} — formal_definition", flush=True)
    q1 = (
        f"Context: {row_ctx}\n\n"
        f"Give a precise formal definition of {human} ({formula}) as used in {fn.domain}. "
        f"Include the mathematical formula, what each variable represents, and any standard notation."
    )
    eq.formal_definition = nlm_query(notebook_id, q1)

    # Query 2: use case
    print(f"  [{idx}/{total}] {human} — use_case", flush=True)
    q2 = (
        f"Context: {row_ctx}\n\n"
        f"What are the primary financial scenarios and applications where {human} is used? "
        f"Include specific examples from corporate finance, portfolio management, or risk analysis."
    )
    eq.use_case = nlm_query(notebook_id, q2)

    # Query 3: common errors
    print(f"  [{idx}/{total}] {human} — common_errors", flush=True)
    q3 = (
        f"Context: {row_ctx}\n\n"
        f"What are the most common mistakes or misapplications when using {human}? "
        f"Include conceptual errors, wrong variable usage, and domain pitfalls."
    )
    eq.common_errors = nlm_query(notebook_id, q3)

    # Query 4: exception cases
    print(f"  [{idx}/{total}] {human} — exception_cases", flush=True)
    q4 = (
        f"Context: {row_ctx}\n\n"
        f"Under what conditions does {human} break down, become invalid, or give misleading results? "
        f"Include boundary conditions, regime changes, and known limitations."
    )
    eq.exception_cases = nlm_query(notebook_id, q4)

    if eq.formal_definition or eq.use_case:
        eq.review_status = "ENRICHED"
    else:
        eq.review_status = "NEEDS_GROUNDING"

    return eq


def enrich_one(
    fn: PyFunc,
    notebook_id: str,
    idx: int,
    total: int,
    *,
    four_queries: bool,
) -> EnrichedEquation:
    if four_queries:
        return enrich_one_sequential(fn, notebook_id, idx, total)
    return enrich_one_combined(fn, notebook_id, idx, total)


# ── Graph builder ────────────────────────────────────────────────────────

DOMAIN_COLORS = {
    "Equity valuation & asset pricing": "#e63946",
    "Structured finance & securitization": "#457b9d",
    "Accounting & financial statement analysis": "#2a9d8f",
    "Fixed income & bond math": "#e9c46a",
    "Technical analysis & chart-based indicators": "#f4a261",
    "Technical analysis": "#f4a261",
    "Asset management & portfolio optimization": "#264653",
    "Performance measurement & attribution": "#6a4c93",
    "Econometrics & time-series finance": "#1982c4",
    "Corporate finance & capital budgeting": "#8ac926",
    "Corporate finance, valuation & capital budgeting": "#8ac926",
    "Banking, consumer lending & project finance": "#ff595e",
    "Liquidity risk, market liquidity & execution cost": "#ff924c",
    "Interest-rate modeling & term structures": "#ffca3a",
    "Actuarial science & insurance": "#6a994e",
    "Market risk & volatility modeling": "#c77dff",
    "Derivatives, options & volatility": "#9d4edd",
    "Trading, execution & market microstructure": "#ff924c",
    "Macroeconomics, inflation & price indices": "#06d6a0",
    "Commodities, futures & hedging": "#118ab2",
}


def build_graph(equations: List[EnrichedEquation]) -> dict:
    func_map = {e.func_name: e for e in equations}
    all_vars: Dict[str, dict] = {}
    edges = []

    for eq in equations:
        for pname, pdesc in eq.params:
            if pname not in all_vars:
                all_vars[pname] = {
                    "id": f"var:{pname}", "label": "VariableNode",
                    "name": pname, "definition": pdesc, "domain": eq.domain,
                }
            edges.append({
                "from_id": eq.id, "to_id": f"var:{pname}",
                "type": "USES_VARIABLE", "provenance": "parser",
            })

    # FEEDS_INTO from y_as_x
    for eq in equations:
        for target in eq.y_as_x:
            if target in func_map:
                edges.append({
                    "from_id": eq.id, "to_id": func_map[target].id,
                    "type": "FEEDS_INTO",
                    "properties": {"via": "y_as_x"},
                    "provenance": "cross_reference",
                })

    # SHARED_VARIABLE
    var_usage: Dict[str, List[str]] = {}
    for eq in equations:
        for pname, _ in eq.params:
            var_usage.setdefault(pname, []).append(eq.id)
    for vname, eq_ids in var_usage.items():
        if len(eq_ids) > 1:
            for i in range(len(eq_ids)):
                for j in range(i + 1, len(eq_ids)):
                    edges.append({
                        "from_id": eq_ids[i], "to_id": eq_ids[j],
                        "type": "SHARED_VARIABLE",
                        "properties": {"shared_var": vname},
                        "provenance": "shared_var",
                    })

    eq_nodes = []
    for eq in equations:
        color = DOMAIN_COLORS.get(eq.domain.lower(), "#888888")
        if color == "#888888":
            for k, v in DOMAIN_COLORS.items():
                if k in eq.domain.lower() or eq.domain.lower() in k:
                    color = v
                    break
        node: Dict[str, Any] = {
            "id": eq.id, "label": "EquationNode",
            "func_name": eq.func_name, "human_name": eq.human_name,
            "formula": eq.formula,
            "formal_definition": eq.formal_definition,
            "use_case": eq.use_case,
            "common_errors": eq.common_errors,
            "exception_cases": eq.exception_cases,
            "domain": eq.domain, "sub_domain": eq.sub_domain,
            "y_as_x": eq.y_as_x,
            "review_status": eq.review_status,
            "color": color,
        }
        if eq.provenance:
            node["provenance"] = eq.provenance
        eq_nodes.append(node)

    return {
        "equations": eq_nodes,
        "variables": list(all_vars.values()),
        "edges": edges,
    }


# ── HTML visualization ──────────────────────────────────────────────────

def generate_html(graph: dict, out_path: Path):
    d3_nodes = []
    node_ids = set()
    for eq in graph["equations"]:
        d3_nodes.append({
            "id": eq["id"], "label": eq["human_name"], "type": "equation",
            "domain": eq["domain"], "sub_domain": eq["sub_domain"],
            "formula": eq["formula"],
            "formal_definition": eq["formal_definition"][:500] if eq["formal_definition"] else "",
            "use_case": eq["use_case"][:500] if eq["use_case"] else "",
            "func_name": eq["func_name"],
            "review_status": eq["review_status"],
            "color": eq.get("color", "#888"),
            "radius": 20,
        })
        node_ids.add(eq["id"])
    for v in graph["variables"]:
        d3_nodes.append({
            "id": v["id"], "label": v["name"], "type": "variable",
            "domain": v["domain"], "definition": v["definition"],
            "color": "#bbbbbb", "radius": 7,
        })
        node_ids.add(v["id"])

    edge_colors = {
        "USES_VARIABLE": "#555555", "FEEDS_INTO": "#e63946",
        "SHARED_VARIABLE": "#457b9d", "DEPENDENCY": "#d62828",
    }
    d3_links = []
    for e in graph["edges"]:
        if e["from_id"] in node_ids and e["to_id"] in node_ids:
            d3_links.append({
                "source": e["from_id"], "target": e["to_id"],
                "type": e["type"],
                "color": edge_colors.get(e["type"], "#999"),
            })

    d3_data = json.dumps({"nodes": d3_nodes, "links": d3_links})

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>Tracer KB — NotebookLM Enriched Graph</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#0a0a0f;color:#e0e0e0;font-family:-apple-system,system-ui,sans-serif;overflow:hidden}}
#graph{{width:100vw;height:100vh}}
svg{{width:100%;height:100%}}
#info{{position:fixed;top:16px;right:16px;width:380px;background:rgba(15,15,25,.95);border:1px solid #333;border-radius:12px;padding:20px;display:none;backdrop-filter:blur(12px);box-shadow:0 8px 32px rgba(0,0,0,.4);max-height:90vh;overflow-y:auto}}
#info h2{{font-size:16px;margin-bottom:8px;color:#fff}}
#info .formula{{font-family:monospace;font-size:13px;color:#e9c46a;margin:8px 0;padding:8px;background:rgba(255,255,255,.05);border-radius:6px}}
#info .field{{font-size:12px;margin:6px 0;line-height:1.5}}
#info .lbl{{color:#888;font-size:11px;text-transform:uppercase;letter-spacing:.5px}}
#info .close{{position:absolute;top:12px;right:16px;cursor:pointer;color:#666;font-size:18px}}
#info .close:hover{{color:#fff}}
#info .badge{{display:inline-block;padding:2px 8px;border-radius:4px;font-size:10px;font-weight:700;margin-left:8px}}
.badge-enriched{{background:#2a9d8f33;color:#2a9d8f;border:1px solid #2a9d8f}}
.badge-draft{{background:#e9c46a33;color:#e9c46a;border:1px solid #e9c46a}}
.badge-needs{{background:#e6394633;color:#e63946;border:1px solid #e63946}}
#title{{position:fixed;top:16px;left:16px;font-size:20px;font-weight:700;color:#fff}}
#sub{{font-size:12px;color:#888;margin-top:4px;font-weight:400}}
#ctrls{{position:fixed;top:70px;left:16px;display:flex;gap:8px}}
#ctrls button{{background:rgba(255,255,255,.08);border:1px solid #444;color:#ccc;padding:6px 14px;border-radius:8px;cursor:pointer;font-size:12px}}
#ctrls button:hover{{background:rgba(255,255,255,.15);color:#fff}}
#ctrls button.on{{background:rgba(230,57,70,.3);border-color:#e63946;color:#e63946}}
</style></head><body>
<div id="title">Tracer KB <span id="sub">NotebookLM-Enriched · {len(graph['equations'])} Equations · {len(graph['variables'])} Variables · {len(graph['edges'])} Edges</span></div>
<div id="ctrls">
<button class="on" onclick="filt('all',this)">All</button>
<button onclick="filt('deps',this)">Dependencies</button>
<button onclick="filt('vars',this)">Variables</button>
<button onclick="togVar(this)">Hide Vars</button>
</div>
<div id="graph"></div>
<div id="info"><span class="close" onclick="document.getElementById('info').style.display='none'">&times;</span><div id="ic"></div></div>
<script src="https://d3js.org/d3.v7.min.js"></script>
<script>
const D={d3_data};
const W=innerWidth,H=innerHeight;
const svg=d3.select("#graph").append("svg").attr("viewBox",[0,0,W,H]);
const g=svg.append("g");
svg.call(d3.zoom().scaleExtent([.1,8]).on("zoom",e=>g.attr("transform",e.transform)));
const sim=d3.forceSimulation(D.nodes)
 .force("link",d3.forceLink(D.links).id(d=>d.id).distance(d=>d.type==="USES_VARIABLE"?50:130))
 .force("charge",d3.forceManyBody().strength(d=>d.type==="variable"?-20:-280))
 .force("center",d3.forceCenter(W/2,H/2))
 .force("collide",d3.forceCollide().radius(d=>d.radius+4))
 .force("x",d3.forceX(W/2).strength(.03)).force("y",d3.forceY(H/2).strength(.03));
const lnk=g.append("g").selectAll("line").data(D.links).join("line")
 .attr("stroke",d=>d.color).attr("stroke-width",d=>d.type==="USES_VARIABLE"?.5:2)
 .attr("stroke-opacity",d=>d.type==="USES_VARIABLE"?.12:.6);
const nd=g.append("g").selectAll("circle").data(D.nodes).join("circle")
 .attr("r",d=>d.radius).attr("fill",d=>d.color)
 .attr("stroke",d=>d.type==="equation"?"#fff":"none").attr("stroke-width",1.5)
 .attr("cursor","pointer")
 .call(d3.drag().on("start",(e,d)=>{{if(!e.active)sim.alphaTarget(.3).restart();d.fx=d.x;d.fy=d.y}})
  .on("drag",(e,d)=>{{d.fx=e.x;d.fy=e.y}}).on("end",(e,d)=>{{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null}}))
 .on("click",(e,d)=>show(d)).on("mouseover",(e,d)=>hi(d)).on("mouseout",unhi);
const lb=g.append("g").selectAll("text").data(D.nodes.filter(d=>d.type==="equation")).join("text")
 .text(d=>d.label).attr("font-size",10).attr("fill","#ccc").attr("text-anchor","middle").attr("dy",d=>d.radius+14).attr("pointer-events","none");
sim.on("tick",()=>{{lnk.attr("x1",d=>d.source.x).attr("y1",d=>d.source.y).attr("x2",d=>d.target.x).attr("y2",d=>d.target.y);nd.attr("cx",d=>d.x).attr("cy",d=>d.y);lb.attr("x",d=>d.x).attr("y",d=>d.y)}});
function show(d){{const p=document.getElementById("info"),c=document.getElementById("ic");
if(d.type==="equation"){{let bc="badge-draft";if(d.review_status==="ENRICHED")bc="badge-enriched";else if(d.review_status==="NEEDS_GROUNDING")bc="badge-needs";
c.innerHTML=`<h2>${{d.label}}<span class="badge ${{bc}}">${{d.review_status}}</span></h2><div class="formula">${{d.formula}}</div><div class="field"><span class="lbl">Domain</span><br>${{d.domain}} — ${{d.sub_domain}}</div><div class="field"><span class="lbl">Formal Definition (NotebookLM)</span><br>${{(d.formal_definition||"—").replace(/\\n/g,"<br>")}}</div><div class="field"><span class="lbl">Use Case (NotebookLM)</span><br>${{(d.use_case||"—").replace(/\\n/g,"<br>")}}</div><div class="field"><span class="lbl">Function</span><br><code>${{d.func_name}}</code></div>`;
}}else c.innerHTML=`<h2>${{d.label}}</h2><div class="field"><span class="lbl">Variable</span><br>${{d.definition||""}}</div><div class="field"><span class="lbl">Domain</span><br>${{d.domain}}</div>`;
p.style.display="block"}}
function hi(d){{const c=new Set();D.links.forEach(l=>{{const s=l.source.id||l.source,t=l.target.id||l.target;if(s===d.id)c.add(t);if(t===d.id)c.add(s)}});c.add(d.id);nd.attr("opacity",n=>c.has(n.id)?1:.08);lnk.attr("stroke-opacity",l=>{{const s=l.source.id||l.source,t=l.target.id||l.target;return(s===d.id||t===d.id)?.9:.02}});lb.attr("opacity",n=>c.has(n.id)?1:.08)}}
function unhi(){{nd.attr("opacity",1);lnk.attr("stroke-opacity",d=>d.type==="USES_VARIABLE"?.12:.6);lb.attr("opacity",1)}}
let cf="all",vh=false;
function filt(m,btn){{cf=m;document.querySelectorAll("#ctrls button").forEach(b=>b.classList.remove("on"));btn.classList.add("on");
lnk.attr("display",d=>{{if(m==="all")return vh&&d.type==="USES_VARIABLE"?"none":"inline";if(m==="deps")return["FEEDS_INTO","DEPENDENCY","SHARED_VARIABLE"].includes(d.type)?"inline":"none";if(m==="vars")return d.type==="USES_VARIABLE"?"inline":"none";return"inline"}})}}
function togVar(btn){{vh=!vh;btn.textContent=vh?"Show Vars":"Hide Vars";btn.classList.toggle("on",vh);nd.attr("display",d=>vh&&d.type==="variable"?"none":"inline");filt(cf,document.querySelector("#ctrls button.on"))}}
</script></body></html>"""

    with open(out_path, "w") as f:
        f.write(html)


# ── Main ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Enrich equations via NotebookLM or fast LLM APIs")
    parser.add_argument("--limit", type=int, default=20, help="Max functions to process")
    parser.add_argument(
        "--py",
        default=str(
            Path(__file__).resolve().parents[1]
            / "data"
            / "File"
            / "financial_functions_03-04-2026_1 (4).py"
        ),
    )
    parser.add_argument("--notebook-id", default=NOTEBOOK_ID)
    parser.add_argument(
        "--fast-llm",
        action="store_true",
        help="Fast path: OpenAI+Anthropic APIs only (no nlm), mini/haiku defaults, merge=longest, workers=8 unless set",
    )
    parser.add_argument("--skip-nlm", action="store_true", help="Skip NotebookLM queries (for testing graph structure)")
    parser.add_argument(
        "--four-queries",
        action="store_true",
        help="Use four separate NotebookLM calls per equation (slower; original behavior)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        metavar="N",
        help="Parallel equations. Default: 8 with --fast-llm, else 1 (NLM) or use several for --swarm.",
    )
    parser.add_argument(
        "--sleep-between",
        type=float,
        default=0.0,
        metavar="SEC",
        help="Delay after each equation when workers=1 (default 0)",
    )
    parser.add_argument(
        "--swarm",
        action="store_true",
        help="Use multi-model swarm (OpenAI + Anthropic + optional NLM); see demo/enrichment_swarm.py",
    )
    parser.add_argument(
        "--swarm-merge",
        choices=("longest", "arbiter", "massgen"),
        default="longest",
        help="Fuse mode: longest, arbiter, or massgen (peer endorse/revise round; see enrichment_swarm.py)",
    )
    parser.add_argument(
        "--swarm-nlm",
        action="store_true",
        help="With --swarm, include NotebookLM (nlm) as a third generator (slower)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        metavar="DIR",
        help="Write enriched_graph.json/html here (default: data/enriched or TRACER_ENRICHMENT_OUTPUT_DIR)",
    )
    args = parser.parse_args()
    load_repo_dotenv()

    if args.fast_llm:
        os.environ.setdefault("ENRICHMENT_OPENAI_MODEL", "gpt-4o-mini")
        # Claude 3.5 Haiku snapshots were retired; Haiku 4.5 alias is the current fast tier.
        os.environ.setdefault("ENRICHMENT_ANTHROPIC_MODEL", "claude-haiku-4-5")
        args.swarm = True
        args.swarm_nlm = False
        args.swarm_merge = "longest"
        if args.workers is None:
            args.workers = 8
    if args.workers is None:
        args.workers = 1

    if args.workers < 1:
        print("--workers must be >= 1", file=sys.stderr)
        sys.exit(2)
    if args.fast_llm and args.four_queries:
        print("--fast-llm implies API swarm JSON; omit --four-queries", file=sys.stderr)
        sys.exit(2)
    if args.swarm and args.four_queries:
        print("--swarm uses combined JSON only; omit --four-queries", file=sys.stderr)
        sys.exit(2)
    if args.fast_llm and args.skip_nlm:
        print("--fast-llm needs live APIs; omit --skip-nlm", file=sys.stderr)
        sys.exit(2)
    if args.swarm and args.skip_nlm:
        print("Note: --skip-nlm skips all LLM paths including --swarm.", file=sys.stderr)

    print(f"Parsing {args.py} (limit={args.limit})...")
    fns = parse_py_functions(args.py, args.limit)
    print(f"Parsed {len(fns)} functions.")
    if args.fast_llm:
        mode = "fast-llm (OpenAI+Anthropic, longest merge, no NLM)"
    elif args.swarm:
        mode = f"swarm merge={args.swarm_merge} nlm={'on' if args.swarm_nlm else 'off'}"
    else:
        mode = "4× NLM / equation" if args.four_queries else "1× combined JSON / equation"
    print(f"Enrichment mode: {mode}, workers={args.workers}")

    enriched: List[EnrichedEquation] = []

    def one_skip(i: int, fn: PyFunc) -> EnrichedEquation:
        return EnrichedEquation(
            id=str(uuid.uuid4()),
            func_name=fn.name,
            human_name=snake_to_title(fn.name),
            formula=fn.return_desc or fn.description,
            domain=fn.domain,
            sub_domain=fn.sub_domain,
            params=fn.params,
            y_as_x=fn.y_as_x,
            formal_definition=fn.description,
            review_status="DRAFT",
            provenance={},
        )

    swarm_mod = None
    if args.swarm:
        d = Path(__file__).resolve().parent
        if str(d) not in sys.path:
            sys.path.insert(0, str(d))
        import enrichment_swarm as swarm_mod  # type: ignore[import-untyped]

        swarm_cfg = swarm_mod.SwarmConfig(
            notebook_id=args.notebook_id,
            merge=args.swarm_merge,
            include_notebooklm=args.swarm_nlm,
        )

    if args.skip_nlm:
        enriched = [one_skip(i, fn) for i, fn in enumerate(fns, 1)]
    elif args.swarm:
        if args.workers <= 1:
            enriched = []
            for i, fn in enumerate(fns, 1):
                print(f"\n[{i}/{len(fns)}] Swarm: {snake_to_title(fn.name)}")
                enriched.append(
                    swarm_mod.enrich_one_swarm(fn, i, len(fns), cfg=swarm_cfg)
                )
                if args.sleep_between > 0 and i < len(fns):
                    time.sleep(args.sleep_between)
        else:
            total = len(fns)

            def swarm_job(t: Tuple[int, PyFunc]) -> Tuple[int, EnrichedEquation]:
                idx, fn = t
                print(f"\n[{idx}/{total}] Swarm: {snake_to_title(fn.name)}", flush=True)
                return idx, swarm_mod.enrich_one_swarm(fn, idx, total, cfg=swarm_cfg)

            pairs: List[Tuple[int, EnrichedEquation]] = []
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                futures = [pool.submit(swarm_job, (i, fn)) for i, fn in enumerate(fns, 1)]
                for fut in as_completed(futures):
                    pairs.append(fut.result())
            pairs.sort(key=lambda p: p[0])
            enriched = [p[1] for p in pairs]
    elif args.workers <= 1:
        for i, fn in enumerate(fns, 1):
            print(f"\n[{i}/{len(fns)}] Enriching: {snake_to_title(fn.name)}")
            enriched.append(
                enrich_one(fn, args.notebook_id, i, len(fns), four_queries=args.four_queries)
            )
            if args.sleep_between > 0 and i < len(fns):
                time.sleep(args.sleep_between)
    else:
        total = len(fns)

        def job(t: Tuple[int, PyFunc]) -> Tuple[int, EnrichedEquation]:
            idx, fn = t
            print(f"\n[{idx}/{total}] Enriching: {snake_to_title(fn.name)}", flush=True)
            eq = enrich_one(fn, args.notebook_id, idx, total, four_queries=args.four_queries)
            return idx, eq

        pairs: List[Tuple[int, EnrichedEquation]] = []
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(job, (i, fn)) for i, fn in enumerate(fns, 1)]
            for fut in as_completed(futures):
                pairs.append(fut.result())
        pairs.sort(key=lambda p: p[0])
        enriched = [p[1] for p in pairs]

    graph = build_graph(enriched)

    out_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else enrichment_output_dir()
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "enriched_graph.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)

    html_path = out_dir / "enriched_graph.html"
    generate_html(graph, html_path)

    # Summary
    enriched_count = sum(1 for e in enriched if e.review_status == "ENRICHED")
    needs_count = sum(1 for e in enriched if e.review_status == "NEEDS_GROUNDING")
    print(f"\n{'='*60}")
    print(f"ENRICHMENT COMPLETE")
    print(f"{'='*60}")
    print(f"Equations:  {len(graph['equations'])}")
    print(f"Variables:  {len(graph['variables'])}")
    print(f"Edges:      {len(graph['edges'])}")
    print(f"Enriched:   {enriched_count}")
    print(f"Needs grounding: {needs_count}")
    print(f"\nWritten: {json_path}")
    print(f"Written: {html_path}")


if __name__ == "__main__":
    main()
