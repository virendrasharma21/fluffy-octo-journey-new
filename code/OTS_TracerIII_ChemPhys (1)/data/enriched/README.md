# Enrichment output

Default destination for **NotebookLM** and **swarm** enrichment runs:

- `enriched_graph.json` — equation/variable nodes, edges, provenance
- `enriched_graph.html` — D3 force view (open locally in a browser)

## Configure

| Mechanism | Effect |
|-----------|--------|
| `TRACER_ENRICHMENT_OUTPUT_DIR` | Absolute or relative path; overrides default |
| `--output-dir DIR` | Per-run path (`demo/enrich_with_notebooklm.py`, `demo/enrichment_swarm.py`) |

Default when unset: this directory (`data/enriched/`).

## Commands

**Fast (OpenAI + Anthropic chat APIs, no NotebookLM)** — export `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` in the same shell (defaults: `gpt-4o-mini`, `claude-haiku-4-5`):

```bash
python3 demo/enrich_with_notebooklm.py --fast-llm --py "data/File/financial_functions_03-04-2026_1 (4).py" --limit 50
```

NotebookLM (`nlm`) path:

```bash
python3 demo/enrich_with_notebooklm.py --py "data/File/financial_functions_03-04-2026_1 (4).py" --limit 20
python3 demo/enrichment_swarm.py --limit 5 --merge longest
```

Optional timestamped runs: pass `--output-dir data/enriched/run-$(date +%Y%m%d-%H%M)`.
