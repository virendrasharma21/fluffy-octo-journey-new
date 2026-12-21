//! Performance baseline: serde_json serialize/deserialize (Criterion HTML report under `target/criterion`).

use criterion::{black_box, criterion_group, criterion_main, Criterion, Throughput};
use serde::{Deserialize, Serialize};

#[derive(Clone, Serialize, Deserialize)]
struct Payload {
    id: u64,
    tags: Vec<String>,
}

fn sample_payload() -> Payload {
    Payload {
        id: 42,
        tags: vec![
            "tracer".into(),
            "kb".into(),
            "roundtrip".into(),
        ],
    }
}

fn serde_roundtrip(c: &mut Criterion) {
    let p = sample_payload();
    let bytes = serde_json::to_vec(&p).expect("serialize");
    let len = bytes.len() as u64;
    let mut group = c.benchmark_group("serde_json");
    group.throughput(Throughput::Bytes(len));

    group.bench_function("serialize", |b| {
        b.iter(|| serde_json::to_vec(black_box(&p)).expect("serialize"))
    });

    group.bench_function("deserialize", |b| {
        b.iter(|| {
            let v: Payload = serde_json::from_slice(black_box(bytes.as_slice())).expect("deserialize");
            black_box(v)
        })
    });

    group.finish();
}

criterion_group!(benches, serde_roundtrip);
criterion_main!(benches);
