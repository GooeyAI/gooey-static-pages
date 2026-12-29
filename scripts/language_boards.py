"""The leaderboard layout of a language page (Figma "Language pages", frame 969:8213).

A language gets this layout when language/data/<code>/boards-<snapshot>.json exists. The page then opens with a
best-overall / best-sovereign card and shows four boards (speech recognition, how word error rate works, text models,
native audio) before the chains. Languages without that file keep the older sections.

build_language_pages.hub_parts() calls board_parts() here. As with every section, this computes and formats values;
the markup and the wording that doesn't depend on the results are in src/components/language/boards/, and the styles
in language/assets/language-boards.css. The content file's "boards" block holds the language's own text:

    intro           the lines under "<language> leaderboards"
    note            optional line under the chain charts
    review_pending  true while people are still checking the transcripts: the page then doesn't call its questions
                    linguist-reviewed or its transcripts human-reviewed
    wer_example     the worked example in "How WER and LLM-WER work" (see wer_card)

Every number is computed from the language's data. A board the evaluation did not run is left out, not sampled.
"""

from __future__ import annotations

import json
import re
from html import escape

import build_language_pages as build
from language_faq import pricing_pending

CALL_LIMIT = 10     # seconds: the median reply time a phone call needs, as on every other language page
PLOT_W, BASE_Y = 990, 199          # chart width and baseline in px (Figma "chart")
FIRST_X, PITCH, COL_W = 53.675, 43, 23.65
SPEECH_NAMES = {s: v["name"] for s, v in build.REGISTRY["speech"].items() if "name" in v}
SPEECH_MAKERS = {s: v["maker"] for s, v in build.REGISTRY["speech"].items() if "maker" in v}


def load(page: dict) -> dict | None:
    path = build.DATA / page["code"] / f"boards-{page['snapshot']}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def speech_logo(speech: str, big: bool = False) -> str:
    stem = build.SPEECH_FILES.get(speech, "icon-mic")
    if stem == "icon-mic":
        stem = "icon-mic-legend"
    return f"{stem}-24" if big and (build.LANG / "assets" / "kinyarwanda" / f"{stem}-24.svg").exists() else stem


def full(speech: str) -> str:
    """The speech model's own name ("ElevenLabs Scribe v3"); the data files use the short engine name."""
    return SPEECH_NAMES.get(speech, speech)


def full_chain(workflow: str) -> str:
    return " + ".join(full(x) for x in workflow.split(" + "))


def faq_rows(csv_rows: list) -> list:
    """The chains with the speech models' own names, for the FAQ answers."""
    return [[m, full(s), *rest] for m, s, *rest in csv_rows]


def named(who: dict) -> dict:
    """The sample cards' chain, with the speech model's own name."""
    return who | {"speech": who["speech"] and full(who["speech"])}


def one(x: float) -> str:
    return build.js_fixed(x, 1)


def self_hosted(speech: str) -> bool:
    """Whether the speech recognizer can run on your own servers. The page's "sovereign" flag is about the language
    model only when the content file lists every recognizer under sovereign_speech."""
    return speech in build.SOVEREIGN_SPEECH


def hosting(model: str, speech: str, sov: bool) -> tuple[str, str]:
    """Where a chain runs: a sentence for the hero card and a short form for the scatter chart's side panel."""
    vendor, lab = build.MAKERS[model], SPEECH_MAKERS.get(speech, speech)
    if sov and self_hosted(speech):
        return "Both steps can run on your own servers.", "Your own servers"
    if sov:
        owner = "its maker" if lab == speech else lab
        return f"{model} can run on your own servers; {full(speech)} runs in {owner}’s cloud.", f"Own servers + {lab}"
    if self_hosted(speech):
        return f"{model} runs in {vendor}’s cloud; {full(speech)} can run on your own servers.", f"{vendor} + own servers"
    return "Both steps run in their makers’ clouds.", f"{vendor} cloud" if vendor == lab else f"{vendor}, {lab} clouds"


def ordinal(n: int) -> str:
    words = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
    return words[n] if n < len(words) else f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# ------------------------------------------------------------------------------------------------ hero

def hero(page: dict, csv_rows: list, pricing: list, ecocost: list) -> dict:
    """The hero sentence and its two cards: the best chain overall, and the best one on an open-weight model."""
    lang = page["lang"]
    order = sorted(range(len(csv_rows)), key=lambda k: (-csv_rows[k][2], csv_rows[k][3]))
    top, sov = order[0], next(i for i in order if csv_rows[i][4])
    y, m, d = page["snapshot"].split("-")
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m) - 1]

    def card(i: int, key: str) -> dict:
        model, speech, acc, time, is_sov = csv_rows[i]
        return {"key": key, "model": model, "speech": full(speech), "logos": [build.logo24(model), speech_logo(speech, True)],
                "sovereign": is_sov, "score": round(acc * 100 + 1e-9), "time": f"{time:.1f}",
                "co2e": f"{ecocost[i]['value']:.1f}" if "value" in ecocost[i] else None,
                "cost": None if pricing_pending(page) else build.money(pricing[i]), "host": hosting(model, speech, is_sov)[0],
                "buildUrl": build.new_url(lang, {"model": model, "speech": speech}), "evalUrl": build.eval_url(page)}

    return {"date": f"{int(d)} {month} {y}", "sovereignIsTop": sov == top, "cards": [card(top, "overall"), card(sov, "sovereign")]}


# ---------------------------------------------------------------------------------------------- boards

def wer_card(page: dict) -> dict:
    """The worked example: a real recording and what one recognizer heard. The words that differ, the count and the
    percentages come from comparing the two texts the way the evaluation does (case and punctuation ignored). A difference
    marked "forgiven" is one the evaluation's judge accepted for this recording, so it counts for WER but not LLM-WER."""
    ex = page["boards"]["wer_example"]
    says, hears = ex["says"].split(), ex["hears"].split()
    bare = lambda w: re.sub(r"[^\w']", "", w).lower()
    if len(says) != len(hears):
        raise SystemExit(f"{page['slug']}: wer_example needs two texts with the same number of words")
    diff = [k for k in range(len(says)) if bare(says[k]) != bare(hears[k])]
    pairs = [(bare(says[k]), bare(hears[k])) for k in diff]
    if pairs != [(d["from"], d["to"]) for d in ex["differences"]]:
        raise SystemExit(f"{page['slug']}: wer_example differences are {pairs}, not the ones listed")

    def marked(words: list[str]) -> list[list[str]]:
        """Each word as [underlined part, the rest]: a word that differs is underlined, its punctuation isn't."""
        out = []
        for k, w in enumerate(words):
            m = re.match(r"[\w']+", w) if k in diff else None
            out.append([m.group(0), w[m.end():]] if m else ["", w])
        return out

    kept = sum(1 for d in ex["differences"] if not d.get("forgiven"))
    share = lambda n: f"{n} ({round(100 * n / len(says))}%)"
    return {"lang": ex["lang"], "says": marked(says), "hears": marked(hears), "english": ex["english"], "words": len(says),
            "differences": [{"from": d["from"], "to": d["to"], "note": d["note"], "forgiven": bool(d.get("forgiven"))}
                            for d in ex["differences"]],
            "wer": share(len(diff)), "llmWer": share(kept)}


def estimated(page: dict) -> list[str]:
    """The chains whose cost is an estimate, because their recorded charges are not in the data."""
    rows = json.loads((build.DATA / page["code"] / f"pricing-{page['snapshot']}.json").read_text(encoding="utf-8"))["workflows"]
    return [w["workflow"] for w in rows if w.get("cost_source") == "estimate"]


def cut(entries: list[dict], used: set) -> int | None:
    """How many rows the "Top N go into the chains below" line comes after, when the chains really use the top N."""
    n = len(used)
    return n if {e["name"] for e in entries[:n]} == used and n < len(entries) else None


def boards(page: dict, data: dict, csv_rows: list) -> dict:
    """The jump links and the four boards."""
    open_models = set(page["sovereign_models"])
    speech, text, native = data["speech"], data["text"], data["native_audio"]
    top_wer = max(s["wer"] for s in speech) * 1.12
    low = min(speech, key=lambda s: s["llm_wer"])
    row = lambda logo, name, share, sov, values: {"logo": logo, "name": name, "share": f"{share:.1f}", "sov": sov, "values": values}
    return {
        "slug": page["slug"], "intro": page["boards"]["intro"], "questions": page["questions"], "nChains": len(csv_rows),
        "reviewed": not page["boards"].get("review_pending"),
        "speech": {"cut": cut(speech, {r[1] for r in csv_rows}),
                   # named when it isn't the model that leads on WER
                   "llmWerLeader": None if low["llm_wer"] == speech[0]["llm_wer"] else full(low["name"]),
                   "rows": [row(speech_logo(s["name"], True), full(s["name"]), 100 * s["wer"] / top_wer, self_hosted(s["name"]),
                                [one(s["wer"]) + "%", one(s["llm_wer"]) + "%"]) for s in speech]},
        "wer": wer_card(page),
        "text": {"cut": cut(text, {r[0] for r in csv_rows}),
                 "rows": [row(build.logo24(t["name"]), t["name"], t["answers"], t["name"] in open_models,
                              [str(build.js_round(t["answers"]))]) for t in text]},
        "native": {"rows": [row(build.logo24(a["name"]), a["name"], a["answers"], a["name"] in open_models,
                                [one(a["answers"]), one(a["time"]) + " s"]) for a in native]},
    }


def chains_text(page: dict, data: dict, csv_rows: list) -> dict:
    """The sentences around the chain charts that depend on which pairs were tested and shown."""
    lang, n = page["lang"], len(csv_rows)
    used = [s["name"] for s in data["speech"] if s["name"] in {r[1] for r in csv_rows}]
    n_speech, n_text = len(used), len({r[0] for r in csv_rows})
    # The chains are either every pair of the top models or simply the best-scoring pairs of all those tested.
    paired = n == n_speech * n_text
    pairing = (f"These {n} pair the top {n_speech} speech models with the top {n_text} text models" if paired else
               f"These are the best {n} of the {data['pairs_tested']} we tested")
    vendors = " and ".join(dict.fromkeys(sorted((build.MAKERS[a["name"]] for a in data["native_audio"]), reverse=True)))
    guesses = [full_chain(w) for w in estimated(page)]
    guess = "" if not guesses else (f" The cost of {guesses[0]} is an estimate for now." if len(guesses) == 1 else
                                    f" The costs of {', '.join(guesses[:-1])} and {guesses[-1]} are estimates for now.")
    notes = [f"{lang} Index: 75% answer quality, 25% transcript accuracy. Cost is the average Gooey.AI charge recorded over the "
             f"{page['questions']} runs.{guess} CO₂e covers the text model only."]
    if page["boards"].get("note"):
        notes.append(page["boards"]["note"])
    left = data.get("strongest_left_out")
    if left and paired:
        notes.append(f"The {n} come from pairing the top models, so some strong pairs are missing: {full_chain(left['name'])} "
                     f"scores {one(left['index'])}, which would be {ordinal(left['rank'])}.")
    clouds = [full(s) for s in used if not self_hosted(s)]
    if clouds:
        names = clouds[0] if len(clouds) == 1 else ", ".join(clouds[:-1]) + " and " + clouds[-1]
        where = "runs in its maker’s cloud" if len(clouds) == 1 else "run in their makers’ clouds"
        notes.append(f"Sovereign-deployable: the language model is open-weight. {names} speech recognition still {where}.")
    return {"intro": f"A chain pairs a speech model with a text model. {pairing}, ranked by {lang} Index. "
                     f"Native audio models from {vendors} are shown alongside, scored on answers alone.",
            "notes": notes, "speechKey": [{"logo": speech_logo(s), "name": full(s)} for s in used]}


# ---------------------------------------------------------------------------------------------- charts

def charts(page: dict, data: dict, csv_rows: list, pricing: list, ecocost: list, workflows: list) -> list[dict]:
    """The four chain charts, one per row, with the native-audio models after a divider
    (src/components/language/boards/WideChart.astro). Positions are computed here; language-page.js only adds hover cards
    to the chains (data-i)."""
    lang = page["lang"]
    chains = [{"i": i, "model": m, "speech": s, "sov": sov, "score": acc * 100, "time": t, "cost": pricing[i],
               "carbon": ecocost[i].get("value"), "url": workflows[i]} for i, (m, s, acc, t, sov) in enumerate(csv_rows)]
    native = [{"i": None, "model": a["name"], "speech": build.DIRECT_AUDIO, "sov": a["name"] in page["sovereign_models"],
               "score": a["answers"], "time": a["time"], "cost": a["cost_usd_per_1000"], "carbon": None, "url": a["run"]}
              for a in data["native_audio"]]
    nice = lambda key, steps: next(s for s in steps if s >= max(c[key] or 0 for c in chains + native))
    specs = [
        {"key": "score", "icon": "icon-bullseye", "title": f"{lang} Index", "sub": "Out of 100. Higher is better.",
         "high": True, "max": 100, "lines": [25, 50, 75, 100], "col": one, "foot": one},
        {"key": "time", "icon": "icon-stopwatch", "title": "Response time",
         "sub": "Median seconds from voice note to answer. Lower is better.",
         "max": nice("time", [16, 20, 24, 28, 32, 40, 60]), "lines": [5, 15, 20, 25, 30], "col": one, "foot": lambda v: one(v) + " s"},
        {"key": "cost", "icon": "icon-dollar", "title": "Cost", "sub": "US$ per 1,000 questions. Lower is better.",
         "max": nice("cost", [40, 60, 80, 100, 120, 160, 200, 300]), "lines": [20, 40, 60, 80, 100],
         "col": lambda v: f"${build.js_round(v)}", "foot": lambda v: f"${build.js_fixed(v, 2)}"},
        {"key": "carbon", "icon": "icon-leaf", "title": "CO₂e",
         "sub": "Grams per 1,000 questions. Lower is better. N/A: no estimate published yet.",
         "max": nice("carbon", [50, 100, 200, 350, 500, 1000]), "lines": [100, 200, 300, 400],
         "col": lambda v: str(build.js_round(v)), "foot": lambda v: one(v) + " g"},
    ]
    guesses = estimated(page)
    pct = lambda x: build.js_fixed(100 * x / PLOT_W, 3) + "%"
    name = lambda c: c["model"] + ("" if c["i"] is None else f" + {full(c['speech'])}")
    run = lambda c: {"href": c["url"], "label": f"Open the {name(c)} {lang} run on Gooey.AI"}
    out = []
    for ch in specs:
        k, key = 170 / ch["max"], ch["key"]
        order = lambda c: (c[key] is None, -c[key] if ch.get("high") else c[key] or 0, -c["score"])
        cols, tail = sorted(chains, key=order), sorted(native, key=order)
        y = lambda v: build.js_round(BASE_Y - v * k)
        divide = FIRST_X + len(cols) * PITCH - (PITCH - COL_W) / 2
        items = []
        for n, c in enumerate(cols + tail):
            v = c[key]
            h = 0 if v is None else BASE_Y - y(v)
            items.append({
                "group": "sov" if c["sov"] else "priv", "i": c["i"], "left": pct(FIRST_X + n * PITCH), "height": h,
                "value": None if v is None else ch["col"](v),
                # A time label that would sit on the call-limit line gets a plain background so the line does not strike it out.
                "clear": key == "time" and v is not None and BASE_Y - h - 18 <= y(CALL_LIMIT) <= BASE_Y - h - 4,
                "asr": speech_logo(c["speech"]), "llm": {"logo": build.LOGO_FILES[c["model"]], "alt": build.MAKERS[c["model"]]},
                "run": run(c), "label": build.REGISTRY["models"][c["model"]].get("chart_label", c["model"]),
                "speech": None if c["i"] is None else full(c["speech"])})
        best = []
        for sov in (True, False):
            # an estimate is never the "best" cost
            c = next((c for c in cols if c["sov"] == sov and c[key] is not None
                      and not (key == "cost" and f"{c['model']} + {c['speech']}" in guesses)), None)
            if c:
                best.append({"sov": sov, "chain": name(c), "run": run(c), "shown": ch["foot"](c[key])})
        out.append({"metric": key, "icon": ch["icon"], "title": ch["title"], "sub": ch["sub"], "base": BASE_Y,
                    "limit": {"seconds": CALL_LIMIT, "y": y(CALL_LIMIT)} if key == "time" else None,
                    "lines": [y(v) for v in ch["lines"] if v <= ch["max"]],
                    "native": {"divide": pct(divide), "label": pct(divide + 6)} if tail else None,
                    "columns": items, "best": best})
    return out


# ----------------------------------------------------------------------------------------------- picks

def picks(page: dict, csv_rows: list) -> list[dict]:
    """"Which chain should you pick?" (src/components/language/hub/Picks.astro): the highest Index per hosting choice, for
    calls (chains whose median reply is under the call limit; when none is, the fastest) and for WhatsApp."""
    lang = page["lang"]

    def choose(sov: bool, call: bool) -> list:
        group = [r for r in csv_rows if r[4] == sov]
        fast = [r for r in group if r[3] < CALL_LIMIT]
        if call and not fast:
            return min(group, key=lambda r: r[3])
        return min(fast if call else group, key=lambda r: (-r[2], r[3]))

    def card(sov: bool, call: bool) -> dict:
        model, speech, acc, time, _ = choose(sov, call)
        return {"model": model, "modelLogo": build.logo24(model), "speech": full(speech), "speechLogo": speech_logo(speech),
                "score": str(round(acc * 100 + 1e-9)), "time": f"{time:.1f} s",
                "href": build.new_url(lang, {"model": model, "speech": speech}, "voice agent" if call else "WhatsApp bot"),
                "cta": f"language-pick-{'sovereign-deployable' if sov else 'private-api'}-{'voice' if call else 'whatsapp'}"}

    return [{"icon": "icon-landmark" if sov else "icon-cloud", "title": "Sovereign-deployable" if sov else "Private API",
             "sub": f"{sum(1 for r in csv_rows if r[4] == sov)} chains", "class": "sovereign" if sov else "",
             "cards": [card(sov, True), card(sov, False)]} for sov in (False, True)]


# ------------------------------------------------------------------------------------ featured lab and FAQ

def lab_wer(page: dict, data: dict) -> str:
    """The featured lab's word error rate and its place, e.g. "24.9%, fourth lowest of 5"."""
    place = [s["name"] for s in data["speech"]].index(page["labSpeech"]) + 1
    rank = "the lowest" if place == 1 else f"{ordinal(place)} lowest"
    return f"{one(data['speech'][place - 1]['wer'])}%, {rank} of {len(data['speech'])}"


def wer_faq(page: dict, data: dict) -> tuple[str, str]:
    lang, best = escape(page["lang"]), data["speech"][0]
    low = min(data["speech"], key=lambda s: s["llm_wer"])
    return ("What is word error rate?",
            f"Word error rate (WER) is the share of words a speech model gets wrong when its transcript is compared with what the "
            f"speaker said. Lower is better. {escape(full(best['name']))} had the lowest in our {page['snapshot']} {lang} benchmark, "
            f"{one(best['wer'])}% on average across {page['questions']} voice notes. We also report LLM-WER, where an AI model judges each "
            f"difference and forgives those that mean the same, such as spelling variants or numbers written as words. On that measure "
            f"{escape(full(best['name']))} scored {one(best['llm_wer'])}%"
            + ("" if low["llm_wer"] == best["llm_wer"] else f", and {escape(full(low['name']))} had the lowest, {one(low['llm_wer'])}%")
            + f". The {lang} Index uses LLM-WER.")


def config(data: dict, csv_rows: list) -> dict:
    """What language-page.js needs beyond the usual config: the native-audio rows and where each chain runs."""
    return {"limit": CALL_LIMIT, "native": [[a["name"], a["answers"], a["time"], a["run"]] for a in data["native_audio"]],
            "where": [hosting(m, s, sov)[1] for m, s, _, _, sov in csv_rows]}


def problems(page: dict) -> list[str]:
    """Models and speech engines on the boards that language/_src/registry.json doesn't fully describe."""
    data = load(page)
    if not data:
        return []
    return ([f"model {t['name']!r} is missing from language/_src/registry.json"
             for t in data["text"] + data["native_audio"] if t["name"] not in build.REGISTRY["models"]]
            + [f"speech engine {s['name']!r} has no \"name\" in language/_src/registry.json"
               for s in data["speech"] if s["name"] not in SPEECH_NAMES])


def board_parts(page: dict, data: dict, csv_rows: list, pricing: list, ecocost: list, workflows: list) -> dict:
    """The sections only this layout has (src/components/language/boards/)."""
    return {"recommended": hero(page, csv_rows, pricing, ecocost), "boards": boards(page, data, csv_rows),
            "chains": {**chains_text(page, data, csv_rows), "charts": charts(page, data, csv_rows, pricing, ecocost, workflows)},
            "callLimit": CALL_LIMIT, "labWer": lab_wer(page, data)}
