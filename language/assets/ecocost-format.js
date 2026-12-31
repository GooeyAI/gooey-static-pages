// How the /models/<model>/ecocost/ pages write figures, for model-ecocost.js (load this first). The pages are built by
// scripts/build_model_ecocost.py and must read the same: both pass the cases in scripts/testdata/ecocost_format.json.
const UNITS = {
  carbon: [[1e-3, "mg"], [1, "g"], [1e3, "kg"], [1e6, "t"]],
  energy: [[1e-3, "mWh"], [1, "Wh"], [1e3, "kWh"], [1e6, "MWh"]],
  water: [[1, "mL"], [1e3, "L"], [1e6, "m³"]],
};
const num = v => (v >= 10 ? Math.round(v).toLocaleString("en-US") : (Math.round(v * 10) / 10).toFixed(1));
function amount(v, kind) {
  let [f, u] = UNITS[kind][0];
  for (const [ff, uu] of UNITS[kind]) if (v >= ff * 0.9995) [f, u] = [ff, uu];
  return num(v / f) + " " + u;
}
const span = (lo, hi, kind, sep = " – ") => {
  const a = amount(lo, kind), z = amount(hi, kind);
  return a === z ? a : a + sep + z;
};
function duration(h) {
  if (h < 1) return Math.max(1, Math.round(h * 60)) + " min";
  if (h < 48) return h >= 1.05 ? num(h) + " hours" : "1 hour";
  if (h < 24 * 365) return num(h / 24) + " days";
  return num(h / 24 / 365) + " years";
}
function durationSpan(lo, hi) {
  const a = duration(lo), z = duration(hi);
  if (a === z) return a;
  const [na, ua] = a.split(/ (.*)/), [, uz] = z.split(/ (.*)/);
  return ua === uz ? na + " to " + z : a + " to " + z;
}
