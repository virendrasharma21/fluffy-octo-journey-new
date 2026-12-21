//! Deterministic regulatory text extraction.
//!
//! Reads raw HTML or plain-text from regulatory sources (eCFR, EUR-Lex,
//! legislation.gov.uk) and outputs structured JSON with:
//! - Article/section boundaries
//! - Defined terms with verbatim definitions
//! - Numeric thresholds with units, comparators, and source provisions
//! - Citation cross-references
//!
//! No LLM calls — same input always produces same output.
//!
//! Usage:
//!     reg_text_extract --input data/regulatory/sources/us-12cfr217.txt \
//!                      --source ecfr \
//!                      --output data/regulatory/extractions/us-12cfr217.json

use std::collections::BTreeMap;
use std::fs;
use std::path::PathBuf;

use serde::{Deserialize, Serialize};

/// A regulatory article or section boundary found in the source text.
#[derive(Debug, Serialize, Deserialize)]
struct ArticleBoundary {
    /// Section identifier (e.g., "217.10", "Art. 92(1)")
    section_id: String,
    /// Human-readable title
    title: String,
    /// Byte offset range in the source text
    start_offset: usize,
    end_offset: usize,
    /// Extracted text content
    text: String,
}

/// A defined term found in the statutory text.
#[derive(Debug, Serialize, Deserialize)]
struct DefinedTerm {
    term: String,
    /// Verbatim definition from the source
    definition: String,
    /// Which section defines this term
    source_section: String,
}

/// A numeric threshold extracted from regulatory text.
#[derive(Debug, Serialize, Deserialize)]
struct Threshold {
    name: String,
    /// The numeric value as a string to preserve precision
    value: String,
    unit: String,
    /// ">=", "<=", ">", "<", "=="
    comparator: String,
    source_provision: String,
}

/// A cross-reference citation to another regulation.
#[derive(Debug, Serialize, Deserialize)]
struct CrossReference {
    /// What the source text says (e.g., "Article 92(1) of Regulation (EU) No 575/2013")
    citation_text: String,
    /// Normalized reference (e.g., "CRR Art. 92(1)")
    normalized_ref: String,
    /// Section where this reference appears
    found_in_section: String,
}

/// Top-level extraction output.
#[derive(Debug, Serialize, Deserialize)]
struct ExtractionResult {
    rule_id: String,
    source_type: String,
    source_path: String,
    extracted_at: String,
    articles: Vec<ArticleBoundary>,
    defined_terms: Vec<DefinedTerm>,
    thresholds: Vec<Threshold>,
    cross_references: Vec<CrossReference>,
    stats: BTreeMap<String, usize>,
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut input_path = PathBuf::new();
    let mut output_path = PathBuf::new();
    let mut source_type = String::from("unknown");
    let mut rule_id = String::new();

    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--input" => { i += 1; input_path = PathBuf::from(&args[i]); }
            "--output" => { i += 1; output_path = PathBuf::from(&args[i]); }
            "--source" => { i += 1; source_type = args[i].clone(); }
            "--rule-id" => { i += 1; rule_id = args[i].clone(); }
            "--help" | "-h" => {
                eprintln!("Usage: reg_text_extract --input FILE --source ecfr|eurlex|legislation_uk --output FILE [--rule-id ID]");
                std::process::exit(0);
            }
            other => {
                eprintln!("Unknown argument: {other}");
                std::process::exit(1);
            }
        }
        i += 1;
    }

    if input_path.as_os_str().is_empty() || output_path.as_os_str().is_empty() {
        eprintln!("Error: --input and --output are required");
        std::process::exit(1);
    }

    if rule_id.is_empty() {
        rule_id = input_path
            .file_stem()
            .map(|s| s.to_string_lossy().to_string())
            .unwrap_or_else(|| "unknown".into());
    }

    let raw_text = match fs::read_to_string(&input_path) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("Error reading {}: {e}", input_path.display());
            std::process::exit(1);
        }
    };

    let result = extract(&rule_id, &source_type, &input_path, &raw_text);

    let json = serde_json::to_string_pretty(&result).expect("serialize");
    if let Some(parent) = output_path.parent() {
        fs::create_dir_all(parent).ok();
    }
    fs::write(&output_path, &json).unwrap_or_else(|e| {
        eprintln!("Error writing {}: {e}", output_path.display());
        std::process::exit(1);
    });

    eprintln!(
        "reg_text_extract: {} articles, {} terms, {} thresholds, {} xrefs → {}",
        result.articles.len(),
        result.defined_terms.len(),
        result.thresholds.len(),
        result.cross_references.len(),
        output_path.display(),
    );
}

/// Core extraction logic — deterministic, no LLM.
fn extract(
    rule_id: &str,
    source_type: &str,
    input_path: &std::path::Path,
    raw_text: &str,
) -> ExtractionResult {
    let articles = extract_article_boundaries(source_type, raw_text);
    let defined_terms = extract_defined_terms(raw_text);
    let thresholds = extract_thresholds(raw_text);
    let cross_references = extract_cross_references(raw_text);

    let mut stats = BTreeMap::new();
    stats.insert("total_chars".into(), raw_text.len());
    stats.insert("article_count".into(), articles.len());
    stats.insert("defined_term_count".into(), defined_terms.len());
    stats.insert("threshold_count".into(), thresholds.len());
    stats.insert("cross_reference_count".into(), cross_references.len());

    ExtractionResult {
        rule_id: rule_id.to_string(),
        source_type: source_type.to_string(),
        source_path: input_path.to_string_lossy().to_string(),
        extracted_at: chrono_now_utc(),
        articles,
        defined_terms,
        thresholds,
        cross_references,
        stats,
    }
}

/// Stub: extract article/section boundaries from regulatory text.
fn extract_article_boundaries(_source_type: &str, _text: &str) -> Vec<ArticleBoundary> {
    // TODO: source-specific parsers for eCFR XML structure, EUR-Lex article tags, UK legislation sections
    Vec::new()
}

/// Stub: extract defined terms ("means", "refers to", "shall be" patterns).
fn extract_defined_terms(_text: &str) -> Vec<DefinedTerm> {
    // TODO: regex for '"<term>" means ...' and similar statutory patterns
    Vec::new()
}

/// Stub: extract numeric thresholds with units and comparators.
fn extract_thresholds(_text: &str) -> Vec<Threshold> {
    // TODO: regex for percentage values, currency amounts, ratios with >= / <= context
    Vec::new()
}

/// Stub: extract cross-references to other regulations.
fn extract_cross_references(_text: &str) -> Vec<CrossReference> {
    // TODO: regex for "Article N of Regulation (EU) No XXX/YYYY" and CFR references
    Vec::new()
}

fn chrono_now_utc() -> String {
    // Avoid adding chrono dep; use a placeholder until needed
    "PLACEHOLDER_UTC_TIMESTAMP".to_string()
}
