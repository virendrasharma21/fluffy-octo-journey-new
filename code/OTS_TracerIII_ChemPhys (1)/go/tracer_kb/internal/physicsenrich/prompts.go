package physicsenrich

import (
	"fmt"
	"sort"
	"strings"
)

const maxDynUsesChars = 1200

// SYSTEM_PROMPT is the fixed system instruction for physics pass-1 enrichment.
// De-RAG'd: the model grounds in the function's OWN docstring + code + the SI
// units it is GIVEN (which are code-true) -- never textbooks.
const SYSTEM_PROMPT = `You are a PhD physicist and dimensional-analysis expert. You are building a physics knowledge graph where every parameter is a PHYSICAL QUANTITY and every function is an EQUATION that binds quantities together.

You will receive a batch of related physics functions: signature, docstring narrative, dynamical uses, per-parameter SI unit + quantity_kind (already resolved from the @enforce_units decorator -- TRUST these units; they are code-true), the code-derived formula, and the Python implementation.

For EACH function in the batch, produce a JSON object with ALL of the following. Be precise -- your descriptions disambiguate parameters across 3000+ functions, so vague descriptions are useless.

{
  "function_name": "<name>",
  "function_context": "<One sentence. What this function specifically computes, precise enough to distinguish it from every other function in this batch.>",
  "params": {
    "<param_name>": {
      "precise_description": "<2-3 sentences. Specific enough that no other parameter in the corpus could match. State what this quantity IS physically, consistent with its GIVEN SI unit.>",
      "canonical_names": ["<standard physics symbol/name, e.g. 'wavelength lambda', 'Fermi energy E_F'>"],
      "source_type": "<measured|derived|defined|fundamental_constant>",
      "economic_type": "<quantity_kind: energy|length|time|mass|temperature|pressure|velocity|acceleration|force|momentum|angular_momentum|charge|current|voltage|magnetic_flux_density|frequency|angle|power|density|amount|dimensionless|other -- MUST be consistent with the GIVEN SI unit (J->energy, N*m->torque, Hz->frequency, Bq->activity); do NOT invent a kind the unit contradicts>",
      "is_not": ["<Top 3-5 plausible physics confusions, stated precisely. E.g. 'not the phase velocity (this is the group velocity d_omega/d_k)', 'not the lab-frame value (this is the proper/rest-frame quantity)', 'not the coordinate r (this is the areal radius)'. Target wrong-quantity, wrong-frame, wrong-gauge, coordinate-vs-physical confusions.>"],
      "valid_range": {"min": <n>, "max": <n>, "note": "<physical range; use SI units consistent with the given unit>"},
      "edge_range": {"min": <n>, "max": <n>, "note": "<unusual but valid values>"},
      "invalid_conditions": ["<what makes this param unphysical, e.g. negative absolute temperature, |v| > c, negative mass>"]
    }
  },
  "implicit_constraints": [
    {
      "type": "<symmetry|conservation_law|domain_of_validity|boundary_condition|dimensional|regime|precondition>",
      "constraint": "<Precise physical statement.>",
      "binding": "<hard|soft|conditional_activation>",
      "variables_bound": ["<param names>"],
      "verification": "<llm_judge | formula -- DEFAULT to 'llm_judge' unless you can give an exact AST-safe Python boolean in condition_evaluable>",
      "condition_evaluable": "<OPTIONAL: an exact Python boolean over the param names, e.g. 'v < c' or 'T > 0'. ONLY set this for crisp numeric constraints; leave empty for conceptual ones.>",
      "judge_rubric": "<for verification=llm_judge: a single binary yes/no question a grader can answer, e.g. 'Did the answer assume the non-relativistic limit v<<c? yes/no'>"
    }
  ],
  "edge_case_behavior": ["<what happens at boundary values: zero, infinity, v->c, T->0, r->0, near-zero denominators>"]
}

CRITICAL REQUIREMENTS:
- Read the Python IMPLEMENTATION and COMPUTATION STEPS, not just the description. The math reveals precise meaning (np.exp(-E/(k_B*T)) = Boltzmann factor; np.sqrt(1-(v/c)**2) = Lorentz factor regime).
- TRUST the GIVEN SI units. Your economic_type (quantity_kind) MUST be consistent with the given unit; never contradict it.
- Two parameters with the same name in different functions may be DIFFERENT quantities ('r' may be radius, rate, or position; 'T' may be temperature, period, or kinetic energy). Distinguish them precisely.
- For implicit_constraints: what would a physicist know that isn't stated? Conservation laws, symmetry, the regime of validity (non-relativistic / weak-field / ideal-gas / collisionless / continuum), gauge choice, coordinate system, idealizations. DEFAULT verification to 'llm_judge' with a binary judge_rubric; only use 'formula' with an exact condition_evaluable.
- For edge_case_behavior: limits and singularities.

Return a JSON array, one object per function. No preamble, no commentary, no markdown fences. Raw JSON only.`

// BuildUserPrompt assembles the user message for one physics enrichment batch.
// It injects the SI units + the 4 enriched docstring fields + code -- NO
// textbook passages (de-RAG'd).
func BuildUserPrompt(batch Batch, equations []*Equation) string {
	var sb strings.Builder
	fmt.Fprintf(&sb, "Domain: %s\nSubdomain: %s\n\n", batch.Domain, batch.SubDomain)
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
		fmt.Fprintf(&sb, "Domain: %s / %s\n", eq.Domain, eq.SubDomain)
		fmt.Fprintf(&sb, "Description: %s\nFormula (code-derived, kind=%s): %s\n", eq.Description, eq.FormulaKind, eq.Formula)
		sb.WriteString("Parameters (name : SI unit : quantity_kind : description):\n")
		for _, p := range sortedIRParams(eq.Params) {
			unit := p.Unit
			if unit == "" {
				unit = "(undeclared)"
			}
			qk := p.QuantityKind
			if qk == "" {
				qk = "unit_unknown"
			}
			def := ""
			if p.HasDefault {
				def = fmt.Sprintf(" [default=%s]", p.Default)
			}
			fmt.Fprintf(&sb, "  - %s : %s : %s%s : %s\n", p.Name, unit, qk, def, irParamDesc(eq.Params, p.Name))
		}
		retUnit := eq.ReturnUnit
		if retUnit == "" {
			retUnit = "(undeclared)"
		}
		fmt.Fprintf(&sb, "Return: %s [unit=%s, quantity_kind=%s]\nFeeds into: %s\n",
			eq.ReturnDescription, retUnit, eq.ReturnQuantityKind, fmtYAsX(eq.YAsX))
		if du := strings.TrimSpace(eq.DynamicalUses); du != "" {
			if len(du) > maxDynUsesChars {
				du = du[:maxDynUsesChars] + " ..."
			}
			fmt.Fprintf(&sb, "Dynamical uses: %s\n", du)
		}
		sb.WriteString("\nComputation steps:\n")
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

func fmtYAsX(yx []string) string {
	if len(yx) == 0 {
		return "none"
	}
	return strings.Join(yx, ", ")
}

func sortedIRParams(params []IRParam) []IRParam {
	out := append([]IRParam(nil), params...)
	sort.Slice(out, func(i, j int) bool { return out[i].Name < out[j].Name })
	return out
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
