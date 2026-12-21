```
You are an expert prompt engineer.
I need your help in creating a prompt for generating synethetic scenarios based on given equations, values, and domains 
of research. 
1. use /effort max
2. you will be validated by Codex and a human expert, so do the best you can
3. output the prompt suggestion to C:\Users\ISR831\Documents\git\tracer-iii\full_evaluation_process\prompt_suggestion.md
4. if there are any questions related to the cases and tasks, or maybe the example. ask before you start creating the required
prompt. If something is not fully understood, ask as you need. I'm here for you.
5. create a todo list when working on complex tasks to track progress and remain on track 

follow the problem depicted in <Case>.
Then follow the requirements from you given in <Tasks>, and only them. Nothing else. 
Use the examples in <Examples> to understand the final goal. Do not copy or use these <Examples>, they are only to show 
you how complex and good results can be made with vibe coding 
```



<Case>:
1.
``` problem description
I have a problem, the prompt that is generated in the file 
"C:\Users\ISR831\Documents\git\tracer-iii\scripts\generate_rlvr_cases.py" in the function  "run_combined_case"
in which the function generate_case_prose is creating it. in that function 
_call_llm(system=GENERATION_SYSTEM, user=user_msg, model=model, max_tokens=32768)
is called, where
GENERATION_SYSTEM = """\
You are the RLVR Case Generation System (RCGS). Follow the RCGS Turnkey exactly.

Your output for this single call must be a valid JSON object matching RCGS Schema (Section 9).
Do NOT wrap in markdown code fences. Return raw JSON only.

Key rules:
1. prompt_md must contain NO ground-truth output values from the provided steps.
2. Questions Q1..Qm must follow execution_order exactly.
3. Include 3-5 stressors from the RLVR Stressor Taxonomy; list them in stressor_manifest.
4. Conventions & Constraints must name the specific exhibit and row for each ambiguity.
5. ideal_response_md must show full arithmetic for each step using the EXACT numeric outputs.
6. hidden_constraints_md: 5-10 evaluator-only constraints not mentioned in prompt_md.
"""
and user_msg is 
    user_msg = (
        f"## RCGS TURNKEY\n\n{turnkey}\n\n"
        f"## TARGET AGENT PROFILE\n\n{agent_profile}\n\n"
        f"## RUBRIC CONSTRAINTS (TOON FORMAT)\n\n{rubric_toon}\n\n"
        f"## FROZEN GROUND TRUTH ({n_steps} steps)\n\n{json.dumps(gt_json, indent=2)}\n\n"
        f"## COMPILED RUBRIC ({len(rubric_json['items'])} items)\n\n{json.dumps(rubric_json, indent=2)}\n\n"
        f"## WORLD METADATA\n\n{json.dumps(world, indent=2)}\n\n"
        f"Generate case_id = \"{case_id}\". "
        "Return JSON matching RCGS Schema from Section 9. No prose outside the JSON."
    )
   where the files agent_profile, rubric_toon, turnkey are given in the files that are in the folder 
   C:\Users\ISR831\Documents\git\tracer-iii\config

My problem is that the output prompt is generic, simple, and not what my clients are looking for.
see the first example in <Examples> (Example 1) to understand what I'm talking about  
```
2.
```desired output
What my clients want is examples that look like Example 2 and Example 3 in <Examples>.
In addition there should also be plots included and data analyzed from graphs, tables, histograms, foreign exchange related
problems where the currency change, which depends on the data needs to be extracted from some database or the web, as part
of the complexity of the problems. 
```
3.
```How this complex beautiful prompts were created
These prompts given in Examples 2 and 3 in <Examples> were created in vibe coding session, with repeated output and response
from our prompt engineer. However if we want to automate the process, we cannot create each such synthetic prompt
with a human interactor helping the LLM machine creating it.
In the folder C:\Users\ISR831\Documents\git\tracer-iii\scripts\case_specific_old you can see all the files that were
created in the vibe coding sessions. use them to understand how to build a general prompt that will be inserted
to the function _call_llm(system=GENERATION_SYSTEM, user=user_msg, model=model, max_tokens=32768) to create 
the scenario prompt.md.
All the instructions in  
Key rules:
1. prompt_md must contain NO ground-truth output values from the provided steps.
2. Questions Q1..Qm must follow execution_order exactly.
3. Include 3-5 stressors from the RLVR Stressor Taxonomy; list them in stressor_manifest.
4. Conventions & Constraints must name the specific exhibit and row for each ambiguity.
5. ideal_response_md must show full arithmetic for each step using the EXACT numeric outputs.
6. hidden_constraints_md: 5-10 evaluator-only constraints not mentioned in prompt_md.
are true, we need the stressors, and confusers, and constraints, etc. 
but the prompt must give a complex, real life scenario, with stressors and confusers included in the prompt.md scenario
like shown for example in Examples 2 and 3 in <Examples>.
```
<Tasks>:
1.
```
read the instructions in above, read the <Cases> and the <Examples> in deep mode research
```
2.
```
Ask any questions needed to completely understand the scope of the problem
```
3.
```
  1. Scope: GENERATION_SYSTEM only, or also user_msg?                            
  Currently the pipeline has two parts: the system prompt (GENERATION_SYSTEM) and
   the user message (user_msg which injects turnkey + agent_profile + rubric + GT
   + world metadata). Should I:
  - (a) Replace only GENERATION_SYSTEM with a much richer system prompt, or
  - (b) Also suggest modifications to the user_msg structure?
answer: yes both



  2. Plots, histograms, FX conversion
  You mention wanting "plots, data analyzed from graphs, tables, histograms,
  foreign exchange related problems." The current examples (2 & 3) don't include
  actual plot images - they use ASCII box tables. Should these be:
  - ASCII-rendered within the markdown (histogram bars, sparklines, rate tables)?
  - References to "see attached chart" as part of the narrative realism?
  - FX conversion requirements embedded via multi-currency exhibits (e.g., one
  exhibit in EUR, another in USD, with a rate table)?
answer: 
1. give an option of creating images by some LLM that can create images (maybe with python or diffusion capabilities)
and include links to the markdown such that it can be shown in view mode (like seen in real life scenarios pdf file)
2. regarding FX. The complexity here is the possibility of extracting past data and being able to understand the date the is required.
Such possibility needs to be included and also stressors can use it if say multiple dates are given in the scenario prompt.

But 1 ans 2 are only optional suggestions that should be available in the tool box of agent that is sent to call_llm
  
  3. GT chain size
  The current pipeline typically generates 3-8 equation steps from DKG seeds.
  Examples 2 and 3 have 20-40+ computation steps. Should the prompt instruct the
  LLM to expand the narrative complexity around whatever GT chain it receives
  (even small ones), or will the GT chains fed to this prompt already be larger?
answer: this is why we include up tp 5 equations (1-5), that can form up to 5 chains each 3-8
equations so up to 15-40 equations steps
```
4.
```
output the prompt suggestion to C:\Users\ISR831\Documents\git\tracer-iii\full_evaluation_process\prompt_suggestion.md
```
5.
```
do not assume the two examples are how all examples       
should look like (do not over fit to those examples), or a mix between the two. These are only  
two examples very generic that do not represent all         
possible scenarios. Try to generalize as possible the file. 
 It is not always that there will be a jonior making        
mistakes, or a scenario of a meeting, etc. there can even   
be simple ones like someone asking the LLM some questions   
and asks for help.                                          
Please generalize as possible. even the simple example I    
gave above is only one example from many many diversified   
possible scenarios that can be dynthesized  
```

<Examples>:
1.
```Example 1
read it in the file "C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\old_case_1_seeds\case_1_seeds_case_1\prompt.md"
```
2.
```Example 2
read it in the file "C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\old\case_fund_launch_cross_domain\prompt.md"
```
3.
```Example 3
read it in the file "C:\Users\ISR831\Documents\git\tracer-iii\data\rlvr\factory\old\case_corp_finance_valuation\prompt.md"
```