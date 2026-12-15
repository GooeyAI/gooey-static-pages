// Interactions for the /models/<model>/ overview pages (HTML from scripts/build_model_overview.py): the EcoCost
// section's conversation-turns slider (1 to 1M, log scale) and region picker rescale the three tiles and the formula.
// Figures are per turn in window.MODEL_OVERVIEW and are formatted exactly as the build formats them.
const O = window.MODEL_OVERVIEW;
const UNITS = {
  carbon: [[1e-3, "mg"], [1, "g"], [1e3, "kg"], [1e6, "t"]],
  energy: [[1e-3, "mWh"], [1, "Wh"], [1e3, "kWh"], [1e6, "MWh"]],
  water: [[1, "mL"], [1e3, "L"], [1e6, "m³"]],
};
const TREE_G_PER_HOUR = 21000 / 8760, LED_W = 10;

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

const range = document.getElementById("moTurns");
const out = document.getElementById("moTurnsOut");
const region = document.getElementById("moRegion");
const tile = k => document.querySelector(`.mo-eco-tile[data-k="${k}"]`);

function update() {
  const turns = Math.round(Math.pow(10, Number(range.value)));
  const shown = turns >= 1000 ? Number(turns.toPrecision(2)) : turns;
  range.style.setProperty("--fill", (Number(range.value) / 6) * 100 + "%");
  out.textContent = shown.toLocaleString("en-US");
  const pick = region && region.value !== "all" ? [O.places[Number(region.value)]] : O.places;
  const one = pick.length === 1;
  const vals = key => pick.map(p => p[key].value * shown);
  const c = vals("carbon"), e = vals("energy"), w = vals("water");
  const [cLo, cHi] = one ? [pick[0].carbon.value * shown, pick[0].carbon.value * shown] : [Math.min(...c), Math.max(...c)];
  const [eLo, eHi] = [Math.min(...e), Math.max(...e)], [wLo, wHi] = [Math.min(...w), Math.max(...w)];

  tile("carbon").querySelector("b").textContent = span(cLo, cHi, "carbon");
  tile("carbon").querySelector(".mo-eco-eq").textContent =
    "About " + durationSpan(cLo / TREE_G_PER_HOUR, cHi / TREE_G_PER_HOUR) + " of a tree’s CO₂ uptake";
  if (one) tile("carbon").querySelector(".mo-eco-sub").textContent =
    "Likely " + span(pick[0].carbon.min * shown, pick[0].carbon.max * shown, "carbon", " to ");
  else if (O.places.length > 1) tile("carbon").querySelector(".mo-eco-sub").textContent = "Depends on the region’s grid";
  tile("water").querySelector("b").textContent = span(wLo, wHi, "water");
  tile("energy").querySelector("b").textContent = span(eLo, eHi, "energy");
  tile("energy").querySelector(".mo-eco-eq").textContent =
    "About " + durationSpan(eLo / LED_W, eHi / LED_W) + " of a " + LED_W + " W LED bulb";

  const f = document.querySelectorAll(".mo-formula div");
  f[0].querySelector("small").textContent = "Energy per " + shown.toLocaleString("en-US") + " turn" + (shown === 1 ? "" : "s");
  f[0].querySelector("b").textContent = span(eLo, eHi, "energy", " to ");
  const cis = pick.map(p => p.ci);
  f[1].querySelector("b").textContent = (Math.min(...cis) === Math.max(...cis) ? Math.round(cis[0]) :
    Math.round(Math.min(...cis)) + " to " + Math.round(Math.max(...cis))) + " g CO₂e per kWh";
  f[2].querySelector("b").textContent = span(cLo, cHi, "carbon", " to ") + " CO₂e";
  const note = f[2].querySelector("span");
  note.dataset.all = note.dataset.all || note.textContent;
  note.textContent = one && O.places.length > 1 ? "In " + pick[0].label + "." : note.dataset.all;
}

if (range) {
  range.addEventListener("input", update);
  if (region) region.addEventListener("change", update);
  update();
}

const header = document.getElementById("siteHeader");
const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 220);
window.addEventListener("scroll", onScroll, { passive: true });
onScroll();
