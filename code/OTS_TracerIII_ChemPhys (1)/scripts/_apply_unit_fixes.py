"""Apply CONFIRMED unit-audit fixes to the physics functions file, surgically.

Reads data/File/_unit_audit_confirmed.json  (list of confirmed findings from the
audit workflow: each {function, target, issue_type, declared, final_proposed, severity, ...}).
For simple unit-string swaps (param_unit / return_unit where _return is a plain string)
it edits ONLY inside that function's @enforce_units decorator span (located by AST), and
asserts exactly one textual replacement. Anything structural (tuple/dict arity, dict keys,
ambiguous) is written to the SKIPPED list for manual handling.

Run with --dry-run first to review; then without it to write the file.
Emits data/File/_unit_audit_change_report.json (old -> new per function).
"""
import argparse
import ast
import json
import re

SRC = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
CONFIRMED = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_apply_simple.json"
RECORDS = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_records.json"
REPORT = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_change_report.json"


def unit_of(s):
    """Extract a bare unit string from a finding field like \"omega='rad/s'\" or 'rad/s'."""
    s = (s or "").strip()
    if "=" in s:
        s = s.split("=", 1)[1].strip()
    if len(s) >= 2 and s[0] in "'\"" and s[-1] == s[0]:
        s = s[1:-1]
    return s.strip()


def line_col_to_off(text, line, col):
    # line is 1-based; compute char offset of (line,col) in text
    idx = 0
    cur = 1
    while cur < line:
        idx = text.index("\n", idx) + 1
        cur += 1
    return idx + col


def decorator_spans(text):
    """name -> (start_off, end_off) of its enforce_units decorator call."""
    tree = ast.parse(text)
    spans = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for dec in node.decorator_list:
            if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name)
                    and dec.func.id == "enforce_units"):
                s = line_col_to_off(text, dec.lineno, dec.col_offset)
                e = line_col_to_off(text, dec.end_lineno, dec.end_col_offset)
                spans[node.name] = (s, e)
    return spans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    with open(SRC, "r", encoding="utf-8") as f:
        text = f.read()
    confirmed = json.load(open(CONFIRMED, encoding="utf-8"))
    if isinstance(confirmed, dict):
        confirmed = confirmed.get("confirmed", confirmed.get("findings", []))
    records = {r["name"]: r for r in json.load(open(RECORDS, encoding="utf-8"))["records"]}
    spans = decorator_spans(text)

    edits = []     # (start, end, new_substr, info)
    applied = []
    skipped = []

    # group by function so multiple param edits on one decorator compose
    by_fn = {}
    for fnd in confirmed:
        if fnd.get("verdict") not in (None, "confirmed"):
            continue
        by_fn.setdefault(fnd["function"], []).append(fnd)

    for fn, fnds in by_fn.items():
        if fn not in spans:
            for fnd in fnds:
                skipped.append({**fnd, "skip_reason": "function/decorator span not found"})
            continue
        s, e = spans[fn]
        dec_text = text[s:e]
        new_dec = dec_text
        local_changes = []
        ok = True
        for fnd in fnds:
            it = fnd.get("issue_type")
            target = (fnd.get("target") or "").strip()
            new_unit = unit_of(fnd.get("final_proposed") or fnd.get("proposed"))
            if it == "param_unit":
                param = target
                rec = records.get(fn, {})
                old_unit = rec.get("input_units", {}).get(param)
                if old_unit is None:
                    old_unit = unit_of(fnd.get("declared"))
                pat = re.compile(r"(\b" + re.escape(param) + r"\s*=\s*)(['\"])" + re.escape(old_unit) + r"\2")
                new_dec2, n = pat.subn(lambda m: m.group(1) + m.group(2) + new_unit + m.group(2), new_dec)
                if n != 1:
                    skipped.append({**fnd, "skip_reason": f"param replace matched {n} times (old={old_unit})"})
                    ok = False
                    continue
                new_dec = new_dec2
                local_changes.append({"target": param, "old": old_unit, "new": new_unit, "issue": it, "severity": fnd.get("severity")})
            elif it == "return_unit":
                rec = records.get(fn, {})
                ru = rec.get("return_unit")
                if not isinstance(ru, str):
                    skipped.append({**fnd, "skip_reason": "return_unit is tuple/dict (structural) — manual"})
                    ok = False
                    continue
                old_unit = ru
                pat = re.compile(r"(_return\s*=\s*)(['\"])" + re.escape(old_unit) + r"\2")
                new_dec2, n = pat.subn(lambda m: m.group(1) + m.group(2) + new_unit + m.group(2), new_dec)
                if n != 1:
                    skipped.append({**fnd, "skip_reason": f"_return replace matched {n} times (old={old_unit})"})
                    ok = False
                    continue
                new_dec = new_dec2
                local_changes.append({"target": "_return", "old": old_unit, "new": new_unit, "issue": it, "severity": fnd.get("severity")})
            else:
                skipped.append({**fnd, "skip_reason": f"structural issue_type '{it}' — manual"})
        if new_dec != dec_text and local_changes:
            edits.append((s, e, new_dec))
            applied.append({"function": fn, "line": records.get(fn, {}).get("lineno"),
                            "changes": local_changes,
                            "old_decorator": dec_text, "new_decorator": new_dec})

    # apply edits high-offset first
    edits.sort(key=lambda x: x[0], reverse=True)
    new_text = text
    for s, e, sub in edits:
        new_text = new_text[:s] + sub + new_text[e:]

    # safety: result must still parse
    try:
        ast.parse(new_text)
        parses = True
    except SyntaxError as ex:
        parses = False
        print("ERROR: edited file does not parse:", ex)

    report = {"n_confirmed": len(confirmed), "n_functions_changed": len(applied),
              "n_skipped": len(skipped), "parses_ok": parses,
              "applied": applied, "skipped": skipped}
    with open(REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    print(f"functions changed: {len(applied)} | skipped(manual): {len(skipped)} | parses_ok={parses}")
    for a in applied:
        for c in a["changes"]:
            print(f"  {a['function']}: {c['target']} {c['old']!r} -> {c['new']!r} [{c['severity']}]")
    if skipped:
        print("--- SKIPPED (manual) ---")
        for sk in skipped:
            print(f"  {sk.get('function')}: {sk.get('target')} [{sk.get('issue_type')}] {sk.get('skip_reason')}")

    if not args.dry_run and parses and edits:
        with open(SRC, "w", encoding="utf-8") as f:
            f.write(new_text)
        print("WROTE", SRC)
    elif args.dry_run:
        print("(dry-run: file not modified)")


if __name__ == "__main__":
    main()
