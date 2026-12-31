#!/usr/bin/env python3
"""Compute the /models/<model>/ecocost/ pages ("Claude Sonnet 5 EcoCost: carbon, energy and water per turn").

ecocost_parts() gives what each page shows; scripts/prepare_pages.py writes it to
src/data/prepared/model-ecocost/<model>.json, and src/pages/models/[model]/ecocost/index.astro renders it, one component
per section (src/components/language/model-ecocost/). The layout follows the Figma frame "Model page" (file "Language
pages", node 1312:3233). One page exists for every model in language/_src/models.json that has EcoCost data.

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

A section without data is left out or says so: no "aa" means no Intelligence, Speed or Price tiles; a model with no
language results says "Not tested yet" under its language scores; a place without a price shows none.
"""

from __future__ import annotations

import json
import math
import pathlib
import re
import sys
from urllib.parse import quote_plus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as b  # noqa: E402
import build_model_pages as mp  # noqa: E402
import seo  # noqa: E402

ECO = json.loads((b.SRC / "models-ecocost.json").read_text(encoding="utf-8"))
TREE_G_PER_HOUR = 21000 / 8760   # a mature tree takes up about 21 kg of CO2 a year
LED_W = 10
LEADERBOARD = "../language-evaluation/"   # the cross-language leaderboard

# Grid sources: ecocost's mix keys, in the legend's order, with their names and colours.
MIX = [("gas", "Natural gas", "#d9a441"), ("nuclear", "Nuclear", "#7b61ff"), ("coal", "Coal", "#5c5f66"),
       ("wind", "Wind", "#4dbf91"), ("solar", "Solar", "#f0c75e"), ("hydro", "Hydro", "#4a8fe0"),
       ("biomass", "Biomass", "#8db45a"), ("oil", "Oil", "#9b8f7f"), ("other", "Other", "#c8cacf")]
MIX_NAME = {k: n for k, n, _ in MIX}

# ecocost's region country -> the round flag drawn by src/components/language/Flag.astro (others get its globe)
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


# ---------------------------------------------------------------------------------------------------------
# formatting (language/assets/ecocost-format.js formats the same way when the slider moves)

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
        return f"{max(1, math.floor(hours * 60 + 0.5))} min"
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


# ---------------------------------------------------------------------------------------------------------
# page

def flag(place: dict) -> str:
    return FLAG_FOR.get(place["country"], "Global")


def mix_parts(mix: dict) -> list[dict]:
    """The grid mix bar's segments, in the legend's order; a source under 0.5% is left out."""
    return [{"name": name, "color": color, "flex": f"{mix[k]:.3f}", "percent": f"{mix[k]:.0%}"}
            for k, name, color in MIX if mix.get(k, 0) >= 0.005]


def led_by(mix: dict) -> str:
    top = sorted(((v, k) for k, v in mix.items() if k in MIX_NAME), reverse=True)[:2]
    names = [MIX_NAME[k].lower() for _, k in top]
    return f"led by {names[0]} and {names[1]}" if len(names) > 1 else f"led by {names[0]}"


def reason_text(place: dict, proxy: bool) -> str:
    c = place["confidence"]
    reasons = (["proxy"] if proxy else []) + [r for r in c["reasons"] if r in REASONS]
    level = c["level"]
    head = f"{level.capitalize()}: the likely range spans a factor of {c['range_ratio']:.1f}"
    if not reasons or level == "high":
        return head + "."
    return f"{head}, mainly because {REASONS[reasons[0]]}."


def models() -> list[str]:
    """The models with an EcoCost page."""
    return [m for m, meta in mp.MODELS.items() if meta.get("ecocost") and ECO["models"].get(m)]


def ecocost_parts(model: str) -> dict:
    """What /models/<model>/ecocost/ shows (src/pages/models/[model]/ecocost/index.astro): figures several sections share,
    then one entry per section in page order. Totals are for 1,000 conversation turns. Numbers are formatted here, and so
    are the words a value picks ("led by wind and coal"), so that logic isn't written twice; the sentences around them
    are in the section components (src/components/language/model-ecocost/)."""
    data, method, turn = ECO["models"][model], ECO["method_version"], ECO["turn"]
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
    first = places[0]
    p0 = min(places, key=lambda p: p["carbon_g"]["value"])
    p1 = max(places, key=lambda p: p["carbon_g"]["value"])
    likely = lambda p, sep=" to ": span(p["carbon_g"]["min"] * per, p["carbon_g"]["max"] * per, "carbon", sep)

    # ---- figures several sections share
    c_range = span(min(carbon), max(carbon), "carbon", " to ")
    e_text = amt(energy[0], "energy") if same_energy else span(min(energy), max(energy), "energy", " to ")
    w_range = span(min(water), max(water), "water", " to ")
    led = f"{duration_span(min(energy) / LED_W, max(energy) / LED_W)} of a {LED_W} W LED bulb"
    cis = [p["grid"]["ci"]["value"] for p in places]
    totals = {"carbon": c_range, "energy": e_text, "water": w_range, "led": led,
              "likely": None if many else likely(first)}
    grid = {"low": f"{min(cis):.0f}", "lowPlace": p0["label"], "high": f"{max(cis):.0f}", "highPlace": p1["label"]}
    confidence = {"level": max((p["confidence"]["level"] for p in places), key=["high", "medium", "low"].index),
                  "reason": reason_text(p1, proxy)}

    # ---- languages this model was tested in (best chain per language, as on the language pages), best score first
    tested = []
    for slug, L in mp.languages().items():
        c = L["best"].get(model)
        if c:
            tested.append((slug, L, c))
    tested.sort(key=lambda t: (-t[2]["score"], t[1]["lang"]))
    flags = json.loads((b.SRC / "languages.json").read_text(encoding="utf-8")).get("flags", {})
    languages = [{"lang": L["lang"], "href": f"{mslug}/{slug}/", "flag": flags.get(L["lang"]), "score": c["score"],
                  "rank": mp.competition_rank([x["acc"] for x in L["ranked"]], c["acc"], False), "n": len(L["ranked"]),
                  "chain": b.chain_label(c), "time": f"{c['time']:.1f}"} for slug, L, c in tested]

    # "Build an agent with this": gooey.ai/new/ asked for a WhatsApp bot on this model's best chain in its best
    # language, as the language pages' Build buttons do, e.g. "Build Kikuyu WhatsApp bot with Gemini and Kikuyu Whisper v2"
    if tested:
        _, best_language, best_chain = tested[0]
        agent = b.new_url(best_language["lang"], best_chain)
    else:
        agent = "https://gooey.ai/new/?text=" + quote_plus(f"Build WhatsApp bot with {b.SHORT_MODEL.get(model, model)}")

    # ---- hero
    params = data.get("total_params_b")
    hero = {"logo": f"{mp.ASSET}kinyarwanda/{b.logo24(model)}.svg", "open": meta.get("open", data["open_weights"]),
            "params": (f"{params / 1000:g}T" if params >= 1000 else f"{params:g}B") if params else None,
            "where": None if many else in_region(first["region_label"])}

    # ---- tiles: Intelligence, Speed, Price (Artificial Analysis, only when models.json has them), Made in
    aa = meta.get("aa") or {}
    shown = [name for name, key in (("intelligence", "intelligence"), ("speed", "speed"), ("price", "price_out"))
             if aa.get(key) is not None]
    names = mp.and_join(shown) if shown else ""
    tiles = {"aaUrl": aa.get("url"),
             "intelligence": f"{aa['intelligence']:g}" if aa.get("intelligence") is not None else None,
             "speed": f"{aa['speed']:g}" if aa.get("speed") is not None else None,
             "priceOut": f"${aa['price_out']:.2f}" if aa.get("price_out") is not None else None,
             "priceIn": f"${aa['price_in']:.2f}" if aa.get("price_in") is not None else None,
             "madeIn": meta.get("made_in"),
             "fromAa": {"names": names[0].upper() + names[1:], "plural": len(shown) > 1} if shown else None}

    # ---- EcoCost
    power_plants = sum(p["water_pp_ml"] for p in places) >= sum(p["water_dc_ml"] for p in places)
    use = {"region": None if many else {"name": short_region(first["region_label"]), "flag": flag(first)},
           "carbon": span(min(carbon), max(carbon), "carbon"), "water": span(min(water), max(water), "water"),
           "energy": span(min(energy), max(energy), "energy"),
           "tree": duration_span(min(carbon) / TREE_G_PER_HOUR, max(carbon) / TREE_G_PER_HOUR),
           "waterMostly": "power plants" if power_plants else "data-centre cooling",
           "others": [{"model": m, "href": f"{mp.MODELS[m]['slug']}/ecocost/"} for m in models() if m != model]}

    # ---- where it runs
    runs_in = meta.get("runs_in") or []
    cards = []
    for i, p in enumerate(places):
        run = runs_in[i] if i < len(runs_in) else {}
        priced = run.get("price_in") is not None and run.get("price_out") is not None
        ci = p["grid"]["ci"]
        cards.append({"label": p["label"], "flag": flag(p), "lowest": many and p is p0,
                      "price": {"in": f"${run['price_in']:.2f}", "out": f"${run['price_out']:.2f}"} if priced else None,
                      "carbon": amt(p["carbon_g"]["value"] * per, "carbon"), "likely": likely(p),
                      "mix": mix_parts(p["grid"]["mix"]),
                      "grid": {"value": f"{ci['value']:.0f}", "low": f"{ci['min']:.0f}", "high": f"{ci['max']:.0f}",
                               "led": led_by(p["grid"]["mix"])},
                      "provider": p["provider_label"] if p["provider_named"] else None, "zdr": p["zdr"],
                      "buildUrl": run.get("build_url")})
    where = {"places": cards,
             "legend": [{"name": name, "color": color} for k, name, color in MIX
                        if any(p["grid"]["mix"].get(k, 0) >= 0.005 for p in places)],
             "gridSources": ", ".join(sorted({"EPA eGRID" if p["region"].startswith("US-") else "Ember 2025" for p in places}))}

    # ---- how we calculate: one turn, in the first place
    checked = data["provenance"].get("checked")
    dated = checked or data["provenance"].get("generated")
    stale_after = data["provenance"].get("stale_after")
    calculation = {
        "tokensIn": f"{turn['input'] // 1000}k", "tokensOut": turn["output"],
        "gpuSeconds": f"{first['compute_h100_s']['value']:.2g}", "fromModelSize": first["compute_method"] == "model_size",
        "energy": amt(first["energy_wh"]["value"], "energy"), "overhead": f"{first['serving_overhead']:g}",
        "pue": f"{first['pue']:g}", "carbon": span(min(carbon) / per, max(carbon) / per, "carbon", "–"),
        "water": span(min(water) / per, max(water) / per, "water", "–"),
        "provider": first["provider_label"] if first["provider_named"] else None,
        "inputs": [{"name": r["name"], "value": r["value"], "tier": r["tier"], "evidence": r["evidence"],
                    "source": r["source"], "sourceLabel": r["source_label"]} for r in data["inputs"]],
        "provenance": {"checked": bool(checked), "date": fmt_date(dated) if dated else None,
                       "draft": data["provenance"].get("status") == "draft",
                       "recheckBy": fmt_date(stale_after) if stale_after else None}}

    # ---- FAQ, answered from this page's own figures (text; escaped here, as Faq.astro inserts it as HTML)
    water_source = "at the power plants" if power_plants else "for cooling"
    faq = [
        (f"How much energy does {model} use?",
         f"About {e_text} of electricity per 1,000 conversation turns (one turn is {turn['input']:,} input and "
         f"{turn['output']} output tokens), measured at the data centre’s meter"
         f"{' and the same in every region' if many and same_energy else ''}. That is about {led}."),
        (f"What is the carbon footprint of {model}?",
         (f"About {c_range} CO₂e per 1,000 conversation turns, depending on where it runs: "
          f"{amt(p0['carbon_g']['value'] * per, 'carbon')} {in_region(p0['region_label'])} and "
          f"{amt(p1['carbon_g']['value'] * per, 'carbon')} {in_region(p1['region_label'])}."
          if many else
          f"About {c_range} CO₂e per 1,000 conversation turns when it runs {hero['where']}, "
          f"likely between {likely(first, ' and ')}.")),
        (f"How much water does {model} use?",
         f"About {w_range} per 1,000 conversation turns. That counts water for cooling the data centre and water used by the "
         f"power plants that supply it, most of it {water_source}."),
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
        (f"How confident is this estimate for {model}?", confidence["reason"]),
    ]
    faq = [(mp.esc(q), mp.esc(a)) for q, a in faq]

    # ---- footer: this model in each language
    with_page = {slug for slug, _, _ in tested}
    footer = {**b.language_list(None, lambda s: f"{mslug}/{s}/" if s in with_page else None),
              "newLanguageUrl": None, "allHref": LEADERBOARD}

    # ---- search and sharing tags
    path = f"models/{mslug}/ecocost"
    title = seo.fit(f"{model} Carbon Footprint and Energy Use{seo.BRAND}", f"{model} Carbon Footprint{seo.BRAND}",
                    hi=seo.TITLE_MAX, what=f"{model} EcoCost title")
    c_text = span(min(carbon), max(carbon), "carbon", "–")
    where_text = hero["where"] or "by region"
    description = seo.fit(
        f"How much energy, water and CO₂e {model} uses: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where_text}, with sources.",
        f"How much energy, water and CO₂e {model} uses: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where_text}.",
        f"{model} energy use: about {e_text} and {c_text} CO₂e per 1,000 conversation turns, {where_text}.",
        f"How much energy, water and carbon {model} by {meta['maker']} uses: about {e_text} and {c_text} CO₂e per 1,000 "
        f"conversation turns, {where_text}, with every source.",
        lo=seo.DESC_MIN, hi=seo.DESC_MAX, what=f"{model} EcoCost description")
    card = {"eyebrow": f"EcoCost · {meta['maker']}", "title": model, "date": f"Method {method}",
            "stats": [["CO₂e", *amount_pair(min(carbon), max(carbon), "carbon"), "per 1,000 turns"],
                      ["Energy", *amount(energy[0] if same_energy else max(energy), "energy"), "per 1,000 turns"],
                      ["Water", *amount_pair(min(water), max(water), "water"), "per 1,000 turns"]],
            "visual": {"kind": "art", "src": "language/assets/models/ecocost.webp"}}
    image = seo.og_image(path, card, f"{model}: about {c_text} CO₂e and {e_text} per 1,000 conversation turns.")
    about = {"@type": "SoftwareApplication", "name": model, "applicationCategory": "Large language model",
             "author": {"@type": "Organization", "name": meta["maker"]}}
    graph = [seo.ORG, seo.webpage(path, title, description, image, ECO.get("fetched"), about=about),
             seo.breadcrumbs(path, [("Home", seo.SITE), ("EcoCost", seo.url("ecocost")), (model, None)]),
             *seo.faq_page(path, faq)]
    tags = seo.head(path=path, title=title, description=description, og_title=f"{model} carbon footprint and energy use",
                    image=image, graph=graph)

    return {
        "model": model, "modelSlug": mslug, "maker": meta["maker"], "methodVersion": method,
        "turn": f"{turn['input'] // 1000}k input and {turn['output']} output tokens",
        "manyPlaces": many, "sameEnergy": many and same_energy,
        "links": {"agent": agent, "api": mp.API, "leaderboard": LEADERBOARD},
        "seo": tags,
        "config": {"turn": turn, "places": [{"label": p["label"], "carbon": p["carbon_g"], "energy": p["energy_wh"],
                                             "water": p["water_ml"], "ci": p["grid"]["ci"]["value"]} for p in places]},
        "totals": totals, "grid": grid, "confidence": confidence,
        "hero": hero, "tiles": tiles, "use": use, "where": where, "calculation": calculation, "languages": languages,
        "faq": b.faq_list(faq, open_first=2), "footer": footer,
    }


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
