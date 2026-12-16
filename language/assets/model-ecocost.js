// Interactions for the /models/<model>/ecocost/ pages (HTML from scripts/build_model_ecocost.py): the EcoCost
// section's conversation-turns slider (1 to 1M, log scale) and region picker rescale the three tiles and the formula.
// Figures are per turn in window.MODEL_ECOCOST and are formatted exactly as the build formats them.
const O = window.MODEL_ECOCOST;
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

// "EcoCost in Gooey" on narrow screens: the numbered points scroll sideways as cards, and the screenshot
// highlights the point in view. Each <li data-spot="left,top,width,height"> gives its area in % of the screenshot.
const steps = document.querySelector(".mo-steps");
const shot = document.querySelector(".mo-shot");
if (steps && shot && shot.querySelector(".mo-spot") && document.querySelector(".mo-dots")) {
  const items = [...steps.children];
  const img = shot.querySelector("img");
  const spot = shot.querySelector(".mo-spot");
  const dots = document.querySelector(".mo-dots");
  const narrow = window.matchMedia("(max-width: 960px)");
  dots.innerHTML = items.map(() => "<i></i>").join("");
  let active = -1;
  const show = (i) => {
    if (i === active && spot.style.width) return;
    active = i;
    items.forEach((li, k) => li.classList.toggle("is-active", k === i));
    [...dots.children].forEach((d, k) => d.classList.toggle("is-active", k === i));
    const [x, y, w, h] = items[i].dataset.spot.split(",").map(Number);
    const pad = 4;   // a little room around the area
    spot.dataset.n = i + 1;
    spot.style.left = img.offsetLeft + (img.offsetWidth * x) / 100 - pad + "px";
    spot.style.top = img.offsetTop + (img.offsetHeight * y) / 100 - pad + "px";
    spot.style.width = (img.offsetWidth * w) / 100 + 2 * pad + "px";
    spot.style.height = (img.offsetHeight * h) / 100 + 2 * pad + "px";
  };
  const inView = () => {
    const left = steps.getBoundingClientRect().left;
    let best = 0;
    items.forEach((li, k) => {
      if (Math.abs(li.getBoundingClientRect().left - left) < Math.abs(items[best].getBoundingClientRect().left - left)) best = k;
    });
    // at the end of the row the last cards can't reach the left edge: pick the last one there
    if (steps.scrollLeft + steps.clientWidth >= steps.scrollWidth - 2) best = items.length - 1;
    return best;
  };
  const sync = () => { if (narrow.matches) show(inView()); };
  let ticking = false;
  steps.addEventListener("scroll", () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => { ticking = false; sync(); });
  }, { passive: true });
  items.forEach((li, k) => li.addEventListener("click", () => {
    if (!narrow.matches) return;
    show(k);
    steps.scrollTo({ left: li.offsetLeft - items[0].offsetLeft, behavior: "smooth" });
  }));
  const reset = () => { spot.removeAttribute("style"); active = -1; sync(); };
  narrow.addEventListener("change", reset);
  window.addEventListener("resize", () => { if (narrow.matches) { active = -1; sync(); } });
  if (img.complete) sync(); else img.addEventListener("load", sync);
}

const header = document.getElementById("siteHeader");
const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 220);
window.addEventListener("scroll", onScroll, { passive: true });
onScroll();
