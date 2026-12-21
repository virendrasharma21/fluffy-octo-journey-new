# Papers with git links that share OSWorld task data in the repo

Source: [OSU-NLP-Group/GUI-Agents-Paper-List](https://github.com/OSU-NLP-Group/GUI-Agents-Paper-List),
`papers.yaml` snapshot pulled 2026-08-11. Of 560 papers, **40 mention OSWorld**; 16 of those have a
code or dataset link and were probed.

## Method — why these counts are trustworthy

For each of the 16 repos the **full recursive file tree** was pulled from the GitHub API (one request
per repo, cached), so file existence is *proven* rather than inferred from a README. Each repo's task
filenames were then **diffed against the canonical
[xlang-ai/OSWorld](https://github.com/xlang-ai/OSWorld) release (375 example JSONs)** — this is the
step that separates a vendored stock copy of OSWorld from genuinely new tasks. Many repos ship all
369–375 stock examples and would otherwise look like they contribute data.

---

## Ships NEW task files beyond stock OSWorld

| Repo | New task files | What they are | Paper |
|---|---:|---|---|
| [thudm/ComputerRL](https://github.com/thudm/ComputerRL) | **181** | **Synthesized** OSWorld-format tasks under `evaluation_examples/examples_office/ow-*`. One was fetched and inspected directly — it is a complete task: `id`, `instruction`, `config` (download + open a `.docx`), and an `evaluator` block with `postconfig`. Setup **and** executable verifier, i.e. genuinely runnable. **Best match if you want generated OSWorld-format tasks.** | [ComputerRL](https://arxiv.org/abs/2508.14040) |
| [showlab/macosworld](https://github.com/showlab/macosworld) | **231** | A complete new macOS benchmark under `tasks/` (advanced + per-app splits). Different OS and schema, same task-config idea; 202 multilingual tasks across 30 apps plus a safety subset. | [macOSWorld](https://arxiv.org/abs/2506.04135) |
| [OpenGVLab/ScaleCUA](https://github.com/OpenGVLab/ScaleCUA) | **264** | Vendors OSWorld **including the Windows split** (`evaluation/OSWorld/evaluation_examples/examples/Windows/...`), plus AndroidLab and MacOSArena task sets. Broadest multi-benchmark harvest. | ScaleCUA |
| [SALT-NLP/PopupAttack](https://github.com/SALT-NLP/PopupAttack) | **70** | OSWorld-Windows variants (`*-win.json`) plus popup-attack-injected variants of stock tasks — useful if you want adversarial/stressor variants of an existing task set. | PopupAttack |
| [sharryXR/GUIDE](https://github.com/sharryXR/GUIDE) | 12 | Vendors OSWorld whole under `osworld/`; the 12 non-stock files look like ablation configs (`test_ablation_grounding*.json`), not new tasks. | GUIDE |

## Vendored stock OSWorld only — convenient mirror, no new tasks

| Repo | New files | Note |
|---|---:|---|
| [meituan/EvoCUA](https://github.com/meituan/EvoCUA) | 0 | 423 task files, all identical to the canonical release |
| [SalesforceAIResearch/CoAct-1](https://github.com/SalesforceAIResearch/CoAct-1) | 3 | The 3 extras are `infeasible_tasks.json` / split configs, not tasks |

## Mentions OSWorld but ships no task files

`OpenGVLab/ZeroGUI` (`data/osworld_test_all.jsonl` is an ID list, not task configs) ·
`dvlab-research/ARPO` (subset shell scripts only) · `simular-ai/Agent-S` (`osworld_setup/` only) ·
`UCSC-VLAA/VLAA-GUI` · `X-PLUG/MobileAgent` · `xlang-ai/OpenCUA` · `CcQunResearch/VAGEN` ·
`LEON-gittech/Verl_GUI`

---

## Adjacent — per-step verifiable task sets in a different format

Not OSWorld schema, but they encode the same contract TRACER uses: ground truth at every intermediate
step, not only the final answer.

| Repo | Why it matters | Paper |
|---|---|---|
| [som-shahlab/health-admin-bench](https://github.com/som-shahlab/health-admin-bench) | 135 tasks decomposed into **1,698 subtasks**, each with an `evals` block: **1,177 deterministic JMESPath checks + 521 LLM-judge rubrics**. That deterministic-vs-judge split is close to the TRACER ~85/15 design. Tasks at `benchmark/v2/tasks/<type>/*.json`, schema at `harness/config/task_schema.py`. | [HealthAdminBench](https://arxiv.org/abs/2604.09937) |
| [KeLes-Coding/NatureGAIA](https://github.com/KeLes-Coding/NatureGAIA) | Tasks in `task/*.json` carry an `atomic_tasks_answer` array alongside `final_answer` — explicit per-step ground truth — validated by a dual-level (semantic + state) checker in `answer_validation_agent.py`. | [NaturalGAIA](https://arxiv.org/abs/2508.01330) |
| [VeriGUI-Team/VeriWeb](https://github.com/VeriGUI-Team/VeriWeb) | 302 tasks as chains of interdependent subtasks with fixed verifiable targets; graded at each intermediate subtask rather than final-answer only. | [VeriWeb](https://arxiv.org/abs/2508.04026) |
| [HITsz-TMG/WindowsWorld](https://github.com/HITsz-TMG/WindowsWorld) | 181 cross-application desktop tasks, avg **4.97 intermediate checkpoints** per task, process-aware scoring. | [WindowsWorld](https://arxiv.org/abs/2604.27776) |

---

## Reproducing / extending

```bash
curl -sSL -o papers.yaml \
  https://raw.githubusercontent.com/OSU-NLP-Group/GUI-Agents-Paper-List/main/papers.yaml
python probe_repos.py list2_candidates.json   # caches GitHub trees to disk, never refetches
```

Unauthenticated GitHub allows **60 core requests/hour**, which is why only the 16 OSWorld-mentioning
repos were probed. Setting `GITHUB_TOKEN` raises the limit to 5,000/hour and would let the same
tree-diff run across all **246** repos with code links — that is the cheapest way to widen this list.
