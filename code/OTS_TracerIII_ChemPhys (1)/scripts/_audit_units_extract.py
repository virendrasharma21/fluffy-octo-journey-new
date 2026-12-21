"""Extract per-function unit-audit records from the physics functions file.

For every @enforce_units-decorated top-level function we capture, VERBATIM where
possible, the minimum a physicist needs to verify the forced units:
  - the decorator's input_units dict and return_unit (str | tuple | dict | None)
  - the signature (params + defaults)
  - which signature params have NO declared unit (intentional ~400-500), and which
    declared units have NO matching param (a real bug)
  - the raw decorator source (for precise later edits)
  - every top-level return statement, classified (scalar / tuple-of-N / dict-with-keys
    / array) so return ARITY can be checked against return_unit
  - the computation body (docstring stripped) -- the CODE-TRUE unit evidence
  - the docstring 'function:' text (capped), each ':param X:' text, the ':return:' text,
    and any explicit 'Units:' sentence

Writes:
  data/File/_unit_audit_records.json         (all records + summary)
  data/File/_unit_audit_batches/batch_NNN.json
"""
import ast
import json
import os
import re

SRC = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
OUT_JSON = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_records.json"
OUT_BATCH_DIR = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\_unit_audit_batches"
BATCH_SIZE = 14

DOC_FUNC_CAP = 1800
DOC_PARAM_CAP = 1100
DOC_RET_CAP = 1100


def cap(s, n):
    s = (str(s) if s is not None else "").strip()
    return s if len(s) <= n else s[:n] + " ...[truncated]"


def seg(src_lines, node):
    """Fast source slice for a node using its position, O(span) not O(file)."""
    try:
        ls, le = node.lineno, node.end_lineno
        cs, ce = node.col_offset, node.end_col_offset
    except AttributeError:
        return None
    if ls == le:
        return src_lines[ls - 1][cs:ce]
    parts = [src_lines[ls - 1][cs:]]
    parts.extend(src_lines[ls:le - 1])
    parts.append(src_lines[le - 1][:ce])
    return "\n".join(parts)


def is_enforce_units(dec):
    return (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name)
            and dec.func.id == "enforce_units")


def lit(node):
    """ast.literal_eval a node, else None."""
    try:
        return ast.literal_eval(node)
    except Exception:
        return "<non-literal>"


def parse_decorator(dec):
    """Return (input_units dict, return_unit value, return_unit_kind str)."""
    input_units = {}
    return_unit = "<absent>"
    for kw in dec.keywords:
        if kw.arg is None:
            continue
        val = lit(kw.value)
        if kw.arg == "_return":
            return_unit = val
        else:
            input_units[kw.arg] = val
    if return_unit == "<absent>":
        kind = "absent"
    elif return_unit is None:
        kind = "none"
    elif isinstance(return_unit, dict):
        kind = "dict"
    elif isinstance(return_unit, (tuple, list)):
        kind = "tuple"
    else:
        kind = "str"
    return input_units, return_unit, kind


class ReturnCollector(ast.NodeVisitor):
    """Collect top-level return statements, NOT descending into nested defs/lambdas."""
    def __init__(self, source, src_lines):
        self.source = source
        self.src_lines = src_lines
        self.returns = []

    def visit_FunctionDef(self, node):
        pass  # do not descend into nested functions

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        pass

    def visit_Return(self, node):
        self.returns.append(self._classify(node))
        # no children of interest

    def _classify(self, node):
        v = node.value
        kind, n_elements, dict_keys = "scalar_or_other", None, None
        if v is None:
            kind = "bare_return_none"
        elif isinstance(v, ast.Tuple):
            kind = "tuple"
            n_elements = len(v.elts)
        elif isinstance(v, ast.Dict):
            kind = "dict"
            dict_keys = []
            for k in v.keys:
                if isinstance(k, ast.Constant):
                    dict_keys.append(k.value)
                else:
                    dict_keys.append("<non-literal-key>")
        elif isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "dict":
            kind = "dict"
            dict_keys = [kw.arg for kw in v.keywords if kw.arg is not None]
            if any(kw.arg is None for kw in v.keywords):
                dict_keys.append("<**spread>")
        elif isinstance(v, ast.Call):
            fn = v.func
            nm = getattr(fn, "attr", None) or getattr(fn, "id", None)
            kind = "call:" + str(nm)
        try:
            src = seg(self.src_lines, node)
        except Exception:
            src = None
        if not src:
            src = self.src_lines[node.lineno - 1].strip() if node.lineno - 1 < len(self.src_lines) else ""
        return {"lineno": node.lineno, "kind": kind, "n_elements": n_elements,
                "dict_keys": dict_keys, "src": cap(src, 400)}


def split_docstring(doc):
    """Extract function:, each :param X:, :return:, and any 'Units:' sentence."""
    out = {"function": "", "params": {}, "return": "", "units_hint": ""}
    if not doc:
        return out
    # function: ... up to dynamical_uses: or first :param / :return
    m = re.search(r"function:\s*(.*?)(?:\n\s*dynamical_uses:|\n\s*:param|\n\s*:return:|\Z)", doc, re.S)
    if m:
        out["function"] = m.group(1).strip().strip('"').strip()
    for pm in re.finditer(r":param\s+(\w+)\s*:\s*(.*?)(?=\n\s*:param|\n\s*:return:|\Z)", doc, re.S):
        out["params"][pm.group(1)] = pm.group(2).strip().strip('"').strip()
    rm = re.search(r":return:\s*(.*?)(?=\n\s*:rtype:|\Z)", doc, re.S)
    if rm:
        out["return"] = rm.group(1).strip().strip('"').strip()
    um = re.search(r"(Units?:\s*[^\n]*?\.(?:\s|$))", out["function"] + " " + doc)
    if um:
        out["units_hint"] = um.group(1).strip()
    return out


def main():
    with open(SRC, "r", encoding="utf-8") as f:
        source = f.read()
    src_lines = source.splitlines()
    tree = ast.parse(source)

    records = []
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        decs = [d for d in node.decorator_list if is_enforce_units(d)]
        if not decs:
            continue
        dec = decs[0]
        input_units, return_unit, ret_kind = parse_decorator(dec)

        # signature
        a = node.args
        pos = [p.arg for p in a.posonlyargs] + [p.arg for p in a.args]
        kwonly = [p.arg for p in a.kwonlyargs]
        all_params = pos + kwonly
        defaults = {}
        # positional defaults align to the tail of pos
        if a.defaults:
            for p, d in zip(pos[len(pos) - len(a.defaults):], a.defaults):
                defaults[p] = cap(seg(src_lines, d) or lit(d), 60)
        for p, d in zip(kwonly, a.kw_defaults):
            if d is not None:
                defaults[p] = cap(seg(src_lines, d) or lit(d), 60)
        vararg = a.vararg.arg if a.vararg else None
        kwarg = a.kwarg.arg if a.kwarg else None

        declared = set(input_units.keys())
        sig_set = set(all_params)
        undeclared_params = [p for p in all_params if p not in declared]
        declared_but_missing = sorted(declared - sig_set)

        # decorator raw source
        dec_src = seg(src_lines, dec) or ""

        # docstring + body
        doc = ast.get_docstring(node, clean=False)
        body_stmts = node.body
        body_start_idx = 0
        if (body_stmts and isinstance(body_stmts[0], ast.Expr)
                and isinstance(getattr(body_stmts[0], "value", None), ast.Constant)
                and isinstance(body_stmts[0].value.value, str)):
            body_start_idx = 1
        if len(body_stmts) > body_start_idx:
            code_start = body_stmts[body_start_idx].lineno
            code_end = node.end_lineno
            code_body = "\n".join(src_lines[code_start - 1:code_end])
        else:
            code_body = ""

        rc = ReturnCollector(source, src_lines)
        for st in body_stmts:
            rc.visit(st)

        docparts = split_docstring(doc)
        # only keep param docs for declared params (+ undeclared to help judge), capped
        param_docs = {p: cap(docparts["params"].get(p, ""), DOC_PARAM_CAP) for p in all_params}

        records.append({
            "name": node.name,
            "lineno": node.lineno,
            "end_lineno": node.end_lineno,
            "signature": node.name + "(" + ", ".join(
                all_params + ([("*" + vararg)] if vararg else []) + (["**" + kwarg] if kwarg else [])) + ")",
            "params": all_params,
            "defaults": defaults,
            "vararg": vararg,
            "kwarg": kwarg,
            "input_units": input_units,
            "return_unit": return_unit,
            "return_unit_kind": ret_kind,
            "undeclared_params": undeclared_params,
            "declared_but_missing_param": declared_but_missing,
            "decorator_src": cap(dec_src, 1500),
            "returns": rc.returns,
            "code_body": cap(code_body, 2600),
            "doc_function": cap(docparts["function"], DOC_FUNC_CAP),
            "doc_params": param_docs,
            "doc_return": cap(docparts["return"], DOC_RET_CAP),
            "doc_units_hint": cap(docparts["units_hint"], 300),
        })

    # summary
    summary = {
        "n_functions": len(records),
        "n_tuple_return": sum(1 for r in records if r["return_unit_kind"] == "tuple"),
        "n_dict_return": sum(1 for r in records if r["return_unit_kind"] == "dict"),
        "n_none_return": sum(1 for r in records if r["return_unit_kind"] == "none"),
        "n_absent_return": sum(1 for r in records if r["return_unit_kind"] == "absent"),
        "n_str_return": sum(1 for r in records if r["return_unit_kind"] == "str"),
        "total_undeclared_params": sum(len(r["undeclared_params"]) for r in records),
        "functions_with_declared_but_missing": [r["name"] for r in records if r["declared_but_missing_param"]],
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "records": records}, f, ensure_ascii=False, indent=1)

    os.makedirs(OUT_BATCH_DIR, exist_ok=True)
    # clean old batches
    for fn in os.listdir(OUT_BATCH_DIR):
        if fn.startswith("batch_") and fn.endswith(".json"):
            os.remove(os.path.join(OUT_BATCH_DIR, fn))
    n_batches = 0
    for i in range(0, len(records), BATCH_SIZE):
        batch = records[i:i + BATCH_SIZE]
        bn = i // BATCH_SIZE
        with open(os.path.join(OUT_BATCH_DIR, f"batch_{bn:03d}.json"), "w", encoding="utf-8") as f:
            json.dump({"batch_index": bn, "records": batch}, f, ensure_ascii=False, indent=1)
        n_batches += 1

    summary["n_batches"] = n_batches
    summary["batch_size"] = BATCH_SIZE
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()