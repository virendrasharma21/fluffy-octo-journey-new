//! Conformance: shared JSON instance validates under the repo JSON Schema fixture.

use std::fs;
use std::path::PathBuf;

use serde_json::Value;
use tracer_iii::jsonschema;
use tracer_iii::serde_json;

fn fixture(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("fixtures/conformance")
        .join(name)
}

#[test]
fn pipeline_graph_instance_matches_schema() {
    let schema_raw = fs::read_to_string(fixture("pipeline_graph.schema.json")).expect("schema");
    let data_raw = fs::read_to_string(fixture("pipeline_graph.valid.json")).expect("data");
    let schema: Value = serde_json::from_str(&schema_raw).expect("schema json");
    let data: Value = serde_json::from_str(&data_raw).expect("data json");
    let compiled = jsonschema::validator_for(&schema).expect("compile");
    let errs: Vec<_> = compiled.iter_errors(&data).collect();
    assert!(errs.is_empty(), "{errs:?}");
}
