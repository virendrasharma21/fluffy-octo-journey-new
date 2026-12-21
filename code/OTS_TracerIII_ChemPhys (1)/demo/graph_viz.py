"""
Generates demo/graph.html — a self-contained D3.js force-directed graph visualization
of the Tracer KB demo graph (20 equations, 50 variables, 80 edges).

Usage:
    python3 demo/graph_viz.py && open demo/graph.html
"""
from __future__ import annotations

import json
from pathlib import Path

SRC = Path(__file__).parent / "graph.json"
OUT = Path(__file__).parent / "graph.html"

DOMAIN_COLORS = {
    "Equity Valuation & Asset Pricing": "#e63946",
    "Structured Finance & Securitization": "#457b9d",
    "Accounting & Financial Statement Analysis": "#2a9d8f",
    "Fixed Income & Bond Math": "#e9c46a",
    "Technical Analysis": "#f4a261",
    "Asset Management & Portfolio Optimization": "#264653",
    "Performance Measurement & Attribution": "#6a4c93",
    "Econometrics & Time-Series Finance": "#1982c4",
    "Corporate Finance & Capital Budgeting": "#8ac926",
    "Banking & Consumer Lending": "#ff595e",
    "Liquidity Risk & Execution Cost": "#ff924c",
    "Interest-Rate Modeling & Term Structures": "#ffca3a",
    "Actuarial Science & Insurance": "#6a994e",
}

EDGE_COLORS = {
    "USES_VARIABLE": "#555555",
    "FEEDS_INTO": "#e63946",
    "DEPENDENCY": "#d62828",
    "SHARED_VARIABLE": "#457b9d",
    "CONSISTENCY": "#2a9d8f",
    "ENABLES": "#8ac926",
    "CONFLICTS": "#ff595e",
    "DOMAIN_EXCEPTION": "#999999",
    "OVERRIDES": "#6a4c93",
}


def main() -> None:
    with open(SRC) as f:
        graph = json.load(f)

    # Build D3 nodes
    d3_nodes = []
    node_ids = set()

    for eq in graph["equations"]:
        d3_nodes.append({
            "id": eq["id"],
            "label": eq["human_name"],
            "type": "equation",
            "domain": eq["domain"],
            "sub_domain": eq["sub_domain"],
            "formula": eq["formula"],
            "formal_definition": eq["formal_definition"],
            "func_name": eq["func_name"],
            "color": DOMAIN_COLORS.get(eq["domain"], "#888888"),
            "radius": 18,
        })
        node_ids.add(eq["id"])

    for v in graph["variables"]:
        d3_nodes.append({
            "id": v["id"],
            "label": v["name"],
            "type": "variable",
            "domain": v["domain"],
            "definition": v["definition"],
            "color": "#bbbbbb",
            "radius": 7,
        })
        node_ids.add(v["id"])

    # Build D3 links — skip edges whose endpoints aren't in our node set
    d3_links = []
    for e in graph["edges"]:
        if e["from_id"] in node_ids and e["to_id"] in node_ids:
            d3_links.append({
                "source": e["from_id"],
                "target": e["to_id"],
                "type": e["type"],
                "color": EDGE_COLORS.get(e["type"], "#999999"),
                "properties": e.get("properties", {}),
            })

    d3_data = json.dumps({"nodes": d3_nodes, "links": d3_links})

    legend_items = []
    for domain, color in DOMAIN_COLORS.items():
        legend_items.append(f'<div class="legend-item"><span class="dot" style="background:{color}"></span>{domain}</div>')
    legend_html = "\n".join(legend_items)

    edge_legend = []
    for etype, color in EDGE_COLORS.items():
        edge_legend.append(f'<div class="legend-item"><span class="line" style="background:{color}"></span>{etype}</div>')
    edge_legend_html = "\n".join(edge_legend)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Tracer KB — Demo Graph (20 Equations)</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ background: #0a0a0f; color: #e0e0e0; font-family: 'SF Pro Display', -apple-system, system-ui, sans-serif; overflow: hidden; }}
#graph {{ width: 100vw; height: 100vh; }}
svg {{ width: 100%; height: 100%; }}

#info-panel {{
    position: fixed; top: 16px; right: 16px; width: 340px;
    background: rgba(15,15,25,0.95); border: 1px solid #333; border-radius: 12px;
    padding: 20px; display: none; backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}}
#info-panel h2 {{ font-size: 16px; margin-bottom: 8px; color: #fff; }}
#info-panel .formula {{ font-family: 'SF Mono', monospace; font-size: 13px; color: #e9c46a; margin: 8px 0; padding: 8px; background: rgba(255,255,255,0.05); border-radius: 6px; }}
#info-panel .field {{ font-size: 12px; margin: 4px 0; }}
#info-panel .field-label {{ color: #888; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }}
#info-panel .close {{ position: absolute; top: 12px; right: 16px; cursor: pointer; color: #666; font-size: 18px; }}
#info-panel .close:hover {{ color: #fff; }}

#legend {{
    position: fixed; bottom: 16px; left: 16px;
    background: rgba(15,15,25,0.92); border: 1px solid #333; border-radius: 12px;
    padding: 14px 18px; font-size: 11px; backdrop-filter: blur(12px);
    max-height: 50vh; overflow-y: auto;
}}
#legend h3 {{ font-size: 12px; margin-bottom: 8px; color: #fff; text-transform: uppercase; letter-spacing: 1px; }}
.legend-item {{ display: flex; align-items: center; margin: 3px 0; }}
.dot {{ width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; flex-shrink: 0; }}
.line {{ width: 18px; height: 3px; border-radius: 2px; margin-right: 8px; flex-shrink: 0; }}
.legend-divider {{ height: 1px; background: #333; margin: 10px 0; }}

#title {{
    position: fixed; top: 16px; left: 16px;
    font-size: 20px; font-weight: 700; color: #fff;
    text-shadow: 0 2px 8px rgba(0,0,0,0.5);
}}
#subtitle {{ font-size: 12px; color: #888; margin-top: 4px; font-weight: 400; }}
#controls {{
    position: fixed; top: 70px; left: 16px;
    display: flex; gap: 8px;
}}
#controls button {{
    background: rgba(255,255,255,0.08); border: 1px solid #444; color: #ccc;
    padding: 6px 14px; border-radius: 8px; cursor: pointer; font-size: 12px;
}}
#controls button:hover {{ background: rgba(255,255,255,0.15); color: #fff; }}
#controls button.active {{ background: rgba(230,57,70,0.3); border-color: #e63946; color: #e63946; }}
</style>
</head>
<body>

<div id="title">Tracer KB <span id="subtitle">20 Equations &middot; 50 Variables &middot; 80 Edges</span></div>

<div id="controls">
    <button id="btn-all" class="active" onclick="filterEdges('all')">All Edges</button>
    <button id="btn-deps" onclick="filterEdges('deps')">Dependencies</button>
    <button id="btn-vars" onclick="filterEdges('vars')">Variables</button>
    <button id="btn-semantic" onclick="filterEdges('semantic')">Semantic</button>
    <button id="btn-hide-vars" onclick="toggleVarNodes()">Hide Variables</button>
</div>

<div id="graph"></div>

<div id="info-panel">
    <span class="close" onclick="document.getElementById('info-panel').style.display='none'">&times;</span>
    <div id="info-content"></div>
</div>

<div id="legend">
    <h3>Domains</h3>
    {legend_html}
    <div class="legend-divider"></div>
    <h3>Edge Types</h3>
    {edge_legend_html}
</div>

<script src="https://d3js.org/d3.v7.min.js"></script>
<script>
const data = {d3_data};

const width = window.innerWidth;
const height = window.innerHeight;

const svg = d3.select("#graph").append("svg")
    .attr("viewBox", [0, 0, width, height]);

const defs = svg.append("defs");
defs.append("marker")
    .attr("id", "arrowhead")
    .attr("viewBox", "0 -5 10 10")
    .attr("refX", 28).attr("refY", 0)
    .attr("markerWidth", 6).attr("markerHeight", 6)
    .attr("orient", "auto")
    .append("path").attr("d", "M0,-4L10,0L0,4").attr("fill", "#666");

const g = svg.append("g");

svg.call(d3.zoom()
    .scaleExtent([0.1, 8])
    .on("zoom", (event) => g.attr("transform", event.transform)));

const simulation = d3.forceSimulation(data.nodes)
    .force("link", d3.forceLink(data.links).id(d => d.id).distance(d =>
        d.type === "USES_VARIABLE" ? 60 : 120))
    .force("charge", d3.forceManyBody().strength(d => d.type === "variable" ? -30 : -250))
    .force("center", d3.forceCenter(width / 2, height / 2))
    .force("collision", d3.forceCollide().radius(d => d.radius + 4))
    .force("x", d3.forceX(width / 2).strength(0.03))
    .force("y", d3.forceY(height / 2).strength(0.03));

const linkG = g.append("g").attr("class", "links");
const nodeG = g.append("g").attr("class", "nodes");
const labelG = g.append("g").attr("class", "labels");

let link = linkG.selectAll("line").data(data.links).join("line")
    .attr("stroke", d => d.color)
    .attr("stroke-width", d => d.type === "USES_VARIABLE" ? 0.5 : 2)
    .attr("stroke-opacity", d => d.type === "USES_VARIABLE" ? 0.15 : 0.6)
    .attr("marker-end", d => d.type !== "USES_VARIABLE" ? "url(#arrowhead)" : null);

let node = nodeG.selectAll("circle").data(data.nodes).join("circle")
    .attr("r", d => d.radius)
    .attr("fill", d => d.color)
    .attr("stroke", d => d.type === "equation" ? "#fff" : "none")
    .attr("stroke-width", d => d.type === "equation" ? 1.5 : 0)
    .attr("cursor", "pointer")
    .call(d3.drag()
        .on("start", dragStart)
        .on("drag", dragging)
        .on("end", dragEnd))
    .on("click", (event, d) => showInfo(d))
    .on("mouseover", (event, d) => highlight(d))
    .on("mouseout", unhighlight);

let label = labelG.selectAll("text").data(data.nodes.filter(d => d.type === "equation")).join("text")
    .text(d => d.label)
    .attr("font-size", 10)
    .attr("fill", "#ccc")
    .attr("text-anchor", "middle")
    .attr("dy", d => d.radius + 14)
    .attr("pointer-events", "none");

simulation.on("tick", () => {{
    link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
    node.attr("cx", d => d.x).attr("cy", d => d.y);
    label.attr("x", d => d.x).attr("y", d => d.y);
}});

function dragStart(event, d) {{
    if (!event.active) simulation.alphaTarget(0.3).restart();
    d.fx = d.x; d.fy = d.y;
}}
function dragging(event, d) {{ d.fx = event.x; d.fy = event.y; }}
function dragEnd(event, d) {{
    if (!event.active) simulation.alphaTarget(0);
    d.fx = null; d.fy = null;
}}

function showInfo(d) {{
    const panel = document.getElementById("info-panel");
    const content = document.getElementById("info-content");
    if (d.type === "equation") {{
        content.innerHTML = `
            <h2>${{d.label}}</h2>
            <div class="field"><span class="field-label">Domain</span><br>${{d.domain}} &mdash; ${{d.sub_domain}}</div>
            <div class="formula">${{d.formula}}</div>
            <div class="field"><span class="field-label">Definition</span><br>${{d.formal_definition}}</div>
            <div class="field"><span class="field-label">Function</span><br><code>${{d.func_name}}</code></div>
        `;
    }} else {{
        content.innerHTML = `
            <h2>${{d.label}}</h2>
            <div class="field"><span class="field-label">Type</span><br>Variable</div>
            <div class="field"><span class="field-label">Definition</span><br>${{d.definition || ""}}</div>
            <div class="field"><span class="field-label">Domain</span><br>${{d.domain}}</div>
        `;
    }}
    panel.style.display = "block";
}}

function highlight(d) {{
    const connected = new Set();
    data.links.forEach(l => {{
        const sid = typeof l.source === "object" ? l.source.id : l.source;
        const tid = typeof l.target === "object" ? l.target.id : l.target;
        if (sid === d.id) connected.add(tid);
        if (tid === d.id) connected.add(sid);
    }});
    connected.add(d.id);
    node.attr("opacity", n => connected.has(n.id) ? 1 : 0.1);
    link.attr("stroke-opacity", l => {{
        const sid = typeof l.source === "object" ? l.source.id : l.source;
        const tid = typeof l.target === "object" ? l.target.id : l.target;
        return (sid === d.id || tid === d.id) ? 0.9 : 0.02;
    }});
    label.attr("opacity", n => connected.has(n.id) ? 1 : 0.1);
}}

function unhighlight() {{
    node.attr("opacity", 1);
    link.attr("stroke-opacity", d => d.type === "USES_VARIABLE" ? 0.15 : 0.6);
    label.attr("opacity", 1);
}}

let currentFilter = "all";
function filterEdges(mode) {{
    currentFilter = mode;
    document.querySelectorAll("#controls button").forEach(b => b.classList.remove("active"));
    document.getElementById("btn-" + mode).classList.add("active");
    link.attr("display", d => {{
        if (mode === "all") return "inline";
        if (mode === "deps") return ["DEPENDENCY","FEEDS_INTO","ENABLES"].includes(d.type) ? "inline" : "none";
        if (mode === "vars") return d.type === "USES_VARIABLE" ? "inline" : "none";
        if (mode === "semantic") return ["CONSISTENCY","CONFLICTS","OVERRIDES","DOMAIN_EXCEPTION"].includes(d.type) ? "inline" : "none";
        return "inline";
    }});
}}

let varsHidden = false;
function toggleVarNodes() {{
    varsHidden = !varsHidden;
    const btn = document.getElementById("btn-hide-vars");
    btn.textContent = varsHidden ? "Show Variables" : "Hide Variables";
    btn.classList.toggle("active", varsHidden);
    node.attr("display", d => (varsHidden && d.type === "variable") ? "none" : "inline");
    link.attr("display", d => {{
        if (varsHidden && d.type === "USES_VARIABLE") return "none";
        if (currentFilter !== "all") return filterEdges(currentFilter) || "inline";
        return "inline";
    }});
}}
</script>
</body>
</html>"""

    with open(OUT, "w") as f:
        f.write(html)
    print(f"Written: {OUT}")
    print(f"Opening in browser...")


if __name__ == "__main__":
    main()
