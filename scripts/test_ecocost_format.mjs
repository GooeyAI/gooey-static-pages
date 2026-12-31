// The slider formats EcoCost figures as the pages were built: node --test scripts/test_ecocost_format.mjs.
// test_calculations.py runs the same cases against scripts/build_model_ecocost.py.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8");
const context = vm.createContext({});
vm.runInContext(read("../language/assets/ecocost-format.js"), context);
// the cases use the Python names
const NAMES = {
  amount: "amount",
  span: "span",
  duration: "duration",
  duration_span: "durationSpan",
};

test("shared cases", () => {
  const cases = JSON.parse(read("testdata/ecocost_format.json"));
  assert.ok(cases.length, "testdata/ecocost_format.json has no cases");
  for (const { fn, args, expected } of cases) {
    const format = vm.runInContext(NAMES[fn], context);
    assert.equal(format(...args), expected, `${fn}(${args.join(", ")})`);
  }
});
