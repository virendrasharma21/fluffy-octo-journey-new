// Package notebooklmenterprise is a small HTTP client for NotebookLM Enterprise REST
// on Discovery Engine (notebooks, sources).
//
// # Supported (documented) surface
//
// The public v1alpha API includes notebook CRUD, sharing, source batch create/upload,
// and audio overview management. See:
// https://cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks
//
// # Not exposed as public REST (as of early 2026)
//
// There is no documented REST equivalent of the consumer “chat with this notebook”
// flow that returns prose or JSON fields (formal_definition, use_case, etc.). Those
// answers are produced in the NotebookLM UI after sources are indexed.
//
// Practical automation path with Enterprise API only: upload structured text sources
// (equation cards including an explicit DEFINITION section) via sources:batchCreate,
// then use the web app for Q&A—or use a separate Google API (e.g. Gemini) if your
// org wires AnswerQuery to a NotebookLM-linked data store.
package notebooklmenterprise
