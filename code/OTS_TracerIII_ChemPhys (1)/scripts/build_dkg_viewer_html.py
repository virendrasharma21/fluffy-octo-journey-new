#!/usr/bin/env python3
"""Generate a SELF-CONTAINED HTML viewer for the physics DKG (no server, no build).

Reads physics_graph_ir.json (graph structure + formula/units/dynamical_uses) and,
when present, dkg_enriched_physics.json (is_not / implicit_constraints for the
details panel), and emits one HTML file with an embedded canvas d3-force graph:
nodes = equations colored by domain; edges = FEEDS_INTO / PROBLEM_GROUP /
SHARED_INPUT. Open it directly in a browser.

Usage:
    python scripts/build_dkg_viewer_html.py
    python scripts/build_dkg_viewer_html.py --ir ... --dkg ... --output ...
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def func_of(node_id: str) -> str:
    return node_id.split("#", 1)[-1]


def build_data(ir: dict, dkg: dict | None) -> dict:
    eqs = ir.get("equations", [])
    enrich = {}
    if dkg:
        for e in dkg.get("equations", []):
            enrich[e["func_name"]] = {
                "n_implicit": len(e.get("implicit_constraints") or []),
                "requires_data_file": e.get("requires_data_file") or [],
                "symmetry": e.get("symmetry_class"),
            }
    nodes = []
    idx = {}
    for e in eqs:
        fn = e["func_name"]
        idx[fn] = len(nodes)
        ex = enrich.get(fn, {})
        nodes.append({
            "id": fn,
            "dom": (e.get("domain") or "").split(",")[0].strip() or "Other",
            "sd": e.get("sub_domain") or "",
            "qk": e.get("return_quantity_kind") or "",
            "unit": e.get("return_unit") or "",
            "f": (e.get("formula") or "")[:200],
            "du": (e.get("dynamical_uses") or "")[:280],
            "ic": ex.get("n_implicit", 0),
            "rdf": 1 if ex.get("requires_data_file") else 0,
        })
    # edges by type, mapping py://#func -> node index
    links = []
    caps = {"FEEDS_INTO": 100000, "PROBLEM_GROUP": 100000, "SHARED_INPUT": 6000}
    seen_by_type = {"FEEDS_INTO": 0, "PROBLEM_GROUP": 0, "SHARED_INPUT": 0}
    for ed in ir.get("edges", []):
        ty = ed.get("edge_type")
        if ty not in caps:
            continue
        if seen_by_type[ty] >= caps[ty]:
            continue
        s, t = func_of(ed["from"]), func_of(ed["to"])
        if s in idx and t in idx and s != t:
            links.append({"s": idx[s], "t": idx[t], "ty": ty})
            seen_by_type[ty] += 1
    domains = sorted({n["dom"] for n in nodes})
    return {"nodes": nodes, "links": links, "domains": domains,
            "edge_counts": seen_by_type, "source": ir.get("source_py", "")}


HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Physics DKG Viewer</title>
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<style>
:root{--bg:#0e1117;--panel:#161b22;--fg:#c9d1d9;--mut:#8b949e;--acc:#58a6ff;--bd:#30363d}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:13px/1.4 -apple-system,Segoe UI,Roboto,sans-serif}
#app{display:flex;height:100vh}#canvas-wrap{flex:1;position:relative}canvas{display:block}
#side{width:330px;background:var(--panel);border-left:1px solid var(--bd);padding:12px;overflow-y:auto}
h1{font-size:15px;margin:0 0 2px}.mut{color:var(--mut)}.sec{margin:14px 0 6px;font-weight:600;border-top:1px solid var(--bd);padding-top:10px}
input[type=text]{width:100%;padding:6px 8px;background:#0d1117;border:1px solid var(--bd);color:var(--fg);border-radius:6px}
.leg{display:flex;align-items:center;gap:6px;cursor:pointer;padding:2px 0;font-size:12px}
.sw{width:11px;height:11px;border-radius:2px;flex:none}.leg.off{opacity:.32}
label.tog{display:block;cursor:pointer;padding:2px 0}#det{font-size:12px}
#det .fn{color:var(--acc);font-weight:600;font-size:14px;word-break:break-all}
#det code{display:block;background:#0d1117;border:1px solid var(--bd);border-radius:5px;padding:6px;margin:5px 0;white-space:pre-wrap;word-break:break-word;color:#7ee787}
.kv{margin:3px 0}.kv b{color:var(--mut);font-weight:600}
#hint{position:absolute;left:10px;bottom:10px;color:var(--mut);font-size:11px;background:rgba(13,17,23,.7);padding:4px 8px;border-radius:6px}
</style></head><body><div id="app">
<div id="canvas-wrap"><canvas id="c"></canvas><div id="hint">scroll = zoom · drag bg = pan · drag node = move · click node = details</div></div>
<div id="side">
<h1>Physics DKG</h1><div class="mut" id="stats"></div>
<input type="text" id="search" placeholder="search function…" autocomplete="off">
<div class="sec">Edges</div><div id="etoggles"></div>
<div class="sec">Domains <span class="mut" id="domcount"></span></div><div id="legend"></div>
<div class="sec">Details</div><div id="det" class="mut">Click a node.</div>
</div></div>
<script>
const DATA = __DATA__;
const EDGE_COLORS = {FEEDS_INTO:"#58a6ff", PROBLEM_GROUP:"#d2a8ff", SHARED_INPUT:"#3fb950"};
const edgeOn = {FEEDS_INTO:true, PROBLEM_GROUP:false, SHARED_INPUT:false};
const nodes = DATA.nodes.map(d=>Object.assign({},d));
const color = d3.scaleOrdinal(DATA.domains, d3.quantize(t=>d3.interpolateTurbo(t*0.85+0.05), Math.max(2,DATA.domains.length)));
const domOn = new Map(DATA.domains.map(d=>[d,true]));
let links = DATA.links.map(l=>({source:nodes[l.s], target:nodes[l.t], ty:l.ty}));
const canvas=document.getElementById("c"), ctx=canvas.getContext("2d");
const wrap=document.getElementById("canvas-wrap"); let W,H,DPR=window.devicePixelRatio||1;
function resize(){W=wrap.clientWidth;H=wrap.clientHeight;canvas.width=W*DPR;canvas.height=H*DPR;canvas.style.width=W+"px";canvas.style.height=H+"px";ctx.setTransform(DPR,0,0,DPR,0,0);draw();}
window.addEventListener("resize",resize);
let transform=d3.zoomIdentity, selected=null, query="";
const sim=d3.forceSimulation(nodes)
  .force("link",d3.forceLink(links).distance(28).strength(0.12))
  .force("charge",d3.forceManyBody().strength(-26).distanceMax(320))
  .force("x",d3.forceX(0).strength(0.04)).force("y",d3.forceY(0).strength(0.04))
  .force("collide",d3.forceCollide(5)).alphaDecay(0.018).on("tick",draw);
function visible(n){return domOn.get(n.dom);}
function activeLinks(){return links.filter(l=>edgeOn[l.ty]&&visible(l.source)&&visible(l.target));}
function draw(){
  ctx.save();ctx.clearRect(0,0,W,H);ctx.translate(W/2,H/2);ctx.translate(transform.x,transform.y);ctx.scale(transform.k,transform.k);
  ctx.lineWidth=0.4/transform.k;
  for(const l of activeLinks()){ctx.strokeStyle=EDGE_COLORS[l.ty];ctx.globalAlpha=l.ty==="FEEDS_INTO"?0.5:0.22;ctx.beginPath();ctx.moveTo(l.source.x,l.source.y);ctx.lineTo(l.target.x,l.target.y);ctx.stroke();}
  ctx.globalAlpha=1;
  for(const n of nodes){if(!visible(n))continue;const hit=query&&n.id.includes(query);
    ctx.beginPath();ctx.arc(n.x,n.y,(n===selected?5.5:hit?4.5:3)/1,0,6.283);
    ctx.fillStyle=color(n.dom);ctx.globalAlpha=(query&&!hit)?0.2:1;ctx.fill();
    if(n===selected||hit){ctx.lineWidth=1.4/transform.k;ctx.strokeStyle=n===selected?"#fff":"#f0c674";ctx.stroke();}}
  ctx.globalAlpha=1;ctx.restore();
}
d3.select(canvas).call(d3.zoom().scaleExtent([0.05,8]).on("zoom",e=>{transform=e.transform;draw();}));
function toGraph(mx,my){return [(mx-W/2-transform.x)/transform.k,(my-H/2-transform.y)/transform.k];}
function nearest(mx,my){const [x,y]=toGraph(mx,my);let best=null,bd=14/transform.k;for(const n of nodes){if(!visible(n))continue;const dx=n.x-x,dy=n.y-y,d=Math.hypot(dx,dy);if(d<bd){bd=d;best=n;}}return best;}
d3.select(canvas).call(d3.drag()
  .subject(e=>nearest(e.x,e.y))
  .on("start",e=>{if(!e.subject)return;if(!e.active)sim.alphaTarget(0.2).restart();e.subject.fx=e.subject.x;e.subject.fy=e.subject.y;})
  .on("drag",e=>{if(!e.subject)return;const [x,y]=toGraph(e.x,e.y);e.subject.fx=x;e.subject.fy=y;})
  .on("end",e=>{if(!e.subject)return;if(!e.active)sim.alphaTarget(0);e.subject.fx=null;e.subject.fy=null;}));
canvas.addEventListener("click",e=>{const r=canvas.getBoundingClientRect();const n=nearest(e.clientX-r.left,e.clientY-r.top);if(n){selected=n;showDetails(n);draw();}});
function showDetails(n){document.getElementById("det").innerHTML=
  `<div class="fn">${n.id}</div>`+
  `<div class="kv"><b>domain</b> ${n.dom}${n.sd?" / "+n.sd:""}</div>`+
  `<div class="kv"><b>returns</b> ${n.qk||"?"} ${n.unit?"["+n.unit+"]":""}</div>`+
  (n.ic?`<div class="kv"><b>implicit constraints</b> ${n.ic}</div>`:"")+
  (n.rdf?`<div class="kv" style="color:#f0883e"><b>requires data file</b> (cooling table)</div>`:"")+
  `<code>${(n.f||"(non-closed-form)").replace(/</g,"&lt;")}</code>`+
  (n.du?`<div class="kv mut">${n.du.replace(/</g,"&lt;")}…</div>`:"");
}
// sidebar
document.getElementById("stats").textContent=`${nodes.length} equations · ${links.length} edges · ${DATA.domains.length} domains`;
const et=document.getElementById("etoggles");
for(const ty of Object.keys(EDGE_COLORS)){const id="e_"+ty;et.insertAdjacentHTML("beforeend",
  `<label class="tog"><input type="checkbox" id="${id}" ${edgeOn[ty]?"checked":""}> <span style="color:${EDGE_COLORS[ty]}">${ty}</span> <span class="mut">(${DATA.edge_counts[ty]||0})</span></label>`);
  document.getElementById(id).onchange=ev=>{edgeOn[ty]=ev.target.checked;draw();};}
const leg=document.getElementById("legend");
DATA.domains.forEach(d=>{const el=document.createElement("div");el.className="leg";el.innerHTML=`<span class="sw" style="background:${color(d)}"></span><span>${d}</span>`;
  el.onclick=()=>{domOn.set(d,!domOn.get(d));el.classList.toggle("off",!domOn.get(d));sim.alpha(0.05).restart();draw();};leg.appendChild(el);});
document.getElementById("domcount").textContent=`(click to filter)`;
document.getElementById("search").addEventListener("input",e=>{query=e.target.value.trim().toLowerCase();draw();});
resize();
</script></body></html>"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a self-contained physics DKG viewer HTML")
    ap.add_argument("--ir", default="data/graph/physics_graph_ir.json")
    ap.add_argument("--dkg", default="data/graph/dkg_enriched_physics.json")
    ap.add_argument("--output", default="knowledge_graph_process/output_physics/dkg_viewer.html")
    args = ap.parse_args()

    ir = json.loads(Path(args.ir).read_text(encoding="utf-8"))
    dkg = None
    if Path(args.dkg).exists():
        dkg = json.loads(Path(args.dkg).read_text(encoding="utf-8"))
    data = build_data(ir, dkg)
    html = HTML.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    mb = out.stat().st_size / 1_048_576
    print(f"wrote {out}  ({mb:.1f} MB)")
    print(f"  {len(data['nodes'])} equation nodes, {len(data['links'])} edges, {len(data['domains'])} domains")
    print(f"  open in a browser: file:///{out.resolve().as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
