//! Summarize `tracer_kb_variable_graph.json` (schema tracer_variable_graph_v1).
//!
//! Usage:
//!   variable_graph_summarize <path/to/tracer_kb_variable_graph.json>
//!
//! Prints meta + stats to stderr; exits 0 if `variables` and `edges` arrays exist.

#![forbid(unsafe_code)]

use serde_json::Value;
use std::env;
use std::fs;
use std::process;

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.len() != 1 {
        eprintln!("usage: variable_graph_summarize <tracer_kb_variable_graph.json>");
        process::exit(2);
    }
    let raw = fs::read_to_string(&args[0]).unwrap_or_else(|e| {
        eprintln!("read: {e}");
        process::exit(1);
    });
    let v: Value = serde_json::from_str(&raw).unwrap_or_else(|e| {
        eprintln!("json: {e}");
        process::exit(1);
    });

    let meta = v.get("meta").cloned().unwrap_or(Value::Null);
    let stats = v.get("stats").cloned().unwrap_or(Value::Null);
    let n_vars = v
        .get("variables")
        .and_then(|x| x.as_array())
        .map(|a| a.len())
        .unwrap_or(0);
    let n_edges = v
        .get("edges")
        .and_then(|x| x.as_array())
        .map(|a| a.len())
        .unwrap_or(0);

    eprintln!(
        "meta:\n{}",
        serde_json::to_string_pretty(&meta).unwrap_or_default()
    );
    eprintln!(
        "stats:\n{}",
        serde_json::to_string_pretty(&stats).unwrap_or_default()
    );
    eprintln!("variables array length: {n_vars}");
    eprintln!("edges array length: {n_edges}");

    if n_vars == 0 || n_edges == 0 {
        eprintln!("warning: missing or empty variables/edges");
        process::exit(1);
    }
}
