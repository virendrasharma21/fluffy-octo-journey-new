package physicsenrich

// Pass 1 is the LLM enrichment pass for each batch.
// Types: Pass1Result, ParamEnrichment, ImplicitConstraint (defined in types.go).
// Execution: batch loop in runner.go via client.Complete.
