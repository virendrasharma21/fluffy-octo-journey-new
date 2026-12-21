//! Tracer III Rust surface: serde JSON/YAML/**TOML**, optional **`data`** (Parquet, SQLite, FlatBuffers), **`fast-json`** (`simd-json`).

#![forbid(unsafe_code)]

pub mod similarity;

pub use jsonschema;
pub use serde;
pub use serde_json;
pub use serde_yml;
pub use toml;

#[cfg(feature = "data")]
pub use flatbuffers;

#[cfg(feature = "data")]
pub use parquet;

#[cfg(feature = "data")]
pub use rusqlite;

#[cfg(feature = "fast-json")]
pub use simd_json;

#[cfg(test)]
mod unit_tests {
    use super::serde_json;
    use super::toml;
    use serde::{Deserialize, Serialize};

    #[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
    struct Sample {
        id: u32,
        label: String,
    }

    #[test]
    fn json_roundtrip() {
        let v = Sample {
            id: 1,
            label: "tracer".into(),
        };
        let s = serde_json::to_string(&v).expect("to json");
        let back: Sample = serde_json::from_str(&s).expect("from json");
        assert_eq!(v, back);
    }

    #[test]
    fn toml_roundtrip() {
        let v = Sample {
            id: 2,
            label: "toml".into(),
        };
        let raw = toml::to_string(&v).expect("to toml");
        let back: Sample = toml::from_str(&raw).expect("from toml");
        assert_eq!(v, back);
    }
}
