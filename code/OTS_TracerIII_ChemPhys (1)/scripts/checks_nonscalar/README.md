# Non-scalar inclusion — verification suite

Re-runnable checks for the multi-output / fact-anchor / component-chain lanes. Each script is
standalone (`python scripts/checks_nonscalar/<name>.py`) and prints an `*_OK` line on success.

| script | what it proves |
| ------ | -------------- |
| `regress_gt_value.py` | `build_gt_value` diffed against **git HEAD** over 16 result shapes: every scalar-shaped result is byte-identical; multi-output results differ ONLY by stamped per-leaf units and the appended `\|.\|` / `arg` reductions. This is the scalar-lane regression guarantee. |
| `integration_marked_case.py` | The whole marked-case path with no LLM: real GT → `asked_component` marker → both `_question_count` twins → `split_case` survival → one `SubQuestion` graded on the terminal → declared ask == graded number → C30 demands worked steps. |
| `verify_lookup_refusal.py` | All 13 lookup tables are refused at GT build (never a recall case); a genuine multi-output equation still passes; a structurally-zero terminal (`rolling_with_slipping` no-slip) is redrawn. |
| `verify_anchors.py` | Fact anchors: flag-gated, the value IS the tabulated one, non-anchored inputs still vary, `describe()` withholds anchored keys, `repair()` keeps units+provenance, angstrom→m conversion. |
| `verify_component_chain.py` | Component-edge routing: pair unambiguity (refuses ambiguous / unit-less / kind-mismatch / unit-mismatch), 4-element edge survives the marker, and the deterministic gate catches a wrong leaf, a nonexistent leaf, and a unit pun on the routed leaf. |
| `census_component_edges.py` | Honest coverage report: how many real component edges the corpus admits and why the rest are refused. |

Also: `scripts/check_asked_component_physics.py` (rule equivalence between the engine-side and
grading-side terminal pickers; `--exec` adds a real-GT sweep that is long-running).
