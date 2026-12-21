"""Remove a set of corpus functions from every artefact that references them.

Removes, for each target func_name:
  1. corpus .py    -- the decorator + def + body, plus its name from every ``y_as_x`` and
                      ``dynamical_problem_other_group_members`` list, plus PROSE citations in
                      other functions' docstrings (rewritten to the human-readable name, so no
                      dangling identifier is left for a section 1b author to chase).
  2. DKG           -- the equation node, its name from every feeds_in_from / feeds_out_to /
                      y_as_x / group list, orphaned variables, appears_in entries, and stats.
  3. multistep     -- edges and seeds naming it.
  4. ghost nodes   -- nodes whose source_equation / func_name is it.

EVERY match is WORD-BOUNDARY anchored. ``stokes_drag`` is a proper substring of
``stokes_drag_force`` and ``stokes_drag_correction_wall``; a plain substring replace would
silently corrupt two unrelated functions.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

CORPUS = Path("data/File/physics_functions_01-06-2026.py")
DKG = Path("data/graph/dkg_enriched_physics.json")
MULTI = Path("tracer_process/processes/physics/general_case/multistep_verified_edges.json")
GHOST = Path("data/ghost_enrichment_physics/ghost_nodes.json")


def node_id_for(func: str) -> str:
    return "eq:" + func.replace("_", "-")


def strip_from_list_line(line: str, targets: set[str]) -> str:
    """Drop target names from a ``y_as_x:``/``dynamical_problem_other_group_members:`` line."""
    out = line
    for t in targets:
        out = re.sub(rf"'{re.escape(t)}',\s*", "", out)
        out = re.sub(rf",\s*'{re.escape(t)}'", "", out)
        out = re.sub(rf"'{re.escape(t)}'", "", out)
    return out


def main(targets: list[str]) -> int:
    T = set(targets)
    human = {}
    dkg = json.loads(DKG.read_text(encoding="utf-8"))
    for e in dkg["equations"]:
        if e["func_name"] in T:
            human[e["func_name"]] = (e.get("human_name") or e["func_name"].replace("_", " ")).lower()
    for t in T:
        human.setdefault(t, t.replace("_", " "))
    rep: list[str] = []

    # ---------------- 1. corpus ----------------
    lines = CORPUS.read_text(encoding="utf-8").split("\n")
    for t in sorted(T):
        idx = [i for i, l in enumerate(lines) if l.startswith(f"def {t}(")]
        if not idx:
            rep.append(f"corpus: {t} ABSENT (skipped)")
            continue
        i = idx[0]
        start = i - 1 if lines[i - 1].lstrip().startswith("@enforce_units") else i
        j = i + 1
        while j < len(lines) and not (lines[j].startswith("def ") or lines[j].startswith("@")):
            j += 1
        end = j - 1
        while end > i and lines[end] == "":
            end -= 1
        del lines[start:end + 3]
        assert lines[start].startswith(("def ", "@")) and lines[start - 1] == "" \
            and lines[start - 2] == "" and lines[start - 3] != "", t
        rep.append(f"corpus: removed {t} ({end - start + 1} lines)")
    n_list = n_prose = 0
    for k, l in enumerate(lines):
        if "y_as_x:" in l or "dynamical_problem_other_group_members:" in l:
            nl = strip_from_list_line(l, T)
            if nl != l:
                lines[k] = nl
                n_list += 1
                continue
        nl = l
        for t in T:
            nl = re.sub(rf"\b{re.escape(t)}\b", human[t], nl)
        if nl != l:
            lines[k] = nl
            n_prose += 1
    rep.append(f"corpus: cleaned {n_list} list lines, rewrote {n_prose} prose lines")
    out = "\n".join(lines)
    for t in T:
        assert not re.search(rf"\b{re.escape(t)}\b", out), f"residual {t} in corpus"
    CORPUS.write_text(out, encoding="utf-8", newline="")

    # ---------------- 2. DKG ----------------
    raw = DKG.read_text(encoding="utf-8")
    for t in sorted(T, key=len, reverse=True):
        raw = re.sub(rf"(?<![\w-]){re.escape(node_id_for(t))}(?![\w-])",
                     "REMOVED_NODE", raw)
    dkg = json.loads(raw)
    nids = {node_id_for(t) for t in T}
    b = (len(dkg["variables"]), len(dkg["equations"]))
    dkg["equations"] = [e for e in dkg["equations"]
                        if e.get("node_id") not in nids and e.get("func_name") not in T]
    for e in dkg["equations"]:
        for key in ("feeds_in_from", "feeds_out_to", "y_as_x"):
            if isinstance(e.get(key), list):
                e[key] = [x for x in e[key] if x not in T]
        g = e.get("dynamical_problem_other_group_members")
        if isinstance(g, dict):
            for gk, gv in list(g.items()):
                if isinstance(gv, list) and any(x in T for x in gv):
                    g[gk] = [x for x in gv if x not in T]
                    if len(g[gk]) < 2:
                        del g[gk]
    whole = json.dumps({"e": dkg["equations"]}, ensure_ascii=False)
    drop = [v["node_id"] for v in dkg["variables"]
            if (ids := [a.get("equation_id") for a in (v.get("appears_in") or [])])
            and set(ids) <= nids and v["node_id"] not in whole]
    dkg["variables"] = [v for v in dkg["variables"] if v["node_id"] not in drop]
    for v in dkg["variables"]:
        ai = v.get("appears_in")
        if isinstance(ai, list):
            v["appears_in"] = [a for a in ai if a.get("equation_id") not in nids]
        for key in ("produced_by", "consumed_by", "aliases"):
            if isinstance(v.get(key), list):
                v[key] = [x for x in v[key] if x not in T]
    dkg["stats"]["variable_count"] = len(dkg["variables"])
    dkg["stats"]["equation_count"] = len(dkg["equations"])
    rep.append(f"dkg: eqs {b[1]}->{len(dkg['equations'])}, vars {b[0]}->{len(dkg['variables'])}, "
               f"orphan vars dropped {len(drop)}")
    s = json.dumps(dkg, ensure_ascii=False, indent=2)
    # Prose inside DKG description fields cites function names too; rewrite the same way.
    for t in sorted(T, key=len, reverse=True):
        s = re.sub(rf"\b{re.escape(t)}\b", human[t], s)
    for t in T:
        assert not re.search(rf"\b{re.escape(t)}\b", s), f"residual {t} in dkg"
    DKG.write_text(s, encoding="utf-8", newline="")

    # ---------------- 3. multistep ----------------
    m = json.loads(MULTI.read_text(encoding="utf-8"))
    ne, ns = len(m["edges"]), len(m["seeds"])
    m["edges"] = [e for e in m["edges"] if e["up"] not in T and e["down"] not in T]
    m["seeds"] = [x for x in m["seeds"] if x not in T]
    m["seeds_reaching_3_members"] = [x for x in m["seeds_reaching_3_members"] if x not in T]
    m["n_edges"], m["n_seeds"] = len(m["edges"]), len(m["seeds"])
    MULTI.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8", newline="")
    rep.append(f"multistep: edges {ne}->{len(m['edges'])}, seeds {ns}->{len(m['seeds'])}")

    # ---------------- 4. ghosts ----------------
    g = json.loads(GHOST.read_text(encoding="utf-8"))
    n0 = len(g["nodes"])
    dropped = [x for x in g["nodes"]
               if x.get("func_name") in T or x.get("source_equation") in nids]
    g["nodes"] = [x for x in g["nodes"] if x not in dropped]
    g["n_nodes"] = len(g["nodes"])
    for x in dropped:
        k = x.get("node_type")
        if k in g["node_type_counts"]:
            g["node_type_counts"][k] -= 1
    GHOST.write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding="utf-8", newline="")
    rep.append(f"ghosts: {n0}->{len(g['nodes'])}")

    print("\n".join(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
