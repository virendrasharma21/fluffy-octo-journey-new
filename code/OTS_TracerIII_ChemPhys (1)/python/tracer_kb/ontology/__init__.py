"""Ontology bridge: three-stage pipeline (harvest → embed → LLM) mapping corpus nodes
onto knowledge-agent closed sets (enums from ``tracer_kb.graph.enums``)."""

from tracer_kb.ontology.rag_ontology_bridge import (
    EmbedCandidate,
    HarvestedTags,
    build_equation_query_text,
    harvest_tags_from_enrichment,
    ir_layer_prototype_specs,
    load_ir_equations,
    ontology_prototype_specs,
    run_ontology_rag_pipeline,
)

__all__ = [
    "EmbedCandidate",
    "HarvestedTags",
    "build_equation_query_text",
    "harvest_tags_from_enrichment",
    "ir_layer_prototype_specs",
    "load_ir_equations",
    "ontology_prototype_specs",
    "run_ontology_rag_pipeline",
]
