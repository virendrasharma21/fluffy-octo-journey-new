"""Pick a random PHYSICS dynamical-problem slice and run the physics evaluation
pipeline on it (physics fork of the finance driver).

Per case it: picks one domain, one seed equation in it, one dynamical problem the
seed belongs to, 1-5 other equations from that problem's group, then for EACH chosen
equation adds its full downstream ``y_as_x`` chain (``feeds_out_to`` transitively,
no cap), and finally DROPS any equation not in the chosen domain (the ``y_as_x`` chain
may not cross domains). The union -- tagged with the domain + dynamical-problem name -- is written
to ``stacks_dir/case_N.json`` and handed to the physics evaluation orchestrator with
``--combined`` so all the equations form ONE compound dynamical-problem case.
"""
from collections import deque
from pathlib import Path
from time import time
import os
import pandas as pd
import json
import random
from tracer_process.knowledge_graph.orchestrate_knowledge_graph_physics import cli_main as dkg_main
from tracer_process.evaluation_cases_creation.orchestrate_evaluation_physics import cli_main as eval_main


# This file lives at .../tracer_process/processes/physics/<file>.py -> parents[2] = tracer_process
_TRACER_PROCESS = Path(os.environ.get("TRACER_PROCESS_DIR", Path(__file__).resolve().parents[2]))
STACKS_DIR = _TRACER_PROCESS / "stacks_dir"
SEEDS_DIR = _TRACER_PROCESS / "seeds_dir"
CFG_DKG_PATH = str(_TRACER_PROCESS / "knowledge_graph" / "config_knowledge_graph_physics.json")
CFG_EVAL_PATH = str(_TRACER_PROCESS / "evaluation_cases_creation" / "config_evaluation_physics.json")


def _load_dkg_index():
    """Load the physics DKG JSON (path from the DKG config) and index its equation
    nodes by func_name. Returns (node_by_func, feeds_out_to[func -> [func]])."""
    cfg = json.loads(Path(CFG_DKG_PATH).read_text(encoding="utf-8"))
    proj = cfg.get("project_root") or str(_TRACER_PROCESS.parent)
    dkg_rel = cfg["artifacts"]["phase_I"]["dkg_enriched"]  # data/graph/dkg_enriched_physics.json
    dkg_json = Path(proj) / dkg_rel
    if not dkg_json.is_absolute() and not dkg_json.exists():
        dkg_json = _TRACER_PROCESS.parent / dkg_rel
    dkg = json.loads(dkg_json.read_text(encoding="utf-8"))
    eq_nodes = dkg.get("equations") or []
    node_by_func = {n["func_name"]: n for n in eq_nodes if n.get("func_name")}
    feeds_out = {f: list(n.get("feeds_out_to") or []) for f, n in node_by_func.items()}
    return node_by_func, feeds_out


def _downstream_chain(starts, feeds_out, node_by_func):
    """All equations reachable downstream of ``starts`` via ``feeds_out_to``
    (y_as_x: an equation's output y is the next equation's input x). Transitive,
    no cap; returns the reachable set in BFS order, excluding ``starts``."""
    seen = set(starts)
    out = []
    dq = deque(starts)
    while dq:
        f = dq.popleft()
        for nb in feeds_out.get(f, []):
            if nb in node_by_func and nb not in seen:
                seen.add(nb)
                out.append(nb)
                dq.append(nb)
    return out


if __name__ == '__main__':

    node_by_func, feeds_out = _load_dkg_index()

    for _ in range(1):
        start = time()
        '''
        1. Randomly choose a PHYSICS domain (weighted by its share of equations).
        2. Randomly choose one seed equation in that domain.
        3. Choose one dynamical problem the seed belongs to (its group dict); it may
           be empty, in which case there is no problem and no group-mates.
        4. Randomly add 1-5 OTHER equations from that problem's group (clamped to the
           maximum available).
        5. For EACH chosen equation add its full downstream y_as_x chain (no cap),
           then drop any equation not in the chosen domain (the chain may not cross domains).
        6. Write {domain, dynamical_problem, equations} to stacks_dir/case_N.json.
        '''
        # table of physics domains and the number of equations in each domain
        df_domains_equation_count = dkg_main(argv=["--config", CFG_DKG_PATH, "domains"])
        chosen_domain = df_domains_equation_count.sample(n=1, weights="probability").iloc[0]["domain"]
        print(f"\nChosen physics domain: {chosen_domain}")

        # equations in that domain (func names we also have DKG nodes for)
        equations_in_domain = dkg_main(argv=["--config", CFG_DKG_PATH, "list", "--domain", chosen_domain])
        domain_funcs = [f for f in pd.DataFrame(equations_in_domain).func_name.to_list()
                        if f in node_by_func]
        if not domain_funcs:
            print(f"  (no usable equations in {chosen_domain}; skipping)")
            continue

        # one seed equation (may or may not belong to a dynamical problem)
        seed = random.choice(domain_funcs)
        group = node_by_func[seed].get("dynamical_problem_other_group_members") or {}
        if group:
            problem = random.choice(list(group.keys()))
            members = group.get(problem) or []
            others = [m for m in members if m != seed and m in node_by_func]
            k = min(random.randint(1, 5), len(others))   # clamp to what the group has
            sampled = random.sample(others, k) if k > 0 else []
        else:
            problem = ""
            sampled = []
        chosen = list(dict.fromkeys([seed, *sampled]))
        print(f"Seed: {seed} | dynamical problem: {problem or '(none)'} | "
              f"+{len(sampled)} group-mate(s): {sampled}")

        # for each chosen equation, add its full downstream y_as_x chain (transitive, no cap)
        equations = list(dict.fromkeys([*chosen, *_downstream_chain(chosen, feeds_out, node_by_func)]))
        # DOMAIN FILTER: the y_as_x chain must NOT cross into other domains. After building the
        # union, drop every equation that does not belong to the chosen domain (domain_funcs IS
        # that domain's equation set), so an e.g. Special-Relativity seed cannot leak into GR /
        # cosmology downstream nodes.
        domain_set = set(domain_funcs)
        dropped = [f for f in equations if f not in domain_set]
        equations = [f for f in equations if f in domain_set]
        n_seed_group = sum(1 for c in chosen if c in domain_set)
        print(f"Stack: {len(equations)} equation(s) in '{chosen_domain}' "
              f"(seed+group {n_seed_group} + in-domain y_as_x chain {len(equations) - n_seed_group}; "
              f"dropped {len(dropped)} cross-domain: {dropped})")

        # save the stack in the stacks_dir (case_N.json with the next free N)
        if not STACKS_DIR.exists():
            STACKS_DIR.mkdir(parents=True)
            stack_number = 1
        else:
            existing = [
                int(f.stem.split("_")[-1])
                for f in STACKS_DIR.iterdir()
                if f.stem.split("_")[-1].isdigit()
            ]
            stack_number = max(existing, default=0) + 1
        print(f"Stack number: {stack_number}")
        stack_path = STACKS_DIR / f"case_{stack_number}.json"
        stack_obj = {
            "domain": chosen_domain,
            "dynamical_problem": problem,
            "equations": equations,
        }
        stack_path.write_text(json.dumps(stack_obj, indent=2), encoding="utf-8")
        print(f"Saved stack -> {stack_path}")

        '''
        Run the evaluation on this stack with --combined (all equations -> ONE
        dynamical-problem case) plus a randomly-composed PHYSICS difficulty mix.
        (Finance FX/charts are gone: FX is dropped, figures come from --use-image.)
          --use-stressors                  : plant the physics stressor suite (default off)
          --units-mix {off,auto,aggressive}: non-SI unit mixing the model must convert (GT canonical)
          --use-image                      : force >=1 figure-bearing sub-question
          --require-coordinate-transform   : force a coordinate change to solve (GATES the slice)
          --require-frame-change           : force a reference-frame change to solve (GATES the slice)
        The two transform flags reject slices whose output is not coordinate/frame-dependent,
        so they are applied sparingly to avoid rejecting most randomly-chosen stacks.
        '''
        argv = ["--config", CFG_EVAL_PATH, "build", "--stacks-file", str(stack_path), "--combined"]
        if random.random() < 0.5:
            argv.append("--use-stressors")
        argv += ["--units-mix", "auto"]#random.choice(["off", "auto", "aggressive"])]
        if random.random() < 0.4:
            argv.append("--use-image")
        r = random.random()
        if r < 0.15:
            argv.append("--require-coordinate-transform")
        elif r < 0.30:
            argv.append("--require-frame-change")
        print(f"Run: {' '.join(argv)}")
        try:
            eval_main(argv=argv)
        except SystemExit as e:
            if e.code != 0:
                seeds_path = SEEDS_DIR / f"{stack_path.stem}_seeds.json"
                print(f"\n!!! eval_main failed (exit code {e.code}) for {stack_path.stem}. "
                      f"Deleting stack + seeds files and retrying with new seed. !!!\n")
                stack_path.unlink(missing_ok=True)
                seeds_path.unlink(missing_ok=True)
                continue

        elapsed = time() - start
        minutes, seconds = divmod(elapsed, 60)
        print(f"\n--- Case {stack_path.stem} completed in {int(minutes)}m {seconds:.1f}s ---\n")
