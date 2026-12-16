#!/usr/bin/env python3
"""Build the /models/<model>/ecocost/ pages ("Claude Sonnet 5 EcoCost: carbon, energy and water per turn").

Called by scripts/build_language_pages.py through build_model_pages.pages() (run that one; it builds every generated
page). The layout follows the Figma frame "Model page" (file "Language pages", node 1312:3233). One page is written for
every model in language/_src/models.json that has EcoCost data, at models/<model-slug>/ecocost/index.html, beside the
model's models/<model-slug>/<language-slug>/ pages.

Inputs:

    language/_src/models.json          per model: slug, maker, kind, open, and for this page
                                         "ecocost":  the model's id in the ecocost package (required for a page)
                                         "runs_in":  where it runs, [{"label", "provider"?, "region"?, "zdr"?,
                                                     "price_in"?, "price_out"? (USD per 1M tokens), "build_url"?}]
                                         "made_in":  {"country", "place"} (the "Made in" tile)
                                         "aa":       Artificial Analysis figures, all optional:
                                                     {"intelligence", "speed" (tokens/s), "price_in", "price_out"
                                                      (USD per 1M tokens), "url"}
    language/_src/models-ecocost.json  EcoCost per place, the inputs behind it and their sources; written by
                                       scripts/fetch_model_ecocost.py (needs the ecocost package; the build does not)
    language/_src/model-ecocost.tmpl  the page skeleton
    language/assets/model-ecocost.{css,js}   layout and the EcoCost slider / region picker
    language/assets/models/            the leaf, drop and bolt pictures and the Run Cost dialog screenshot

A section without data is left out or says so: no "aa" means no Intelligence, Speed or Price tiles; a model with no
language results says "Not tested yet" under Language ability; a place without a price shows none.
"""

from __future__ import annotations

import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as b  # noqa: E402
import build_model_pages as mp  # noqa: E402
import seo  # noqa: E402

ROOT, SRC = b.ROOT, b.SRC
ECO_PATH = SRC / "models-ecocost.json"
ASSET = mp.ASSET            # "../language/assets/" (pages use <base href="/models/">)
esc = mp.esc
ICONS = mp.ICONS
API = mp.API
TREE_G_PER_HOUR = 21000 / 8760   # a mature tree takes up about 21 kg of CO2 a year
LED_W = 10
# Cross-language leaderboard: the /language/ index once it exists, the evaluation page until then.
LEADERBOARD = "../language/" if (ROOT / "language" / "_src" / "index.tmpl").exists() else "../language-evaluation/"

COMPARE = ('<svg width="16" height="16" viewBox="0 0 16 16.0016" fill="currentColor" aria-hidden="true">'   # Figma "Button · Compare" leading icon (node I1312:3253;164:50)
           '<path d="M5.97031 0.220312C6.26406 -0.0734375 6.73906 -0.0734375 7.02969 0.220312L8.77969 1.97031C9.07344 2.26406 9.07344 2.73906 8.77969 3.02969L7.02969 4.77969C6.73594 5.07344 6.26094 5.07344 5.97031 4.77969C5.67969 4.48594 5.67656 4.01094 5.97031 3.72031L6.43906 3.25156H4.99844C4.30781 3.25156 3.74844 3.81094 3.74844 4.50156V11.1172C4.76406 11.4359 5.49844 12.3828 5.49844 13.5016C5.49844 14.8828 4.37969 16.0016 2.99844 16.0016C1.61719 16.0016 0.498437 14.8828 0.498437 13.5016C0.498437 12.3828 1.23281 11.4359 2.24844 11.1172L2.25156 4.50156C2.25156 2.98281 3.48281 1.75156 5.00156 1.75156H6.44219L5.97344 1.28281C5.67969 0.989062 5.67969 0.514063 5.97344 0.223437L5.97031 0.220312ZM12.0016 2.50156C12.0016 2.76678 12.1069 3.02113 12.2945 3.20867C12.482 3.39621 12.7363 3.50156 13.0016 3.50156C13.2668 3.50156 13.5211 3.39621 13.7087 3.20867C13.8962 3.02113 14.0016 2.76678 14.0016 2.50156C14.0016 2.23635 13.8962 1.98199 13.7087 1.79446C13.5211 1.60692 13.2668 1.50156 13.0016 1.50156C12.7363 1.50156 12.482 1.60692 12.2945 1.79446C12.1069 1.98199 12.0016 2.23635 12.0016 2.50156ZM12.2516 4.88594C11.2359 4.56719 10.5016 3.62031 10.5016 2.50156C10.5016 1.12031 11.6203 0.00156249 13.0016 0.00156249C14.3828 0.00156249 15.5016 1.12031 15.5016 2.50156C15.5016 3.62031 14.7672 4.56719 13.7516 4.88594V11.5016C13.7516 13.0203 12.5203 14.2516 11.0016 14.2516H9.56094L10.0297 14.7203C10.3234 15.0141 10.3234 15.4891 10.0297 15.7797C9.73594 16.0703 9.26094 16.0734 8.97031 15.7797L7.22031 14.0297C6.92656 13.7359 6.92656 13.2609 7.22031 12.9703L8.97031 11.2203C9.26406 10.9266 9.73906 10.9266 10.0297 11.2203C10.3203 11.5141 10.3234 11.9891 10.0297 12.2797L9.56094 12.7484H11.0016C11.6922 12.7484 12.2516 12.1891 12.2516 11.4984V4.88281V4.88594ZM2.00156 13.5016C2.00156 13.7668 2.10692 14.0211 2.29446 14.2087C2.48199 14.3962 2.73635 14.5016 3.00156 14.5016C3.26678 14.5016 3.52113 14.3962 3.70867 14.2087C3.89621 14.0211 4.00156 13.7668 4.00156 13.5016C4.00156 13.2363 3.89621 12.982 3.70867 12.7945C3.52113 12.6069 3.26678 12.5016 3.00156 12.5016C2.73635 12.5016 2.48199 12.6069 2.29446 12.7945C2.10692 12.982 2.00156 13.2363 2.00156 13.5016Z"/></svg>')
TILE_ICONS = {
    "brain": '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 2.5a2 2 0 0 0-2 2v.2A2.2 2.2 0 0 0 2.5 7a2.2 2.2 0 0 0 .8 1.7A2.2 2.2 0 0 0 4.5 12 2 2 0 0 0 8 13V3.6A2 2 0 0 0 6 2.5zM10 2.5a2 2 0 0 1 2 2v.2A2.2 2.2 0 0 1 13.5 7a2.2 2.2 0 0 1-.8 1.7A2.2 2.2 0 0 1 11.5 12 2 2 0 0 1 8 13"/></svg>',
    "stopwatch": '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="9" r="5.25"/><path d="M8 9V6.5M6.5 1.75h3M12 4.5l1-1"/></svg>',
    "dollar": ICONS["coin"],
    "globe": ICONS["globe"],
}

# Grid sources: ecocost's mix keys, in the legend's order, with their names and colours.
MIX = [("gas", "Natural gas", "#d9a441"), ("nuclear", "Nuclear", "#7b61ff"), ("coal", "Coal", "#5c5f66"),
       ("wind", "Wind", "#4dbf91"), ("solar", "Solar", "#f0c75e"), ("hydro", "Hydro", "#4a8fe0"),
       ("biomass", "Biomass", "#8db45a"), ("oil", "Oil", "#9b8f7f"), ("other", "Other", "#c8cacf")]
MIX_NAME = {k: n for k, n, _ in MIX}

# ecocost's region country -> the round flag drawn by build_model_pages (others get a globe)
FLAG_FOR = {"US": "US", "DE": "Germany", "FR": "France"}

# ecocost's confidence reasons, as the end of "Low because ..."
REASONS = {
    "proxy": "its energy is measured on a similar model (a proxy), not this one",
    "active_params_undisclosed": "its maker does not publish how many parameters are active",
    "active_params_assumed": "its active parameters are an estimate",
    "provider_inferred_from_model": "the provider is assumed from the maker",
    "region_assumed": "the data centre’s region is not published",
    "chips_assumed": "the chips it runs on are not published",
    "decode_utilization_assumed": "how hard the chips work is assumed",
    "serving_overhead_assumed": "the serving overhead is assumed",
    "pue_assumed": "the data centre’s efficiency (PUE) is assumed",
    "wue_assumed": "the data centre’s water use is assumed",
    "grid_intensity_assumed": "the grid’s carbon intensity is an estimate",
    "embodied_carbon_assumed": "the chips’ manufacturing footprint is assumed",
}


def eco() -> dict:
    return json.loads(ECO_PATH.read_text(encoding="utf-8")) if ECO_PATH.exists() else {"models": {}}


# ---------------------------------------------------------------------------------------------------------
# formatting (language/assets/model-ecocost.js formats the same way when the slider moves)

UNITS = {"carbon": [(1e-3, "mg"), (1, "g"), (1e3, "kg"), (1e6, "t")],
         "energy": [(1e-3, "mWh"), (1, "Wh"), (1e3, "kWh"), (1e6, "MWh")],
         "water": [(1, "mL"), (1e3, "L"), (1e6, "m³")]}


def number(v: float) -> str:
    """Half-up rounding, as JavaScript's Math.round does, so the slider never changes a number it did not move."""
    if v >= 10:
        return f"{math.floor(v + 0.5):,}"
    return f"{math.floor(v * 10 + 0.5) / 10:.1f}"


def amount(v: float, kind: str) -> tuple[str, str]:
    """(number, unit), in the largest unit that keeps the number at 1 or more."""
    units = UNITS[kind]
    factor, unit = units[0]
    for f, u in units:
        if v >= f * 0.9995:
            factor, unit = f, u
    return number(v / factor), unit


def amt(v: float, kind: str) -> str:
    n, u = amount(v, kind)
    return f"{n} {u}"


def span(lo: float, hi: float, kind: str, sep: str = " – ") -> str:
    """"17 g – 216 g", or one value when the two round the same."""
    a, b_ = amt(lo, kind), amt(hi, kind)
    return a if a == b_ else f"{a}{sep}{b_}"


def duration(hours: float) -> str:
    if hours < 1:
        return f"{max(1, round(hours * 60))} min"
    if hours < 48:
        return f"{number(hours)} hours" if hours >= 1.05 else "1 hour"
    if hours < 24 * 365:
        return f"{number(hours / 24)} days"
    return f"{number(hours / 24 / 365)} years"


def duration_span(lo: float, hi: float) -> str:
    a, z = duration(lo), duration(hi)
    if a == z:
        return a
    ua, uz = a.split(" ", 1)[1], z.split(" ", 1)[1]
    return f"{a.split(' ', 1)[0]} to {z}" if ua == uz else f"{a} to {z}"


def short_region(label: str) -> str:
    return re.sub(r"\s*\(.*\)$", "", label)


def in_region(label: str) -> str:
    """"in the United States", "in Germany"."""
    name = short_region(label)
    return ("in the " if name.startswith(("United ", "Netherlands")) else "in ") + name


def and_join(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


# ---------------------------------------------------------------------------------------------------------
# page pieces

def flag(place: dict) -> str:
    name = FLAG_FOR.get(place["country"])
    return mp.FLAGS[name] if name else mp.FLAGS["Global"]


def mix_bar(mix: dict) -> str:
    cells = "".join(f'<i style="flex:{mix[k]:.3f};background:{c}" title="{n} {mix[k]:.0%}"></i>'
                    for k, n, c in MIX if mix.get(k, 0) >= 0.005)
    return f'<span class="mo-mix" role="img" aria-label="{esc(mix_text(mix))}">{cells}</span>'


def mix_text(mix: dict) -> str:
    return ", ".join(f"{MIX_NAME[k]} {mix[k]:.0%}" for k, _, _ in MIX if mix.get(k, 0) >= 0.005)


def led_by(mix: dict) -> str:
    top = sorted(((v, k) for k, v in mix.items() if k in MIX_NAME), reverse=True)[:2]
    names = [MIX_NAME[k].lower() for _, k in top]
    return f"led by {names[0]} and {names[1]}" if len(names) > 1 else f"led by {names[0]}"


def confidence_badge(level: str) -> str:
    return f'<span class="mo-badge {esc(level)}">{ICONS["info"]}{level.capitalize()} confidence</span>'


def reason_text(place: dict, proxy: bool) -> str:
    c = place["confidence"]
    reasons = (["proxy"] if proxy else []) + [r for r in c["reasons"] if r in REASONS]
    level = c["level"]
    head = f"{level.capitalize()}: the likely range spans a factor of {c['range_ratio']:.1f}"
    if not reasons or level == "high":
        return head + "."
    return f"{head}, mainly because {REASONS[reasons[0]]}."


def render_ecocost_page(model: str, data: dict, method: str, turn: dict) -> str:
    meta = mp.MODELS[model]
    mslug = meta["slug"]
    places = data["places"]
    many = len(places) > 1
    per = 1000
    carbon = [p["carbon_g"]["value"] * per for p in places]
    energy = [p["energy_wh"]["value"] * per for p in places]
    water = [p["water_ml"]["value"] * per for p in places]
    same_energy = max(energy) - min(energy) < 1e-6 * max(energy)
    proxy = any(r["evidence"].startswith("Derived from a proxy") for r in data["inputs"])
    open_w = meta.get("open", data["open_weights"])
    p0 = min(places, key=lambda p: p["carbon_g"]["value"])
    p1 = max(places, key=lambda p: p["carbon_g"]["value"])
    level = max((p["confidence"]["level"] for p in places), key=["high", "medium", "low"].index)

    # ---- hero EcoCost card (1,000 turns)
    if many:
        big_lo, big_hi = amount(min(carbon), "carbon"), amount(max(carbon), "carbon")
        big = f'{big_lo[0]} {big_lo[1]} – {big_hi[0]} {big_hi[1]}'
        big_sub = "per 1,000 conversation turns, depending on where it runs"
    else:
        big = amt(carbon[0], "carbon")
        c = places[0]["carbon_g"]
        big_sub = f"per 1,000 conversation turns · likely {span(c['min'] * per, c['max'] * per, 'carbon', ' to ')}"
    num, unit = big.rsplit(" ", 1)
    e_text = amt(energy[0], "energy") if same_energy else span(min(energy), max(energy), "energy", " to ")
    led = duration_span(min(energy) / LED_W, max(energy) / LED_W)
    hero_card = f"""              <div class="mo-card-head"><span class="mo-card-title"><img src="{ASSET}models/picture-leaf.png" alt="" width="24" height="24" />EcoCost</span>{confidence_badge(level)}</div>
              <p class="mo-big"><b>{esc(num)} {esc(unit)}</b><small>CO₂e</small></p>
              <p class="mo-big-sub">{esc(big_sub)}</p>
              <ul class="mo-card-facts">
                <li><img src="{ASSET}models/picture-bolt.png" alt="" width="24" height="24" /><span><b>{esc(e_text)} of electricity</b><small>About {esc(led)} of a {LED_W} W LED bulb{', in any region' if many and same_energy else ''}</small></span></li>
                <li><img src="{ASSET}models/picture-drop.png" alt="" width="24" height="24" /><span><b>{esc(span(min(water), max(water), 'water', ' to '))} of water</b><small>Cooling plus the power plants that feed the data centre</small></span></li>
              </ul>
              <a class="mo-link" href="#method">How we calculate this ↓</a>"""

    # ---- meta line, lead
    params = data.get("total_params_b")
    meta_bits = [f'<img src="{ASSET}kinyarwanda/{b.logo24(model)}.svg" alt="" width="16" height="16" />{esc(meta["maker"])}',
                 "Open weights" if open_w else "Proprietary"]
    if params:
        meta_bits.append(f"{params / 1000:g}T parameters" if params >= 1000 else f"{params:g}B parameters")
    meta_line = "<span>·</span>".join(meta_bits)
    kind = "open-weights model" if open_w else "proprietary model"
    an = "An" if kind[0] in "aeiou" else "A"
    define = "EcoCost is Gooey.AI’s estimate of the carbon, energy and water an AI model uses. "
    if many:
        lead = (f"{define}{esc(model)} is {an.lower()} {kind} from {esc(meta['maker'])}: 1,000 conversation turns use about "
                f"{esc(e_text)} and emit {esc(span(min(carbon), max(carbon), 'carbon', ' to '))} of CO₂e, depending on where it runs.")
    else:
        lead = (f"{define}{esc(model)} is {an.lower()} {kind} from {esc(meta['maker'])}: 1,000 conversation turns use about "
                f"{esc(e_text)} and emit about {esc(amt(carbon[0], 'carbon'))} of CO₂e when it runs {esc(in_region(places[0]['region_label']))}.")

    # ---- languages this model was tested in (best chain per language, as on the language pages)
    langs = mp.languages()
    results = []
    for slug, L in langs.items():
        c = L["best"].get(model)
        if not c:
            continue
        rank = mp.competition_rank([x["acc"] for x in L["ranked"]], c["acc"], False)
        results.append({"slug": slug, "lang": L["lang"], "score": c["score"], "rank": rank, "n": len(L["ranked"]),
                        "time": c["time"], "chain": b.chain_label(c), "best": c, "updated": L["updated"]})
    results.sort(key=lambda r: (-r["score"], r["lang"]))
    # "Build an agent with this": gooey.ai/new/ asked for a WhatsApp bot on this model's best chain in its best
    # language, as the language pages' Build buttons do, e.g. "Build Kikuyu WhatsApp bot with Gemini and Kikuyu Whisper v2"
    if results:
        agent = b.new_url(results[0]["lang"], results[0]["best"])
    else:
        agent = "https://gooey.ai/new/?text=" + b.quote_plus(f"Build WhatsApp bot with {b.SHORT_MODEL.get(model, model)}")

    # ---- tiles: Intelligence, Speed, Price (Artificial Analysis, only when models.json has them), Made in
    aa = meta.get("aa") or {}
    aa_link = (f' · <a href="{esc(aa["url"])}" target="_blank" rel="noopener noreferrer" '
               f'title="Artificial Analysis" aria-label="Artificial Analysis (opens in a new tab)">AA ↗</a>'
               if aa.get("url") else "")
    tiles = []
    if aa.get("intelligence") is not None:
        tiles.append(("brain", "Intelligence", f"{aa['intelligence']:g}", f"AA index{aa_link}"))
    if aa.get("speed") is not None:
        tiles.append(("stopwatch", "Speed", f"{aa['speed']:g}", f"tokens/sec{aa_link}"))
    if aa.get("price_out") is not None:
        sub = f"per 1M out" + (f", ${aa['price_in']:.2f} in" if aa.get("price_in") is not None else "")
        tiles.append(("dollar", "Price", f"${aa['price_out']:.2f}", sub + aa_link))
    if meta.get("made_in"):
        tiles.append(("globe", "Made in", esc(meta["made_in"]["country"]), esc(meta["made_in"].get("place", ""))))
    tiles_html = ""
    if tiles:
        cells = "\n".join(f'            <div class="mo-tile"><span>{TILE_ICONS[i]}{n}</span><b>{v}</b><small>{s}</small></div>'
                          for i, n, v, s in tiles)
        tiles_html = f'          <div class="mo-tiles" style="--n:{len(tiles)}">\n{cells}\n          </div>'
        shown = [n.lower() for _, n, _, _ in tiles if n in ("Intelligence", "Speed", "Price")]
        if shown:   # name only the figures this page shows
            what = shown[0] if len(shown) == 1 else ", ".join(shown[:-1]) + " and " + shown[-1]
            tiles_html += (f'\n          <p class="mo-note">{what[0].upper() + what[1:]} {"is" if len(shown) == 1 else "are"} from '
                           'Artificial Analysis. EcoCost uses the sources in How we calculate EcoCost.</p>')

    # ---- EcoCost section
    turn_text = f"{turn['input'] // 1000}k input and {turn['output']} output tokens"
    if many:
        opts = "".join(f'<option value="{i}">{esc(p["label"])}</option>' for i, p in enumerate(places))
        region_control = (f'            <label class="mo-select"><span class="mo-in">in</span><span class="mo-select-box">{ICONS["globe"]}'
                          f'<select id="moRegion" aria-label="Where it runs"><option value="all">All {len(places)} regions</option>{opts}</select></span></label>')
        eco_pick = "Pick a region and move the slider to see it at your volume."
    else:
        region_control = (f'            <span class="mo-control-label"><span class="mo-in">in</span>{flag(places[0])}'
                          f'{esc(short_region(places[0]["region_label"]))}</span>')
        eco_pick = "Move the slider to see it at your volume."
    tree = duration_span(min(carbon) / TREE_G_PER_HOUR, max(carbon) / TREE_G_PER_HOUR)
    water_main = "power plants" if sum(p["water_pp_ml"] for p in places) >= sum(p["water_dc_ml"] for p in places) else "data-centre cooling"
    eco_tiles = f"""            <div class="mo-eco-tile" data-k="carbon"><img src="{ASSET}models/picture-leaf.png" alt="" width="56" height="56" loading="lazy" /><p class="mo-eco-v green"><b>{esc(span(min(carbon), max(carbon), 'carbon'))}</b><small>CO₂e</small></p><p class="mo-eco-eq">About {esc(tree)} of a tree’s CO₂ uptake</p><p class="mo-eco-sub">{'Depends on the region’s grid' if many else 'Likely ' + esc(span(places[0]['carbon_g']['min'] * per, places[0]['carbon_g']['max'] * per, 'carbon', ' to '))}</p></div>
            <div class="mo-eco-tile" data-k="water"><img src="{ASSET}models/picture-drop.png" alt="" width="56" height="56" loading="lazy" /><p class="mo-eco-v"><b>{esc(span(min(water), max(water), 'water'))}</b><small>water</small></p><p class="mo-eco-eq">Estimated water footprint</p><p class="mo-eco-sub">Mostly {water_main}; hydro counts reservoir evaporation</p></div>
            <div class="mo-eco-tile" data-k="energy"><img src="{ASSET}models/picture-bolt.png" alt="" width="56" height="56" loading="lazy" /><p class="mo-eco-v"><b>{esc(span(min(energy), max(energy), 'energy'))}</b><small>electricity</small></p><p class="mo-eco-eq">About {esc(led)} of a {LED_W} W LED bulb</p><p class="mo-eco-sub">{'At the meter, the same in every region' if many and same_energy else 'At the meter, data centre included'}</p></div>"""
    cis = [p["grid"]["ci"]["value"] for p in places]
    ci_text = (f"{min(cis):.0f} to {max(cis):.0f} g CO₂e per kWh" if many else f"{cis[0]:.0f} g CO₂e per kWh")
    formula = f"""            <div><small>Energy per 1,000 turns</small><b>{esc(e_text)}</b><span>The model’s part.{' Same in every region.' if many and same_energy else ''}</span></div>
            <i aria-hidden="true">×</i>
            <div><small>Grid carbon intensity</small><b>{esc(ci_text)}</b><span>The region’s part. See Where it runs.</span></div>
            <i aria-hidden="true">=</i>
            <div><small>EcoCost</small><b class="green">{esc(span(min(carbon), max(carbon), 'carbon', ' to '))} CO₂e</b><span>{esc(f'Lowest in {p0["label"]}, highest in {p1["label"]}.' if many else 'Per 1,000 turns, point estimate.')}</span></div>"""
    confidence = f'{confidence_badge(level)}<span>{esc(reason_text(p1, proxy))}</span>'

    # ---- where it runs
    cards = []
    for i, p in enumerate(places):
        price = ""
        rin = (meta.get("runs_in") or [{}])[i] if i < len(meta.get("runs_in") or [{}]) else {}
        if rin.get("price_in") is not None and rin.get("price_out") is not None:
            price = f'<p class="mo-price"><b>${rin["price_in"]:.2f} → ${rin["price_out"]:.2f}</b><small>/M</small></p>'
        lowest = '<span class="mo-chip">Lowest EcoCost</span>' if many and p is p0 else ""
        ci = p["grid"]["ci"]
        who = p["provider_label"] if p["provider_named"] else "Provider not named; US grid assumed"
        build = (f'<a class="mo-btn secondary wide" href="{esc(rin["build_url"])}">Build here</a>' if rin.get("build_url") else "")
        cards.append(f"""            <article class="mo-place">
              <div class="mo-place-head"><h3>{flag(p)}<span>{esc(p['label'])}</span></h3>{lowest}</div>
              {price}<p class="mo-place-co2">{ICONS['leaf']}<b>{esc(amt(p['carbon_g']['value'] * per, 'carbon'))} CO₂e per 1,000 turns</b><span class="mo-tip" tabindex="0" aria-label="Likely {esc(span(p['carbon_g']['min'] * per, p['carbon_g']['max'] * per, 'carbon', ' to '))}">{ICONS['info']}<span role="tooltip">Likely {esc(span(p['carbon_g']['min'] * per, p['carbon_g']['max'] * per, 'carbon', ' to '))}</span></span></p>
              {mix_bar(p['grid']['mix'])}
              <p class="mo-place-sub">{ci['value']:.0f} g CO₂e per kWh ({ci['min']:.0f}–{ci['max']:.0f}) · {led_by(p['grid']['mix'])}</p>
              <p class="mo-place-sub">{ICONS['server']}{esc(who)}</p>
              {f'<p class="mo-place-sub">{ICONS["shield"]}Zero data retention</p>' if p['zdr'] else ''}
              {build}
            </article>""")
    legend = "".join(f'<li><i style="background:{c}"></i>{n}</li>' for k, n, c in MIX
                     if any(p["grid"]["mix"].get(k, 0) >= 0.005 for p in places))
    has_price = any(r.get("price_in") is not None for r in meta.get("runs_in") or [])
    sources = sorted({"EPA eGRID" if p["region"].startswith("US-") else "Ember 2025" for p in places})
    places_note = ((("Prices are input → output per 1M tokens (M). ") if has_price else "")
                   + f"EcoCost is for 1,000 turns of {turn_text}. Grid intensity is location-based ({', '.join(sources)}).")

    # ---- how we calculate: one turn
    pmid = places[0]
    comp = pmid["compute_h100_s"]
    pipe = [
        ("Tokens", f"{turn['input'] // 1000}k in + {turn['output']} out", "one conversation turn", ""),
        ("H100-seconds", f"{comp['value']:.2g} s",
         "measured energy per output token, on a similar model" if pmid["compute_method"] != "model_size" else
         "2 FLOPs per active parameter per token, at assumed utilisation", ""),
        ("Energy at the meter", amt(pmid["energy_wh"]["value"], "energy"),
         f"× ~700 W × serving overhead {pmid['serving_overhead']:g} × PUE {pmid['pue']:g}", ""),
        ("Carbon", span(min(carbon) / per, max(carbon) / per, "carbon", "–") + " CO₂e",
         (f"× grid intensity, {min(cis):.0f} g ({p0['label']}) to {max(cis):.0f} g ({p1['label']}) per kWh" if many
          else f"× grid intensity, {cis[0]:.0f} g per kWh"), "green"),
        ("Water", span(min(water) / per, max(water) / per, "water", "–"), "data-centre cooling + power-plant water", "green"),
    ]
    pipeline = "\n".join(f'            <li><small>{k}</small><b class="{tone}">{esc(v)}</b><span>{esc(s)}</span></li>' for k, v, s, tone in pipe)
    pipeline_note = f"One turn of {esc(model)}{', run by ' + esc(pmid['provider_label']) if pmid['provider_named'] else ''}. The totals above are this × 1,000 turns."
    tone = {1: "t1", 2: "t2", 3: "t3"}
    inputs = "\n".join(
        f'                <tr><th scope="row">{esc(r["name"])}</th><td>{esc(r["value"])}</td>'
        f'<td><span class="mo-tier {tone[r["tier"]]}">{esc(r["evidence"])}</span></td>'
        f'<td><a href="{esc(r["source"])}" target="_blank" rel="noopener noreferrer">{esc(r["source_label"])} ↗</a></td></tr>'
        for r in data["inputs"])
    conf_this = f"This model: {reason_text(p1, proxy)}"
    pv = data["provenance"]
    when = pv.get("checked") or pv.get("generated")
    provenance = " · ".join(x for x in [
        f"{'Checked' if pv.get('checked') else 'Drafted'} {fmt_date(when)}" if when else "",
        "Draft" if pv.get("status") == "draft" else "Reviewed",
        f"Recheck by {fmt_date(pv['stale_after'])}" if pv.get("stale_after") else "",
        f"Method {method}"] if x)

    # ---- language ability
    lang_flags = json.loads((SRC / "languages.json").read_text()).get("flags", {})
    def lang_flag(lang: str) -> str:
        code = lang_flags.get(lang)
        return (f'<img class="mo-flag" src="{ASSET}flags/{code}.svg" alt="" width="32" height="32" />' if code
                else '<span class="mo-flag"></span>')
    if results:
        rows = "\n".join(
            f'              <li><a href="{mslug}/{r["slug"]}/">{lang_flag(r["lang"])}<span class="mo-lang">{esc(r["lang"])}</span>'
            f'<b>{r["score"]}<small>/100</small></b><span class="mo-rank">#{r["rank"]} of {r["n"]} models</span>'
            f'<span class="mo-chain">{esc(r["chain"])} · {r["time"]:.1f} s</span>{ICONS["chev"]}</a></li>' for r in results)
        n = len(results)
        ability = f"""            <div class="mo-ability-head">
              <div>
                <h2 id="lang-title">{esc(model)} language scores</h2>
                <p>Tested in {n} language{'s' * (n != 1)} of the Gooey Language Index. Each score is how well its best chain’s answers to spoken questions match an expert’s, out of 100.</p>
              </div>
              <a class="mo-btn secondary" href="{LEADERBOARD}" data-cta="model-ecocost-leaderboard">See the language leaderboard →</a>
            </div>
            <ul class="mo-lang-list">
{rows}
            </ul>"""
    else:
        ability = f"""            <div class="mo-ability-head">
              <div>
                <h2 id="lang-title">{esc(model)} language scores</h2>
                <p>Not tested yet. {esc(model)} joins the Gooey Language Index in a coming round. Results will show here for every language, not just one.</p>
              </div>
              <a class="mo-btn secondary" href="{LEADERBOARD}" data-cta="model-ecocost-leaderboard">See the language leaderboard →</a>
            </div>"""

    # ---- footer: this model in each language
    cfg_langs = json.loads((SRC / "languages.json").read_text())
    tested = {r["lang"]: r["slug"] for r in results}
    items = [b.language_pill(name, f"{mslug}/{tested[name]}/" if name in tested else None, cfg_langs, ASSET)
             for name in cfg_langs["languages"]]
    items.append(f'<li class="lang-all"><a href="{LEADERBOARD}">{cfg_langs["all"]}</a></li>')
    other = f'<ul class="language-list" aria-label="{esc(model)} in other languages">{"".join(items)}</ul>'

    best_lang = results[0]["lang"] if results else None
    subtitle = "Carbon footprint, energy and water use"

    # ---- the other models' EcoCost pages (links between the six pages)
    others = [(m, mm["slug"]) for m, mm in mp.MODELS.items() if m != model and mm.get("ecocost") and eco()["models"].get(m)]
    other_models = "".join(f'<a href="{s}/ecocost/">{esc(m)}</a>' for m, s in others)

    # ---- FAQ, answered from this page's own figures (FAQPage structured data is read back from it by seo.faq)
    turn_def = f"one turn is {turn['input']:,} input and {turn['output']} output tokens"
    c_range = span(min(carbon), max(carbon), "carbon", " to ")
    w_range = span(min(water), max(water), "water", " to ")
    faq = [
        (f"How much energy does {model} use?",
         f"About {e_text} of electricity per 1,000 conversation turns ({turn_def}), measured at the data centre’s meter"
         f"{' and the same in every region' if many and same_energy else ''}. That is about {led} of a {LED_W} W LED bulb."),
        (f"What is the carbon footprint of {model}?",
         (f"About {c_range} CO₂e per 1,000 conversation turns, depending on where it runs: "
          f"{amt(p0['carbon_g']['value'] * per, 'carbon')} {in_region(p0['region_label'])} and "
          f"{amt(p1['carbon_g']['value'] * per, 'carbon')} {in_region(p1['region_label'])}."
          if many else
          f"About {amt(carbon[0], 'carbon')} CO₂e per 1,000 conversation turns when it runs {in_region(places[0]['region_label'])}, "
          f"likely between {span(places[0]['carbon_g']['min'] * per, places[0]['carbon_g']['max'] * per, 'carbon', ' and ')}.")),
        (f"How much water does {model} use?",
         f"About {w_range} per 1,000 conversation turns. That counts water for cooling the data centre and water used by the "
         f"power plants that supply it{', most of it at the power plants' if water_main == 'power plants' else ', most of it for cooling'}."),
    ]
    if many and same_energy:
        lo_in, hi_in = in_region(p0["region_label"]), in_region(p1["region_label"])
        faq.append((f"Why is {model}’s carbon footprint lower {lo_in}?",
                    f"It uses the same energy everywhere; the grid is what changes. The grid {lo_in} emits about "
                    f"{p0['grid']['ci']['value']:.0f} g CO₂e per kWh, {led_by(p0['grid']['mix'])}, against "
                    f"{p1['grid']['ci']['value']:.0f} g {hi_in}, {led_by(p1['grid']['mix'])}."))
    faq += [
        ("How is EcoCost calculated?",
         "Tokens are turned into GPU time on an H100, then into electricity with the GPU’s power, serving overhead and the "
         "data centre’s PUE. Electricity times the local grid’s carbon intensity gives CO₂e, and its water use gives water. "
         f"The method (version {method}) is open source."),
        (f"How confident is this estimate for {model}?", reason_text(p1, proxy)),
    ]
    faq_items = "\n".join(f"            <details{' open' if i < 2 else ''}><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
                          for i, (q, a) in enumerate(faq))
    slots = {
        "header": b.HEADER_HTML.format(title=model).rstrip("\n"),
        "model": esc(model), "maker": esc(meta["maker"]), "hero_card": hero_card, "meta_line": meta_line,
        "subtitle": subtitle, "lead": lead, "agent": agent, "compare": LEADERBOARD, "icon_compare": COMPARE,
        "tiles": tiles_html, "eco_pick": eco_pick, "turn_text": esc(turn_text), "icon_info": ICONS["info"],
        "region_control": region_control, "eco_tiles": eco_tiles, "formula": formula, "confidence": confidence,
        "places": "\n".join(cards), "legend": legend, "places_note": esc(places_note),
        "pipeline": pipeline, "pipeline_note": pipeline_note, "inputs": inputs, "confidence_this": esc(conf_this),
        "provenance": esc(provenance), "ability": ability,
        "cta_text": (f"Start from {esc(model)}{f' (it scores highest in {esc(best_lang)})' if best_lang else ''}, then add your own tools, "
                     "data and a WhatsApp number. Free to start."),
        "api": API, "other_languages": other, "method": esc(method), "other_models": other_models, "faq_items": faq_items,
    }
    body = mp.fill((SRC / "model-ecocost.tmpl").read_text(), slots)

    # ---- SEO
    path = f"models/{mslug}/ecocost"
    title = seo.fit(f"{model} Carbon Footprint and Energy Use{seo.BRAND}", f"{model} Carbon Footprint{seo.BRAND}",
                    hi=seo.TITLE_MAX, what=f"{model} EcoCost title")
    c_text = span(min(carbon), max(carbon), "carbon", "–") if many else amt(carbon[0], "carbon")
    where = "by region" if many else in_region(places[0]["region_label"])
    description = seo.fit(
        f"How much energy, water and CO₂e {model} uses: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where}, with sources.",
        f"How much energy, water and CO₂e {model} uses: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where}.",
        f"{model} energy use: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where}.",
        f"How much energy, water and carbon {model} by {meta['maker']} uses: about {e_text} and {c_text} CO₂e per 1,000 "
        f"conversation turns, {where}, with every source.",
        lo=seo.DESC_MIN, hi=seo.DESC_MAX, what=f"{model} EcoCost description")
    card = {"eyebrow": f"EcoCost · {meta['maker']}", "title": model, "date": f"Method {method}",
            "stats": [["CO₂e", *amount_pair(min(carbon), max(carbon), "carbon"), "per 1,000 turns"],
                      ["Energy", *amount(energy[0] if same_energy else max(energy), "energy"), "per 1,000 turns"],
                      ["Water", *amount_pair(min(water), max(water), "water"), "per 1,000 turns"]],
            "visual": {"kind": "art", "src": "language/assets/models/ecocost.webp"}}
    image = seo.og_image(path, card, f"{model}: about {c_text} CO₂e and {e_text} per 1,000 conversation turns.")
    graph = [seo.ORG, seo.webpage(path, title, description, image, eco_date(), about={"@type": "SoftwareApplication",
             "name": model, "applicationCategory": "Large language model", "author": {"@type": "Organization", "name": meta["maker"]}}),
             seo.breadcrumbs(path, [("Home", seo.SITE), ("EcoCost", seo.url("ecocost")), (model, None)])] + seo.faq(path, body)
    tags = seo.head(path=path, title=title, description=description, og_title=f"{model} carbon footprint and energy use",
                    image=image, graph=graph)
    head = HEAD.format(seo=tags, header_css=b.HEADER_CSS)
    config = {"turn": turn, "places": [{"label": p["label"], "carbon": p["carbon_g"], "energy": p["energy_wh"],
                                        "water": p["water_ml"], "ci": p["grid"]["ci"]["value"]} for p in places]}
    return head + body.rstrip("\n") + "\n" + TAIL.format(config=json.dumps(config, ensure_ascii=False, separators=(", ", ": ")))


def amount_pair(lo: float, hi: float, kind: str) -> list[str]:
    """[value, unit] for a share-card stat: "17–216", "g" (or one value)."""
    a, z = amount(lo, kind), amount(hi, kind)
    if a == z:
        return list(a)
    return [f"{a[0]}–{z[0]}", z[1]] if a[1] == z[1] else [f"{a[0]} {a[1]}–{z[0]}", z[1]]


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_date(iso: str) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"


def eco_date() -> str | None:
    return eco().get("fetched")


HEAD = mp.HEAD.replace('    <link rel="stylesheet" href="../language/assets/language-model.css" />\n',
                       '    <link rel="stylesheet" href="../language/assets/model-ecocost.css" />\n').replace("<body>", '<body class="mo-page">')

TAIL = """
    <script>
      window.MODEL_ECOCOST = {config};
    </script>
    <script src="../language/assets/model-ecocost.js"></script>
    <script src="../language/assets/language-links.js"></script>
  </body>
</html>
"""


def pages() -> dict[pathlib.Path, str]:
    data = eco()
    out = {}
    for model, meta in mp.MODELS.items():
        d = data["models"].get(model)
        if not meta.get("ecocost") or not d:
            continue
        out[ROOT / "models" / meta["slug"] / "ecocost" / "index.html"] = render_ecocost_page(model, d, data["method_version"], data["turn"])
    return out
