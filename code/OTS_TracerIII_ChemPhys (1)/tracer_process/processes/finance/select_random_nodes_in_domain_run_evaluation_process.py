
from pathlib import Path
from time import time
import os
import pandas as pd
import json
import random
from tracer_process.knowledge_graph.orchestrate_knowledge_graph import cli_main as dkg_main
from tracer_process.evaluation_cases_creation.orchestrate_evaluation import cli_main as eval_main


_TRACER_PROCESS = Path(os.environ.get(r"tracer-iii\tracer_process", Path(__file__).resolve().parent.parent))
STACKS_DIR = _TRACER_PROCESS / "stacks_dir"
SEEDS_DIR = _TRACER_PROCESS / "seeds_dir"
CFG_DKG_PATH = str(_TRACER_PROCESS / "knowledge_graph" / "config_knowledge_graph.json")
CFG_EVAL_PATH = str(_TRACER_PROCESS / "evaluation_cases_creation" / "config_evaluation.json")

if __name__ == '__main__':

    for _ in range(3):
        start = time()
        '''
        1. Randomly choose a domain from out list of domains. 
        2. randomly choose a number between 1 to 10 - the number of nodes in the stack sample.
        3. randomly choose that number of nodes from the domain sample. save them to a stack file - find the last in line and add 1 to the extension
        '''
        # table of domains and number of equations in that domain
        df_domains_equation_count = dkg_main(argv=["--config", CFG_DKG_PATH, "domains"])
        # randomly choose a domain according to the probability of appearance
        chosen_domain = df_domains_equation_count.sample(n=1, weights="probability").iloc[0]["domain"]
        print(f"\nChosen domain: {chosen_domain}")

        # randomly choose a number between 1 and 5, that would be the number of equations randomly chosen in the domain
        # to create the stack file
        # the equations list
        equations_in_domain = dkg_main(argv=["--config", CFG_DKG_PATH, "list", "--domain", chosen_domain])
        all_eqs = pd.DataFrame(equations_in_domain).func_name.to_list()
        # the number of equations to randomly use from the list
        n_equations = random.randint(1, 5)
        if len(all_eqs) < n_equations:
            n_equations = len(all_eqs)
        # choose equations
        eqs_list = random.sample(all_eqs, n_equations)
        print(f"Selected {len(eqs_list)} equations: {eqs_list}")

        # save the list in the stack_dir
        # Check/create stacks directory and set stack number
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
        # save
        stack_path = STACKS_DIR / f"case_{stack_number}.json"
        stack_path.write_text(json.dumps(eqs_list, indent=2), encoding="utf-8")
        print(f"Saved {len(eqs_list)} equations to {stack_path}")

        '''
        run the evaluation. share the path to the stack_file
        random select 1-4
        1 - only enable-charts
        2 - only enable-fx
        3 - enable charts and FX together
        4 - enable non of them
        '''
        variant = random.randint(1, 4)
        argv = ["--config", CFG_EVAL_PATH, "build", "--stacks-file", str(stack_path), "--combined"]
        if variant == 1:
            argv.append("--enable-charts")
        elif variant == 2:
            argv.append("--enable-fx")
        elif variant == 3:
            argv.extend(["--enable-charts", "--enable-fx"])
        # variant 4: neither
        print(f"Variant {variant}: {' '.join(argv)}")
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
        print(f"\n--- Case {stack_path.stem}) completed in {int(minutes)}m {seconds:.1f}s ---\n")