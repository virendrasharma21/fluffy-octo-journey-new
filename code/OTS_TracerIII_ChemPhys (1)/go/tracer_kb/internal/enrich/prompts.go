package enrich

import (
	"fmt"
	"sort"
	"strings"
)

// SYSTEM_PROMPT is the fixed system instruction for pass-1 enrichment.
const SYSTEM_PROMPT = `You are a CFA charterholder and quantitative finance expert. You are building a financial knowledge graph where every parameter is a VARIABLE and every function is a CONSTRAINT EQUATION that binds variables together.

You will receive:
1. A batch of related financial functions with their signatures, docstrings, parameter descriptions, and Python implementations.
2. Relevant passages from authoritative finance textbooks (Hull, Fabozzi, Encyclopedia of Financial Models, etc.) retrieved for context.

For EACH function in the batch, produce a JSON object with ALL of the following. Be precise — your descriptions will be used to disambiguate parameters across 803 functions, so vague descriptions are useless.

{
  "function_name": "<n>",
  "function_context": "<One sentence. What this function specifically computes, precise enough to distinguish it from every other function in this batch. Ground in textbook definitions where possible.>",
  "params": {
    "<param_name>": {
      "precise_description": "<2-3 sentences. Specific enough that no other parameter in the corpus could match this description. Reference textbook definitions from the retrieved passages. State what this parameter IS in authoritative terms.>",
      "canonical_names": ["<Standard CFA/Hull/Fabozzi terms for this exact quantity>"],
      "source_type": "<market_observable|contractual|temporal|institutional|assumed|derived_from_convention|derived_from_model>",
      "economic_type": "<rate|price|ratio|count|weight|volatility|time|currency|indicator|array|other>",
      "is_not": ["<Top 3-5 plausible confusions, stated precisely. E.g., 'not the yield to maturity (which is the IRR of all cash flows)' rather than 'not a different rate'>"],
      "valid_range": {"min": <n>, "max": <n>, "note": "<what this range covers>"},
      "edge_range": {"min": <n>, "max": <n>, "note": "<unusual but valid values>"},
      "invalid_conditions": ["<What makes this param invalid>"]
    }
  },
  "implicit_constraints": [
    {
      "type": "<mathematical|convention|instrument_scope|regime|joint_parameter|precondition>",
      "constraint": "<Precise statement. Ground in textbook where possible.>",
      "binding": "<hard|soft|conditional_activation>",
      "variables_bound": ["<param names this touches>"]
    }
  ],
  "edge_case_behavior": ["<What happens at boundary values>"]
}

CRITICAL REQUIREMENTS:
- Read the Python IMPLEMENTATION and COMPUTATION STEPS, not just the description. The math reveals precise meaning (np.exp(-rate*T) = continuous compounding, (1+rate)**n = discrete compounding).
- Use the retrieved textbook passages to GROUND your descriptions. If Hull defines a term one way and the implementation matches, reference that. If the implementation deviates, note it.
- Two parameters with the same name in different functions may be DIFFERENT quantities. "t" appears in 68 functions with different meanings. "r" appears in 43. Your descriptions must distinguish them precisely.
- For implicit_constraints: what would a CFA candidate know that isn't in the description? Compounding conventions, distribution assumptions, no-arbitrage conditions, instrument scope, regime assumptions.
- For edge_case_behavior: zero, infinity, equality, near-zero denominators.

Return a JSON array, one object per function. No preamble, no commentary, no markdown fences. Raw JSON only.`

// BuildUserPrompt assembles the user message for one enrichment batch.
func BuildUserPrompt(batch Batch, equations []*Equation, ragResults []RAGResult) string {
	var sb strings.Builder
	fmt.Fprintf(&sb, "Domain: %s\nSubdomain: %s\n\n## Relevant textbook passages:\n\n", batch.Domain, batch.SubDomain)
	for _, rr := range ragResults {
		fmt.Fprintf(&sb, "[Source: %s, %s]\n%s\n\n", rr.Chunk.Source, fmtPages(rr.Chunk.Pages), rr.Chunk.Text)
	}
	fmt.Fprintf(&sb, "## Functions to enrich (%d functions):\n\nDependencies within this batch:\n", len(equations))
	if len(batch.IntraBatchEdges) == 0 {
		sb.WriteString("None\n")
	} else {
		for _, e := range batch.IntraBatchEdges {
			sb.WriteString(e)
			sb.WriteByte('\n')
		}
	}
	sb.WriteByte('\n')
	for _, eq := range equations {
		if eq == nil {
			continue
		}
		fmt.Fprintf(&sb, "---\n### %s — %s\n\n", eq.FuncName, eq.HumanName)
		fmt.Fprintf(&sb, "Description: %s\nFormula: %s\nParameters:\n", eq.Description, eq.Formula)
		pnames := sortedIRParamNames(eq.Params)
		for _, p := range pnames {
			desc := irParamDesc(eq.Params, p)
			fmt.Fprintf(&sb, "  - %s: %s\n", p, desc)
		}
		fmt.Fprintf(&sb, "Return: %s\nFeeds into: %s\n\nComputation steps:\n",
			eq.ReturnDescription, fmtYAsX(eq.YAsX))
		if len(eq.ComputationSteps) == 0 {
			sb.WriteString("  (none)\n")
		} else {
			for _, s := range eq.ComputationSteps {
				sb.WriteString("  ")
				sb.WriteString(s)
				sb.WriteByte('\n')
			}
		}
		fmt.Fprintf(&sb, "\nFull implementation:\n%s\n\n", eq.ImplementationPython)
	}
	fmt.Fprintf(&sb, "Produce the enrichment JSON array for all %d functions.\n", len(equations))
	return sb.String()
}

func fmtPages(pages []int) string {
	if len(pages) == 0 {
		return "pp. ?"
	}
	if len(pages) == 1 {
		return fmt.Sprintf("p. %d", pages[0])
	}
	lo, hi := pages[0], pages[0]
	for _, p := range pages {
		if p < lo {
			lo = p
		}
		if p > hi {
			hi = p
		}
	}
	if lo == hi {
		return fmt.Sprintf("p. %d", lo)
	}
	return fmt.Sprintf("pp. %d-%d", lo, hi)
}

func fmtYAsX(yx []string) string {
	if len(yx) == 0 {
		return "none"
	}
	return strings.Join(yx, ", ")
}

func sortedIRParamNames(params []IRParam) []string {
	names := make([]string, len(params))
	for i, p := range params {
		names[i] = p.Name
	}
	sort.Strings(names)
	return names
}

func irParamDesc(params []IRParam, name string) string {
	for _, p := range params {
		if p.Name == name {
			if p.Desc != "" {
				return p.Desc
			}
			return p.Definition
		}
	}
	return ""
}
