import assert from "node:assert/strict";
import test from "node:test";
import YAML from "yaml";

test("YAML stringify/parse roundtrip", () => {
  const doc = { tracer: ["iii"], n: 1 };
  const text = YAML.stringify(doc);
  const back = YAML.parse(text);
  assert.deepEqual(back, doc);
});
