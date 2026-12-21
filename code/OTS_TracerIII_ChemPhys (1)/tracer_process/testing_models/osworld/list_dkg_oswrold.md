# Papers with git links implementing knowledge-graph / chain / reuse methodologies

Source: [OSU-NLP-Group/GUI-Agents-Paper-List](https://github.com/OSU-NLP-Group/GUI-Agents-Paper-List),
`papers.yaml` snapshot pulled 2026-08-11. **560 papers**, 246 with a git link.

**On the starting query:** `?q=knowledge+graph` matches only **5** papers, of which **1** has a code
link — the literal phrase is far too narrow to be useful. The filter used here is
graph/DAG/state-transition **+** chain/tree/subtask-decomposition **+** reusable memory/skill-library/
workflow, which gives **118 papers, 53 with code**. All 53 were triaged; the ones below are the
survivors.

**Evidence levels**

| Level | Meaning |
|---|---|
| `source` | repo source files read directly |
| `readme` | README + file listing read; the method claim is the authors' |
| `tldr` | classified from the paper-list TLDR without opening the repo |

---

## Tier A — persistent structure reused **across** tasks or episodes

The UI-KOBE class: something is written down during one task and consulted during a later one.

| Paper | Structure | Reuse mechanism | Code | Ev. |
|---|---|---|---|---|
| [UI-KOBE](https://arxiv.org/abs/2605.29534) | **App UI knowledge graph** — nodes = semantic UI states, edges = executable transitions; self-loops carry a *schema delta* naming the state variable that changed | Graph built offline by exploration, consulted at runtime. Node identity = embedding recall (threshold 0.85) → **VLM screenshot verification** before merging. Post-hoc audit merges duplicates using semantic similarity + reference screenshots + overlapping outgoing actions. Edge instructions normalized into parameterized templates ("Type Starbucks" → enter-query template). | [YuxiangChai/UI-KOBE](https://github.com/YuxiangChai/UI-KOBE) | `source` |
| [Agent Workflow Memory](https://proceedings.mlr.press/v267/wang25bx.html) | **Workflow memory** — induced sub-routines with example-specific context abstracted out | Offline induction from annotated examples, plus online induction from past experience; reused on later tasks | [zorazrw/agent-workflow-memory](https://github.com/zorazrw/agent-workflow-memory) | `readme` |
| [PolySkill](https://arxiv.org/abs/2510.15863) | **Skill library** — abstract interface class + site-specific concrete subclass | `PolySkillStorage` persists skills; the paper measures a *skill-reusability* rate (fraction of learned skills reused). Files: `core/inducers/polymorphic_inducer.py`, `core/skill_storage.py`, `core/online_hook.py` | [simonucl/PolySkill](https://github.com/simonucl/PolySkill) | `readme` |
| [TreeCUA](https://arxiv.org/abs/2602.09662) | **Exploration tree** — `nodes.jsonl` with parent/child states | Explicitly "maximizes node reuse": one shared state branches into diverse user goals. Files: `exploration/run_tree_exploration.py`, `scripts/replay.py` | [UITron-hub/TreeCUA](https://github.com/UITron-hub/TreeCUA) | `readme` |
| [Go-Browse](https://arxiv.org/abs/2506.03533) | **Graph of visited webpages** per site | Outer loop "reuses information across the multiple inner loop invocations, enabling more efficient and deeper exploration" | [ApGa/Go-Browse](https://github.com/ApGa/Go-Browse) | `readme` |
| [UFO³ / UFO](https://aclanthology.org/2025.naacl-long.26/) | **TaskConstellation — an explicit DAG** of "TaskStars" plus dependencies | "Dynamic graph evolution" — the constellation is rewritten as results arrive; `vectordb/` provides a RAG knowledge substrate over execution traces | [microsoft/UFO](https://github.com/microsoft/UFO) | `readme` |
| [WebChallenger](https://arxiv.org/abs/2606.10423) | **PageMem** — hierarchical tree of a page's semantic sections, extracted deterministically from the DOM | Cached as per-website memory and **shared across all tasks on that site** (`webchallenger/memory/saved_files/`) | [jayoohwang1/webchallenger](https://github.com/jayoohwang1/webchallenger) | `readme` |
| [OSExpert](https://arxiv.org/abs/2603.07978) | **Skill set / action-primitive database** built by exploration | Saved once exploration completes; the agent then "plans only once for long trajectories" using ready-made procedural knowledge | [Lumos-Jiateng/OSExpert](https://github.com/Lumos-Jiateng/OSExpert) | `readme` |
| [ExpSeek](https://arxiv.org/abs/2601.08605) | **Offline experience knowledge base** (entropy-filtered trajectories) | Built from 170 training queries, retrieved during inference on unseen test queries | [WYRipple/ExpSeek](https://github.com/WYRipple/ExpSeek) | `readme` |
| [WebOperator](https://arxiv.org/abs/2512.12692) | **Search tree** with backtracking, plus a separate experience retriever | Best-first tree search within an episode; the `gobrowse/` retriever supplies cross-episode examples. Files: `weboperator/tree_search_agent.py` | [kagnlp/WebOperator](https://github.com/kagnlp/WebOperator) | `readme` |

## Tier B — real structure, but **within** an episode only

Useful as algorithm references; they do not carry knowledge forward between tasks.

| Paper | Structure | Code | Ev. |
|---|---|---|---|
| [Tree Search for LM Agents](https://arxiv.org/abs/2407.01476) | Inference-time search tree over web states | [kohjingyu/search-agents](https://github.com/kohjingyu/search-agents) | `readme` |
| [SVRepair](https://arxiv.org/abs/2602.06090) | Semantic **scene graph** of GUI elements + structural relations, per bug instance | [codefuse-ai/CodeFuse-SVR](https://github.com/codefuse-ai/CodeFuse-SVR) | `readme` |
| [CoAT — Android in the Zoo](https://aclanthology.org/2024.findings-emnlp.702/) | Chain-of-action-thought (prev actions → screen → thought → outcome), in-context | [IMNearth/CoAT](https://github.com/IMNearth/CoAT) | `readme` |
| [Auto-GUI](https://aclanthology.org/2024.findings-acl.186/) | Chain-of-action prompting, in-context | [cooelf/Auto-GUI](https://github.com/cooelf/Auto-GUI) | `readme` |
| [Agent S](https://proceedings.iclr.cc/paper_files/paper/2025/hash/394c7c30ea87b5c3521b4d9e9d419071-Abstract-Conference.html) | Trajectory memory bounded to N image turns in **S3**; narrative/episodic memory existed in earlier S1/S2 | [simular-ai/Agent-S](https://github.com/simular-ai/Agent-S) | `readme` |
| [PC Agent](https://arxiv.org/abs/2412.17589) | "Cognitive trajectories" built by a post-process pipeline over recorded human sessions | [GAIR-NLP/PC-Agent](https://github.com/GAIR-NLP/PC-Agent) | `readme` |
| [CES](https://arxiv.org/abs/2511.22235) | State tracker doing dynamic context compression + state summarization | [hehehahi4/CES](https://github.com/hehehahi4/CES) | `readme` |
| [ProRe](https://arxiv.org/abs/2509.21823) | Sequential probe pipeline: a reasoner schedules checks, an evaluator agent gathers evidence | [V-Droid-Agent/ProRe](https://github.com/V-Droid-Agent/ProRe) | `readme` |
| [Sugilite](https://aclanthology.org/2020.acl-demos.25/) | Programming-by-demonstration; generalizes a parameterized script from a single demo | [tobyli/Sugilite](https://github.com/tobyli/Sugilite) | `readme` |
| [FailureMem](https://arxiv.org/abs/2603.17826) | Hierarchical **failure** memory bank (contextual / cognitive / code) — designed for reuse, but the core engine is **not yet released** | [Ruize-Ma/FailureMem](https://github.com/Ruize-Ma/FailureMem) | `readme` |

## Tier C — matched the keywords but are benchmarks/eval harnesses, not methods

| Repo | Why excluded |
|---|---|
| [jacklishufan/MobileWorld](https://github.com/jacklishufan/MobileWorld) | Eval scripts only (`eval_qa.py`, `eval_gen.py`) | 
| [nanookfyf/MobiBench](https://github.com/nanookfyf/MobiBench) | Per-task FSM evaluator (`env/fsm.py`), built per app, not carried forward |
| [camel-ai/crab](https://github.com/camel-ai/crab) | Benchmark framework; its "graph evaluator" grades sub-goals — it is not agent memory |
| [minnesotanlp/the-amazing-agent-race](https://github.com/minnesotanlp/the-amazing-agent-race) | Generates **DAG-structured puzzles** as *data* (`data/aar-dag/`). Interesting as a task generator; no reuse |
| [meituan/EvoCUA](https://github.com/meituan/EvoCUA) · [ui-voyager/UI-Voyager](https://github.com/ui-voyager/UI-Voyager) · [showlab/Demo2Tutorial](https://github.com/showlab/Demo2Tutorial) · [dvlab-research/ARPO](https://github.com/dvlab-research/ARPO) | No persistent structure documented; ARPO is GRPO + replayed successes with no described store |

## Data-quality issue found in the source list

**"Advancing Mobile GUI Agents: A Verifier-Driven Approach" (V-Droid)** has its `code` field pointing
at `eliahuhorwitz/Academic-project-page-template` — a generic academic website template, not the
method's code. Worth reporting upstream to the paper list.

## Most relevant to TRACER

1. **UI-KOBE's two-stage node identity** — cheap embedding recall, then a *different modality* as the
   precision gate, plus overlapping-outgoing-actions as a third independent signal. It never merges on
   similarity alone. Directly applicable to the DKG homonym-collapse problem.
2. **UI-KOBE's standing audit** — duplicate merging and inconsistent-edge detection run as a
   continuous pass over the artefact, not a one-off review.
3. **Agent Workflow Memory / PolySkill** — the "keep it if it's good" mechanism: abstract the
   example-specific context out of a successful trace, store the residue, measure the reuse rate.
