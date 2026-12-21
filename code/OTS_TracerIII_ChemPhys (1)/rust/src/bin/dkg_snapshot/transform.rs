//! Transform — converts a loaded `DkgInput` into a `schema::Snapshot`.
//!
//! Strategy:
//!   1. First attempt: deserialise the raw value directly as a `Snapshot`. This
//!      works for the tiny fixture and any file already produced by a previous
//!      run of this binary.
//!   2. Fallback: best-effort salvage from the loose `dkg_enriched.json` shape.
//!      We extract variables, equations, domains, models, and model_clusters
//!      from top-level arrays, coercing per-field into the schema types where
//!      possible and leaving unknown/unparseable fields as defaults.
//!
//! Derived edges (BELONGS_TO_DOMAIN, INPUT_TO, OUTPUT_OF, FEEDS_INTO,
//! DECOMPOSES_INTO) are emitted post-hoc if the source did not already include
//! a populated `edges` array.

use std::collections::{BTreeMap, BTreeSet};

use anyhow::Result;
use chrono::Utc;
use serde_json::Value;

use crate::loader::DkgInput;
use crate::schema::*;

pub fn to_snapshot(input: &DkgInput) -> Result<Snapshot> {
    // Fast path: input already matches snapshot shape.
    if let Ok(mut snap) = serde_json::from_value::<Snapshot>(input.value.clone()) {
        snap.schema_version = CURRENT_SCHEMA_VERSION;
        snap.generated_at = Utc::now().to_rfc3339();
        snap.source_file = input.source_path.display().to_string();
        snap.source_sha256 = input.source_sha256.clone();
        // Derive edges from node fields only if the source had none.
        if snap.edges.is_empty() {
            snap.edges = derive_edges(&snap);
        }
        recount_stats(&mut snap);
        return Ok(snap);
    }

    // Fallback: lenient salvage from the raw enriched DKG shape.
    let v = &input.value;

    let variables: Vec<VariableNode> = v
        .get("variables")
        .and_then(|x| x.as_array())
        .map(|arr| arr.iter().filter_map(lenient_variable).collect())
        .unwrap_or_default();

    let equations: Vec<EquationNode> = v
        .get("equations")
        .and_then(|x| x.as_array())
        .map(|arr| arr.iter().filter_map(lenient_equation).collect())
        .unwrap_or_default();

    let domains: Vec<DomainNode> = v
        .get("domains")
        .and_then(|x| x.as_array())
        .map(|arr| arr.iter().filter_map(lenient_domain).collect())
        .unwrap_or_default();

    let mut snap = Snapshot {
        schema_version: CURRENT_SCHEMA_VERSION,
        generated_at: Utc::now().to_rfc3339(),
        source_file: input.source_path.display().to_string(),
        source_sha256: input.source_sha256.clone(),
        stats: SnapshotStats {
            variable_count: 0,
            equation_count: 0,
            model_count: 0,
            model_cluster_count: 0,
            domain_count: 0,
            edge_count: 0,
            atomic_variables: 0,
            composite_variables: 0,
            max_decomposition_depth: 0,
            variables_with_verified_definitions: 0,
            equations_with_verified_definitions: 0,
            equations_with_canonical_scenarios: 0,
            inconsistent_field_count: 0,
            difficulty_distribution: BTreeMap::new(),
        },
        variables,
        equations,
        models: vec![],
        model_clusters: vec![],
        domains,
        domain_bridges: vec![],
        conventions: vec![],
        document_schemas: vec![],
        regulatory_rules: vec![],
        regulatory_bodies: vec![],
        jurisdictions: vec![],
        edges: vec![],
        layouts: Layouts {
            force_atlas2: vec![],
            sugiyama: vec![],
            tree: vec![],
        },
        analytics: Analytics {
            pagerank: BTreeMap::new(),
            katz: BTreeMap::new(),
            betweenness: BTreeMap::new(),
            eigenvector: BTreeMap::new(),
            harmonic: BTreeMap::new(),
            k_core: BTreeMap::new(),
            burt_brokerage: BTreeMap::new(),
            scc_id: BTreeMap::new(),
            in_degree: BTreeMap::new(),
            out_degree: BTreeMap::new(),
        },
        enrichment_log_index: vec![],
    };

    snap.edges = derive_edges(&snap);
    recount_stats(&mut snap);
    Ok(snap)
}

fn lenient_variable(v: &Value) -> Option<VariableNode> {
    let node_id = v.get("node_id")?.as_str()?.to_string();
    let canonical_name = v
        .get("canonical_name")
        .and_then(|x| x.as_str())
        .unwrap_or(&node_id)
        .to_string();
    let variable_type = match v.get("variable_type").and_then(|x| x.as_str()) {
        Some("composite") => VariableType::Composite,
        Some("intermediate") => VariableType::Intermediate,
        _ => VariableType::Atomic,
    };
    let domain = v
        .get("domain")
        .and_then(|x| x.as_array())
        .map(|arr| {
            arr.iter()
                .filter_map(|d| d.as_str().map(String::from))
                .collect()
        })
        .unwrap_or_default();
    let components = v
        .get("components")
        .and_then(|x| x.as_array())
        .map(|arr| {
            arr.iter()
                .filter_map(|d| d.as_str().map(String::from))
                .collect()
        })
        .unwrap_or_default();

    Some(VariableNode {
        node_id,
        node_type: "var".into(),
        canonical_name,
        aliases: vec![],
        symbol: v.get("symbol").and_then(|x| x.as_str()).map(String::from),
        variable_type,
        source_type: v.get("source_type").and_then(|x| x.as_str()).map(String::from),
        economic_type: v.get("economic_type").and_then(|x| x.as_str()).map(String::from),
        unit: v.get("unit").and_then(|x| x.as_str()).map(String::from),
        domain,
        sub_domain: v.get("sub_domain").and_then(|x| x.as_str()).map(String::from),
        definitions: vec![],
        precise_description: None,
        definition_short: None,
        formal_definition: None,
        how_obtained: v.get("how_obtained").and_then(|x| x.as_str()).map(String::from),
        conventions: vec![],
        data_sources: vec![],
        common_errors: vec![],
        valid_range: None,
        edge_range: None,
        invalid_conditions: vec![],
        boundary_behaviors: vec![],
        is_not: vec![],
        confusable_with: vec![],
        inherited_confusions: vec![],
        produced_by: vec![],
        components,
        decomposition_depth: v
            .get("decomposition_depth")
            .and_then(|x| x.as_u64())
            .map(|n| n as u32),
        fully_expanded_atomics: vec![],
        cycles: vec![],
        dimensional_chain: None,
        appears_in: vec![],
        model_memberships: vec![],
        value_distribution: None,
        typical_value: None,
        representative_value: None,
        observability_latency: None,
        regime_dependence: vec![],
        measurement_convention: None,
        teaching_value: None,
        presentation_guidance: None,
        stressor_affinity: vec![],
        category_assignments: vec![],
        difficulty_tier: v.get("difficulty_tier").and_then(|x| x.as_u64()).map(|n| n as u32),
        appears_in_count: None,
        consistency_degree: None,
        confusable_count: None,
        provenance: None,
    })
}

fn lenient_equation(v: &Value) -> Option<EquationNode> {
    let node_id = v.get("node_id")?.as_str()?.to_string();
    let func_name = v
        .get("func_name")
        .and_then(|x| x.as_str())
        .unwrap_or(&node_id)
        .to_string();
    let domain = v
        .get("domain")
        .and_then(|x| x.as_array())
        .map(|arr| {
            arr.iter()
                .filter_map(|d| d.as_str().map(String::from))
                .collect()
        })
        .unwrap_or_default();

    let input_variables: Vec<InputVariable> = v
        .get("input_variables")
        .and_then(|x| x.as_array())
        .map(|arr| {
            arr.iter()
                .filter_map(|iv| {
                    Some(InputVariable {
                        variable_id: iv.get("variable_id")?.as_str()?.to_string(),
                        param_name: iv
                            .get("param_name")
                            .and_then(|x| x.as_str())
                            .unwrap_or("")
                            .to_string(),
                        param_key: iv.get("param_key").and_then(|x| x.as_str()).map(String::from),
                        role: iv.get("role").and_then(|x| x.as_str()).map(String::from),
                        how_used: iv.get("how_used").and_then(|x| x.as_str()).map(String::from),
                    })
                })
                .collect()
        })
        .unwrap_or_default();

    let output_variable = v.get("output_variable").and_then(|ov| {
        let variable_id = ov.get("variable_id")?.as_str()?.to_string();
        Some(OutputVariable {
            variable_id,
            description: ov.get("description").and_then(|x| x.as_str()).map(String::from),
        })
    });

    let feeds_in_from = str_array(v.get("feeds_in_from"));
    let feeds_out_to = str_array(v.get("feeds_out_to"));

    Some(EquationNode {
        node_id,
        node_type: "eq".into(),
        func_name,
        human_name: v.get("human_name").and_then(|x| x.as_str()).map(String::from),
        domain,
        sub_domain: v.get("sub_domain").and_then(|x| x.as_str()).map(String::from),
        model_memberships: vec![],
        definitions: vec![],
        description: None,
        formal_definition: None,
        function_context: None,
        use_case: None,
        common_errors: vec![],
        exception_cases: vec![],
        review_status: v.get("review_status").and_then(|x| x.as_str()).map(String::from),
        formula: v.get("formula").and_then(|x| x.as_str()).map(String::from),
        return_description: v
            .get("return_description")
            .and_then(|x| x.as_str())
            .map(String::from),
        input_variables,
        output_variable,
        feeds_in_from,
        feeds_out_to,
        reasoning_trace: vec![],
        implementations: None,
        cross_validation: None,
        edge_cases: vec![],
        overlays: vec![],
        implicit_constraints: vec![],
        branch_conditions: vec![],
        canonical_scenarios: vec![],
        input_generation_strategy: None,
        composability_with: vec![],
        failure_modes: vec![],
        pedagogical_prerequisites: vec![],
        provenance_chain: None,
        dual_formulation: None,
        dimensional_chain: None,
        dimensional_chain_status: None,
        teaching_value: None,
        orbit: None,
        d_c_score: None,
        scc_id: None,
        is_cyclic: None,
        in_degree: None,
        out_degree: None,
        difficulty_tier: v.get("difficulty_tier").and_then(|x| x.as_u64()).map(|n| n as u32),
        algorithm_scores: None,
        category_assignments: vec![],
        scenario_archetypes: vec![],
        stressor_targets: vec![],
        source_file: v.get("source_file").and_then(|x| x.as_str()).map(String::from),
        start_line: v.get("start_line").and_then(|x| x.as_u64()).map(|n| n as u32),
        extraction_method: v
            .get("extraction_method")
            .and_then(|x| x.as_str())
            .map(String::from),
        enrichment_passes: vec![],
        last_validated: v
            .get("last_validated")
            .and_then(|x| x.as_str())
            .map(String::from),
        provenance: None,
    })
}

fn lenient_domain(v: &Value) -> Option<DomainNode> {
    let node_id = v.get("node_id")?.as_str()?.to_string();
    let name = v
        .get("name")
        .and_then(|x| x.as_str())
        .unwrap_or(&node_id)
        .to_string();
    Some(DomainNode {
        node_id,
        node_type: "dom".into(),
        name,
        aliases: vec![],
        definition: None,
        scope: None,
        parent_domain: v.get("parent_domain").and_then(|x| x.as_str()).map(String::from),
        child_domains: str_array(v.get("child_domains")),
        sub_domains: vec![],
        equations: str_array(v.get("equations")),
        variables: str_array(v.get("variables")),
        models: str_array(v.get("models")),
        conventions: vec![],
        document_schemas: vec![],
        regulatory_rules: vec![],
        overlaps_with: vec![],
        equation_count: None,
        variable_count: None,
        model_count: None,
        provenance: None,
    })
}

fn str_array(v: Option<&Value>) -> Vec<String> {
    v.and_then(|x| x.as_array())
        .map(|arr| {
            arr.iter()
                .filter_map(|d| d.as_str().map(String::from))
                .collect()
        })
        .unwrap_or_default()
}

/// Derive edges purely from node fields. Called only when the source did not
/// supply an explicit edges array.
fn derive_edges(snap: &Snapshot) -> Vec<Edge> {
    let mut out: Vec<Edge> = Vec::new();
    let mut counter: u64 = 0;
    let mut next_id = |prefix: &str| {
        counter += 1;
        format!("{}:{}", prefix, counter)
    };

    // Known node id set — used to suppress dangling edges.
    let mut known: BTreeSet<&str> = BTreeSet::new();
    for v in &snap.variables {
        known.insert(&v.node_id);
    }
    for e in &snap.equations {
        known.insert(&e.node_id);
    }
    for d in &snap.domains {
        known.insert(&d.node_id);
    }
    for m in &snap.models {
        known.insert(&m.node_id);
    }
    for mc in &snap.model_clusters {
        known.insert(&mc.node_id);
    }

    // Variables → BELONGS_TO_DOMAIN, DECOMPOSES_INTO
    for var in &snap.variables {
        for dom in &var.domain {
            if known.contains(dom.as_str()) {
                out.push(Edge {
                    edge_id: next_id("be"),
                    edge_type: EdgeType::BelongsToDomain,
                    from: var.node_id.clone(),
                    to: dom.clone(),
                    metadata: None,
                });
            }
        }
        for comp in &var.components {
            out.push(Edge {
                edge_id: next_id("de"),
                edge_type: EdgeType::DecomposesInto,
                from: var.node_id.clone(),
                to: comp.clone(),
                metadata: None,
            });
        }
    }

    // Equations → BELONGS_TO_DOMAIN, INPUT_TO, OUTPUT_OF, FEEDS_INTO
    for eq in &snap.equations {
        for dom in &eq.domain {
            if known.contains(dom.as_str()) {
                out.push(Edge {
                    edge_id: next_id("be"),
                    edge_type: EdgeType::BelongsToDomain,
                    from: eq.node_id.clone(),
                    to: dom.clone(),
                    metadata: None,
                });
            }
        }
        for iv in &eq.input_variables {
            out.push(Edge {
                edge_id: next_id("it"),
                edge_type: EdgeType::InputTo,
                from: iv.variable_id.clone(),
                to: eq.node_id.clone(),
                metadata: None,
            });
        }
        if let Some(ov) = &eq.output_variable {
            out.push(Edge {
                edge_id: next_id("oo"),
                edge_type: EdgeType::OutputOf,
                from: eq.node_id.clone(),
                to: ov.variable_id.clone(),
                metadata: None,
            });
        }
        for fi in &eq.feeds_in_from {
            out.push(Edge {
                edge_id: next_id("fi"),
                edge_type: EdgeType::FeedsInto,
                from: fi.clone(),
                to: eq.node_id.clone(),
                metadata: None,
            });
        }
        for fo in &eq.feeds_out_to {
            out.push(Edge {
                edge_id: next_id("fi"),
                edge_type: EdgeType::FeedsInto,
                from: eq.node_id.clone(),
                to: fo.clone(),
                metadata: None,
            });
        }
    }

    out
}

fn recount_stats(snap: &mut Snapshot) {
    let s = &mut snap.stats;
    s.variable_count = snap.variables.len() as u32;
    s.equation_count = snap.equations.len() as u32;
    s.model_count = snap.models.len() as u32;
    s.model_cluster_count = snap.model_clusters.len() as u32;
    s.domain_count = snap.domains.len() as u32;
    s.edge_count = snap.edges.len() as u32;

    let mut atomic = 0u32;
    let mut composite = 0u32;
    let mut max_depth = 0u32;
    let mut verified_vars = 0u32;
    for v in &snap.variables {
        match v.variable_type {
            VariableType::Atomic => atomic += 1,
            VariableType::Composite | VariableType::Intermediate => composite += 1,
        }
        if let Some(d) = v.decomposition_depth {
            if d > max_depth {
                max_depth = d;
            }
        }
        if v.definitions.iter().any(|d| {
            d.citation
                .as_ref()
                .map(|c| c.retrieval_status == RetrievalStatus::Verified)
                .unwrap_or(false)
        }) {
            verified_vars += 1;
        }
    }
    s.atomic_variables = atomic;
    s.composite_variables = composite;
    if max_depth > s.max_decomposition_depth {
        s.max_decomposition_depth = max_depth;
    }
    s.variables_with_verified_definitions = verified_vars;

    let mut verified_eqs = 0u32;
    let mut eqs_with_scenarios = 0u32;
    for e in &snap.equations {
        if e.definitions.iter().any(|d| {
            d.citation
                .as_ref()
                .map(|c| c.retrieval_status == RetrievalStatus::Verified)
                .unwrap_or(false)
        }) {
            verified_eqs += 1;
        }
        if !e.canonical_scenarios.is_empty() {
            eqs_with_scenarios += 1;
        }
    }
    s.equations_with_verified_definitions = verified_eqs;
    s.equations_with_canonical_scenarios = eqs_with_scenarios;
}
