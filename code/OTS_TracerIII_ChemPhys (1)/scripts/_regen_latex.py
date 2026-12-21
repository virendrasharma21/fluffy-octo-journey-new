# -*- coding: utf-8 -*-
"""Regenerate the alibaba_physics_examples artifacts with the LaTeX format pass +
case_id key, from each case folder's existing results.json (no re-examination; the
model responses / GT are reused verbatim). Then rebuild the unified stumped_v1.json.

No secrets: reads the API key from the environment. Run:
  ALIBABA_LATEXIFY=1 ANTHROPIC_API_KEY=... python scripts/_regen_latex.py
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("ALIBABA_LATEXIFY", "1")

from pathlib import Path
from alibaba_physics.report import write_outputs
from alibaba_physics.schema import QuestionExam
from alibaba_physics.template_export import append_case_from_folder, _natural_key
from alibaba_physics.latexify import latexify_enabled

ROOT = Path("alibaba_physics_examples")
UNIFIED = ROOT / "stumped_v1.json"

print("latexify_enabled:", latexify_enabled())
folders = sorted([d for d in ROOT.iterdir() if d.is_dir() and d.name.startswith("case_")],
                 key=lambda d: _natural_key(d.name))
print(f"{len(folders)} case folders")

ok = 0
for d in folders:
    rj = d / "results.json"
    if not rj.exists():
        continue
    try:
        data = json.loads(rj.read_text(encoding="utf-8"))
        exams = [QuestionExam.model_validate(q) for q in data.get("questions", [])]
        if not exams:
            continue
        write_outputs(
            exams, d,
            case_id=d.name,  # folder name is the identity
            examined=bool(data.get("examined", True)),
            ideal_response_md=data.get("ideal_response_md", ""),
        )
        ok += 1
        print(f"  rendered {d.name}")
    except Exception as e:  # noqa: BLE001
        print(f"  FAIL {d.name}: {type(e).__name__}: {e}")

# Rebuild the unified stumped_v1.json from the refreshed per-case <case_id>.json files.
UNIFIED.write_text("[]", encoding="utf-8")
kept = 0
for d in folders:
    cj = d / f"{d.name}.json"
    if cj.exists():
        res = append_case_from_folder(cj, UNIFIED, min_stumped=3)
        if res is not None:
            kept += 1
print(f"DONE: rendered {ok} folders; stumped_v1.json now has {kept} stumped case(s)")
