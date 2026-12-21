"""Group the 119 audited functions into N balanced batches (by source size).
Each batch file: list of {function, lineno, src, rows:[change-rows for that fn]}.
Verifier agents read one batch file each."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "data" / "File" / "_audit_batches"
OUTDIR.mkdir(exist_ok=True)

changes = json.loads((ROOT / "data/File/_unit_changes_final.json").read_text(encoding="utf-8"))
srcs = json.loads((ROOT / "data/File/_audit_fn_sources.json").read_text(encoding="utf-8"))

rows_by_fn = {}
for c in changes:
    rows_by_fn.setdefault(c["function"], []).append(c)

fns = sorted(srcs, key=lambda f: len(srcs[f]["src"]), reverse=True)  # big first for balance

N = 12
batches = [[] for _ in range(N)]
load = [0] * N
for f in fns:
    i = load.index(min(load))                  # greedy least-loaded
    batches[i].append(f)
    load[i] += len(srcs[f]["src"])

manifest = []
for bi, fn_list in enumerate(batches):
    payload = []
    nrows = 0
    for f in sorted(fn_list):
        payload.append({
            "function": f,
            "lineno": srcs[f]["lineno"],
            "current_decl": srcs[f]["decl"],
            "rows": rows_by_fn[f],
            "src": srcs[f]["src"],
        })
        nrows += len(rows_by_fn[f])
    p = OUTDIR / f"batch_{bi:02d}.json"
    p.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    manifest.append({"batch": bi, "path": str(p), "n_fns": len(fn_list),
                     "n_rows": nrows, "src_chars": load[bi]})

(OUTDIR / "_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
for m in manifest:
    print(f'batch_{m["batch"]:02d}: {m["n_fns"]:2d} fns  {m["n_rows"]:2d} rows  {m["src_chars"]//1000}k chars')
print("total rows:", sum(m["n_rows"] for m in manifest))
