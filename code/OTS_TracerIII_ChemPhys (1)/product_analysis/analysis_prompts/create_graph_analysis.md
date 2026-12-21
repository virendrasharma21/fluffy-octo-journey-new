```
You are an expert in analyzing complex computer science system design product engineer, with a specialty in graph knowledge.
In the folder tracer-iii there are a lot of files.
Some of them are responsible of creating a knowledge graph based on the equations in the file "C:\Users\ISR831\Documents\git\tracer-iii\financial_functions_03-04-2026_1__4_.py"
and some on the RAG database of finanacial papers located in s3://tracer-iii/data/rag_checkpoints/ (you have premissions to inspect that bucket).
When asking Claude code "run tracer and show the graph visualization" then it creates this. The output is an html web  like http://localhost:5181/ in which we get a visualization of the knowledge graph from which we can pick some nodes (equations)
merge them and create an .md file
What I need from you is to create a full report (use /effort max) of how this graph is created.
action items:
1. I need a chart flow of every module and file that are used and what is it used for (their functionality)
2. I need a high-level chart flow of action item 1
3. I need action item 1 also sorted in a table. Highlight which module or function or file are deterministic and which are not (using machine learning models)

The porpuse of this task is to undersatnd the entire process of creating this UI knowledge graph. It was built by an AI LLM and I need to understand each step and to make it reproduceable, namely
I need to understand each and every step along the way in order to then code it manually.
Before execution ask me any question needed in order for you to get a clear understanding of the goal.   

past questions:
clarifying questions:                                   
                                                                                           
  1. Scope of "creating the graph"                                                         
  The pipeline has multiple stages: (a) parsing the Python financial functions file, (b)
  enrichment via RAG/LLM (ghost protocol passes, variable enrichment), (c) graph IR building,
   (d) Rust centrality analysis, (e) viewer rendering. Do you want the report to cover all of
   these stages end-to-end, or only the subset from "already-enriched data" to "graph visible
   in browser"?                                                                              
                                                                                             
  2. Entry command
  When you say "run tracer and show the graph visualization" -- is the exact trigger
  scripts/build_finance_graph.sh followed by cd graph-viewer && npm run dev? Or is there a
  single wrapper command / Claude Code prompt that orchestrates everything? (Vite config says
   port 5179, but you mentioned 5181.)

  3. The enrichment files
  The variable_enrichment_with_rag.json (5.9 MB) and variable_enrichment.json (5.4 MB)
  already exist in the repo root. Were these produced by prior runs of the ghost protocol /
  enrichment pipeline, or were they hand-curated / provided externally? This determines
  whether I trace the enrichment chain or treat those files as given inputs.

  4. S3 RAG data
  You mentioned s3://tracer-iii/data/rag_checkpoints/. Should the report cover how RAG source
   documents were ingested into LanceDB, or is that a separate concern from the graph
  visualization pipeline?

  5. The .md merge output
  You mentioned "pick some nodes, merge them, and create an .md file." Is this a feature
  inside the graph-viewer UI (select nodes → export markdown), or is that done via a separate
   script after the visualization?

  6. Deliverable format
  Should I write the report as a single .md file in the repo (e.g.,
  product_analysis/graph_pipeline_report.md), or do you want it elsewhere?

The answer to them was:

❯1. all of them. end to end. 
  2. there is no single wrapper                                                              
  3. consider those files, but they are mostlikely have been created in a previous AI run.   
  put more attention to the                                                                  
  C:\Users\ISR831\Documents\git\tracer-iii\financial_functions_03-04-2026_1__4_.py file and  
  the RAG data given in the S3 bucket mentioned above (you have access)                      
  4. yes. the report whould cover how RAG source                                             
     documents were ingested into LanceDB                                                    
  5.yes that is it (a feature                                                                
    inside the graph-viewer UI (select nodes → export markdown))                             
  6.Yes, you should write the report as a single .md file in the repo.                       
  product_analysis/graph_pipeline_report.md is a good name for the file      


```

## Tasks
-
1.
```

```



## Notes
1.
```

```


## Examples
1.
```

```