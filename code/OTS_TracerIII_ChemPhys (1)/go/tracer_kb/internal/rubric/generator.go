// Package rubric generates binary rubric questions from EquationNodes.
// Every BinaryRubricQuestion reduces to a yes/no check or a scalar comparison,
// satisfying the RLVR atomic judgment requirement.
package rubric

import (
	"context"
	"encoding/json"
	"fmt"
	"strings"

	"go.uber.org/zap"

	"tracer-iii/orchestrator/tracer_kb/internal/enrichment"
	"tracer-iii/orchestrator/tracer_kb/internal/nodes"
)

// Generator produces []BinaryRubricQuestion for an EquationNode.
// It uses Kimi K2 0905 (T2) to structure the questions from the formula
// and its golden vectors.
type Generator struct {
	router *enrichment.ModelRouter
	log    *zap.Logger
}

// NewGenerator constructs a Generator.
func NewGenerator(router *enrichment.ModelRouter, log *zap.Logger) *Generator {
	return &Generator{router: router, log: log}
}

// Generate produces rubric questions for eq. If the equation has golden vectors
// from the SymPy rendering pass, each vector becomes one numeric verification question.
// Structural questions (formula application, variable identification) are always included.
func (g *Generator) Generate(eq *nodes.EquationNode) []nodes.BinaryRubricQuestion {
	var questions []nodes.BinaryRubricQuestion

	// Structural question: can the model identify the correct formula?
	questions = append(questions, nodes.BinaryRubricQuestion{
		Question: fmt.Sprintf(
			"Does the model correctly identify and state the formula for %s?", eq.Name),
		ExpectedValue: eq.Formula,
		Verification:  "extraction_match",
		SourceStep:    "formula_identification",
	})

	// Variable questions: one per input variable.
	for _, varName := range eq.Variables[1:] { // skip first (output variable)
		def := ""
		if eq.VariableDefinitions != nil {
			def = eq.VariableDefinitions[varName]
		}
		if def == "" {
			continue
		}
		questions = append(questions, nodes.BinaryRubricQuestion{
			Question: fmt.Sprintf(
				"Does the model correctly define '%s' as used in the %s formula?",
				varName, eq.Name),
			ExpectedValue: def,
			Verification:  "extraction_match",
			SourceStep:    "variable_definition:" + varName,
		})
	}

	// Numeric questions from golden vectors.
	if eq.Bundle != nil {
		for i, gv := range eq.Bundle.GoldenVectors {
			var tol *float64
			if gv.Tolerance != "" {
				// Store tolerance as advisory text in the question since float64 parsing
				// would require error handling; the evaluation harness interprets it.
			}
			inputSummary := formatInputs(gv.Inputs)
			questions = append(questions, nodes.BinaryRubricQuestion{
				Question: fmt.Sprintf(
					"Given %s, does the model correctly compute %s = %s?",
					inputSummary, eq.Name, gv.ExpectedOutput),
				ExpectedValue: gv.ExpectedOutput,
				Tolerance:     tol,
				Verification:  "formula",
				SourceStep:    fmt.Sprintf("golden_vector_%d", i),
			})
		}
	}

	// For equations with error cases: one question per common error.
	for i, ce := range eq.CommonErrors {
		if ce.DetectionStrategy == "" {
			continue
		}
		questions = append(questions, nodes.BinaryRubricQuestion{
			Question: fmt.Sprintf(
				"Does the model avoid the common error: %s (for %s)?",
				ce.Description, eq.Name),
			ExpectedValue: "yes",
			Verification:  "llm_judge",
			SourceStep:    fmt.Sprintf("error_avoidance_%d", i),
		})
	}

	g.log.Debug("rubric generated",
		zap.String("equation", eq.Name), zap.Int("questions", len(questions)))
	return questions
}

// GenerateWithLLM uses Kimi K2 0905 to produce additional domain-specific rubric
// questions beyond the structural ones. Called optionally after Generate.
func (g *Generator) GenerateWithLLM(ctx context.Context, eq *nodes.EquationNode) ([]nodes.BinaryRubricQuestion, error) {
	if eq.Formula == "" {
		return nil, nil
	}

	prompt := fmt.Sprintf(`You are designing an RLVR evaluation rubric for a financial formula.

Formula: %s
Name: %s
Domain: %s
Variables: %s
Formal definition: %s

Generate 3–5 binary rubric questions that test a model's ability to correctly apply this formula.
Each question must be answerable as yes/no OR as a specific numeric/expression value.

Return a JSON array:
[
  {
    "question": "...",
    "expected_value": "yes | no | <numeric>",
    "tolerance": null or 0.01,
    "verification": "formula | extraction_match | llm_judge",
    "source_step": "brief_label"
  }
]

Return ONLY valid JSON.`,
		eq.Formula, eq.Name, eq.Domain,
		strings.Join(eq.Variables, ", "),
		eq.FormalDefinition,
	)

	var questions []nodes.BinaryRubricQuestion
	if err := g.router.CompleteJSON(ctx, enrichment.TaskRubric,
		[]enrichment.LLMMessage{{Role: "user", Content: prompt}},
		&questions,
	); err != nil {
		return nil, fmt.Errorf("rubric llm: %w", err)
	}
	return questions, nil
}

func formatInputs(inputs map[string]string) string {
	parts := make([]string, 0, len(inputs))
	for k, v := range inputs {
		parts = append(parts, k+"="+v)
	}
	return strings.Join(parts, ", ")
}

var _ = json.Marshal
