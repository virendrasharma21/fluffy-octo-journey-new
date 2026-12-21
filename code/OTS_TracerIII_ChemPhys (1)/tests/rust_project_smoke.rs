//! Integration smoke: crate links and serde/jsonschema wiring (no feature flags required).

use serde_json::json;
use tracer_iii::jsonschema;
use tracer_iii::serde_json;

#[test]
fn jsonschema_accepts_minimal_object() {
    let valid = json!({ "id": "n1", "kind": "probe" });
    let schema = serde_json::from_value(json!({
        "type": "object",
        "required": ["id", "kind"],
        "properties": {
            "id": { "type": "string" },
            "kind": { "type": "string" }
        }
    }))
    .expect("schema json");

    let compiled = jsonschema::validator_for(&schema).expect("compile schema");
    let errs: Vec<_> = compiled.iter_errors(&valid).collect();
    assert!(errs.is_empty(), "{errs:?}");
}
