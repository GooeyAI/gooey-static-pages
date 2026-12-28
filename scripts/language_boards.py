"""The leaderboard layout of a language page (Figma "Language pages", frame 969:8213).

A language gets this layout when language/data/<code>/boards-<snapshot>.json exists (scripts/build_language_boards.py
writes it from the evaluation's results). The page then opens with a best-overall / best-sovereign card and shows four
boards (speech recognition, how word error rate works, text models, native audio) before the WhatsApp chains.
Languages without that file keep language/_src/body.tmpl; once every language has one, body-boards.tmpl replaces it.

Every number here is computed from the language's data. A board the evaluation did not run is left out, not sampled.
"""

from __future__ import annotations

import json
import re
from html import escape

import build_language_pages as build

CALL_LIMIT = 10     # seconds: the median reply time a phone call needs, as on every other language page
PLOT_W, BASE_Y = 990, 199          # chart width and baseline in px (Figma "chart")
FIRST_X, PITCH, COL_W = 53.675, 43, 23.65
SPEECH_MAKERS = {"ElevenLabs": "ElevenLabs", "Gemini Transcribe": "Google", "GPT Transcribe": "OpenAI",
                 "MAI Transcribe": "Microsoft"}
SOV = ' class="sov"'
ASR_CLASS = ' class="asr" />'


def load(page: dict) -> dict | None:
    path = build.DATA / page["code"] / f"boards-{page['snapshot']}.json"
    return json.loads(path.read_text()) if path.exists() else None


def img(name: str, size: int, cls: str = "") -> str:
    return (f'<img src="assets/kinyarwanda/{name}.svg" alt="" width="{size}" height="{size}"'
            + (f' class="{cls}"' if cls else "") + " />")


def model_icon(model: str, size: int) -> str:
    return img(build.logo24(model) if size >= 20 else build.js_dict("LOGO_FILES")[model], size)


def speech_icon(speech: str, size: int) -> str:
    stem = build.js_dict("SPEECH_FILES").get(speech, "icon-mic")
    if stem == "icon-mic":
        stem = "icon-mic-legend"
    big = f"{stem}-24"
    return img(big if size >= 20 and (build.LANG / "assets" / "kinyarwanda" / f"{big}.svg").exists() else stem, size)


def full(speech: str) -> str:
    """The speech model's own name ("ElevenLabs Scribe v3"); the data files use the short engine name."""
    return build.js_dict("SPEECH_NAMES").get(speech, speech)


def faq_rows(csv_rows: list) -> list:
    """The chains with the speech models' own names, for the FAQ answers."""
    return [[m, full(s), *rest] for m, s, *rest in csv_rows]


def named(who: dict) -> dict:
    """The sample cards' chain, with the speech model's own name."""
    return who | {"speech": who["speech"] and full(who["speech"])}


def one(x: float) -> str:
    return build.js_fixed(x, 1)


def self_hosted(speech: str) -> bool:
    """Whether the speech recognizer can run on your own servers (the page's "sovereign" flag is about the language
    model only when page.json lists every recognizer under sovereign_speech)."""
    return speech in build.SOVEREIGN_SPEECH


def hosting(model: str, speech: str, sov: bool) -> tuple[str, str]:
    """Where a chain runs: a sentence for the hero card and a short form for the chart's side panel."""
    vendor, lab = build.js_dict("MAKERS")[model], SPEECH_MAKERS.get(speech, speech)
    if sov and self_hosted(speech):
        return "Both steps can run on your own servers.", "Your own servers"
    if sov:
        return f"{model} can run on your own servers; {full(speech)} runs in {"its maker" if lab == speech else lab}’s cloud.", f"Own servers + {lab}"
    if self_hosted(speech):
        return f"{model} runs in {vendor}’s cloud; {full(speech)} can run on your own servers.", f"{vendor} + own servers"
    return "Both steps run in their makers’ clouds.", f"{vendor} cloud" if vendor == lab else f"{vendor}, {lab} clouds"


def ranked(csv_rows: list) -> list[int]:
    return sorted(range(len(csv_rows)), key=lambda k: (-csv_rows[k][2], csv_rows[k][3]))


# ------------------------------------------------------------------------------------------------ hero

def hero(page: dict, csv_rows: list, pricing: list, ecocost: list) -> tuple[str, str]:
    lang = page["lang"]
    order = ranked(csv_rows)
    top, sov = order[0], next(i for i in order if csv_rows[i][4])
    y, m, d = page["snapshot"].split("-")
    month = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m) - 1]
    b = lambda s: f"<strong>{s}</strong>"
    lead = (f"Our latest {lang} Index eval, conducted on {b(f'{int(d)} {month} {y}')}, found that {b(csv_rows[top][0])} paired "
            f"with {b(full(csv_rows[top][1]))} scored the {b('highest Index')} on answers to questions asked by native speakers.")
    if sov != top:
        lead += f" {b(csv_rows[sov][0])} with {b(full(csv_rows[sov][1]))} is the best chain on an open-weight model."

    def card(i: int, key: str, line: str, hidden: bool) -> str:
        model, speech, acc, time, is_sov = csv_rows[i]
        eco = ""
        if "value" in ecocost[i]:
            eco = (f'<div class="rec-metric">{img("icon-leaf", 16)}<b>{ecocost[i]["value"]:.1f} g</b><span>CO₂e</span>'
                   "<small>per 1,000 questions</small></div>")
        cost = "" if build.pricing_pending(page) else (
            f'<span>{img("icon-dollar", 14)}<b>{build.money(pricing[i])}</b> / 1,000 questions</span>')
        return f"""<div class="rec-card" id="rec-{key}" role="tabpanel" aria-labelledby="tab-{key}"{" hidden" if hidden else ""}>
                <div class="rec-chain">
                  <span class="rec-logos">{model_icon(model, 24)}{speech_icon(speech, 24)}</span>
                  <div class="rec-name"><strong>{model} + {full(speech)}</strong><span>{line}</span></div>
                </div>
                <div class="rec-metrics">
                  <div class="rec-metric">{img("icon-bullseye", 16)}<b>{round(acc * 100 + 1e-9)}</b><span>/ 100</span><small>{lang} Index</small></div>
                  {eco}
                  <i class="rec-divider" aria-hidden="true"></i>
                  <div class="rec-more"><span>{img("icon-stopwatch", 14)}<b>{time:.1f} s</b> median reply</span>{cost}</div>
                </div>
                <p class="rec-host">{hosting(model, speech, is_sov)[0]}</p>
                <div class="top-actions">
                  <a class="hero-btn primary" href="{build.new_url(lang, {"model": model, "speech": speech})}" data-cta="language-top-card{"" if key == "overall" else "-" + key}" target="_blank" rel="noopener noreferrer">Build {lang} agent</a>
                  <a class="hero-btn secondary" href="{page["hero"]["bulk_url"]}" data-cta="language-top-eval" target="_blank" rel="noopener noreferrer">View {lang} AI evaluation{img("icon-arrow-ur", 12)}</a>
                </div>
              </div>"""

    hosted = "Sovereign-deployable" if csv_rows[top][4] else "Private API"
    tabs = """<div class="segment rec-tabs" role="tablist" aria-label="Recommended chain">
                <button class="active" type="button" role="tab" id="tab-overall" aria-selected="true" aria-controls="rec-overall">Best overall</button>
                <button type="button" role="tab" id="tab-sovereign" aria-selected="false" aria-controls="rec-sovereign" tabindex="-1">Best sovereign</button>
              </div>"""
    cards = "\n              ".join([card(top, "overall", f"Highest {lang} Index · {hosted}", False),
                                     card(sov, "sovereign", f"Highest {lang} Index on an open-weight model", True)])
    return lead, f'<div class="rec-group">{tabs}\n              {cards}</div>'


# ---------------------------------------------------------------------------------------------- boards

def row(icon: str, name: str, share: float, blue: bool, values: list[str]) -> str:
    cells = "".join(f'<span class="{"bd-v" if k == 0 else "bd-v2"}" role="cell">{v}</span>' for k, v in enumerate(values))
    return (f'<div class="bd-row" role="row"><span class="bd-name" role="cell">{icon}<span>{escape(name)}</span></span>'
            f'<span class="bd-bar" aria-hidden="true"><i{SOV if blue else ""} style="width:{share:.1f}%"></i></span>{cells}</div>')


def table(label: str, heads: list[str], rows: list[str]) -> str:
    head = "".join(f'<span class="{"bd-v" if k == 0 else "bd-v2"}" role="columnheader">{h}</span>' for k, h in enumerate(heads))
    return (f'<div class="bd-table" role="table" aria-label="{escape(label, quote=True)}">'
            f'<div class="bd-head" role="row"><span role="columnheader">Model</span>{head}</div>{"".join(rows)}</div>')


def with_cut(entries: list[dict], used: set, draw) -> tuple[list[str], int]:
    """Rows with the "Top N go into the chains below" line, when the chains really use the top N."""
    n = len(used)
    rows = [draw(e) for e in entries]
    if {e["name"] for e in entries[:n]} == used and n < len(entries):
        rows.insert(n, f'<div class="bd-cut"><span>Top {n} go into the chains below</span></div>')
    return rows, n


def reviewed(page: dict) -> bool:
    """Whether people have finished reviewing the transcripts. A page.json with "review_pending": true (Amharic) must not
    say its questions are linguist-reviewed or its transcripts human-reviewed."""
    return not page.get("review_pending")


def wer_card(page: dict) -> str:
    """The worked example: a real recording and what one recognizer heard. The words that differ, the count and the
    percentages come from comparing the two texts the way the evaluation does (case and punctuation ignored). A difference
    marked "forgiven" is one the evaluation's judge accepted for this recording, so it counts for WER but not LLM-WER."""
    ex = page["wer_example"]
    says, hears = ex["says"].split(), ex["hears"].split()
    bare = lambda w: re.sub(r"[^\w']", "", w).lower()
    if len(says) != len(hears):
        raise SystemExit(f"{page['slug']}: wer_example needs two texts with the same number of words")
    diff = [k for k in range(len(says)) if bare(says[k]) != bare(hears[k])]
    pairs = [(bare(says[k]), bare(hears[k])) for k in diff]
    if pairs != [(d["from"], d["to"]) for d in ex["differences"]]:
        raise SystemExit(f"{page['slug']}: wer_example differences are {pairs}, not the ones listed")

    def marked(words: list[str]) -> str:
        return " ".join(re.sub(r"^([\w']+)", r"<u>\1</u>", escape(w, quote=False)) if k in diff else escape(w, quote=False)
                        for k, w in enumerate(words))

    rows = "".join(f'<tr><td><strong>{escape(d["from"])} → {escape(d["to"])}</strong><span>{escape(d["note"], quote=False)}</span></td>'
                   f'<td>Error</td><td>{"Forgiven" if d.get("forgiven") else "Error"}</td></tr>' for d in ex["differences"])
    kept = sum(1 for d in ex["differences"] if not d.get("forgiven"))
    share = lambda n: f"{round(100 * n / len(says))}%"
    golden = "human-reviewed golden transcripts of each voice note" if reviewed(page) else "golden transcripts of each voice note"
    return f"""<article class="bd-card" id="board-wer">
              <div class="bd-top"><h3>{img("icon-bullseye", 16)}How WER and LLM-WER work</h3>
              <p>We test speech recognition (ASR) models against {golden}. <strong>Word error rate (WER)</strong> checks them word for word, so every difference is an error. <strong>LLM-WER</strong> uses an AI judge to forgive differences that don’t change the meaning, such as spelling variants or a number written as a word.</p></div>
              <div class="wer-ex">
                <div><span>The speaker says</span><b lang="{ex["lang"]}">{marked(says)}</b><em>“{escape(ex["english"], quote=False)}”</em></div>
                <div><span>The model hears</span><b lang="{ex["lang"]}">{marked(hears)}</b></div>
              </div>
              <table class="wer-table"><thead><tr><th scope="col">Difference</th><th scope="col">WER</th><th scope="col">LLM-WER</th></tr></thead>
              <tbody>{rows}</tbody>
              <tfoot><tr><td>Errors in {len(says)} words</td><td>{len(diff)} ({share(len(diff))})</td><td>{kept} ({share(kept)})</td></tr></tfoot></table>
              <p class="bd-foot">Each model’s scores are averages over all {page["questions"]} voice notes. We rank the speech models by WER. The {page["lang"]} Index uses LLM-WER, so spelling variants don’t lower a chain’s score.</p>
            </article>"""


def llm_wer_leader(speech: list[dict]) -> str:
    """A sentence naming the best model on LLM-WER, when it is not the one that leads on WER."""
    best = min(speech, key=lambda s: s["llm_wer"])
    return "" if best["llm_wer"] == speech[0]["llm_wer"] else f" {full(best['name'])} has the lowest LLM-WER."


def estimated(page: dict) -> list[str]:
    """The chains whose cost is an estimate, because their recorded charges are not in the data."""
    rows = json.loads((build.DATA / page["code"] / f"pricing-{page['snapshot']}.json").read_text()).get("workflows", [])
    return [w["workflow"] for w in rows if w.get("cost_source") == "estimate"]


def estimated_costs(page: dict) -> str:
    names = [" + ".join(full(x) for x in w.split(" + ")) for w in estimated(page)]
    if not names:
        return ""
    joined = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    return f" The cost{'' if len(names) == 1 else 's'} of {joined} {'is an estimate' if len(names) == 1 else 'are estimates'} for now."


def boards(page: dict, data: dict, csv_rows: list) -> dict:
    lang, slug = page["lang"], page["slug"]
    open_models = set(page["sovereign_models"])
    speech, text, native = data["speech"], data["text"], data["native_audio"]
    top_wer = max(s["wer"] for s in speech) * 1.12
    s_rows, n_speech = with_cut(speech, {r[1] for r in csv_rows}, lambda s: row(
        speech_icon(s["name"], 20), full(s["name"]), 100 * s["wer"] / top_wer, self_hosted(s["name"]), [one(s["wer"]) + "%", one(s["llm_wer"]) + "%"]))
    t_rows, n_text = with_cut(text, {r[0] for r in csv_rows}, lambda t: row(
        model_icon(t["name"], 20), t["name"], t["answers"], t["name"] in open_models, [str(build.js_round(t["answers"]))]))
    n_rows = ['<div class="bd-group">Audio input · WhatsApp voice notes</div>'] + [
        row(model_icon(a["name"], 20), a["name"], a["answers"], a["name"] in open_models, [one(a["answers"]), one(a["time"]) + " s"])
        for a in native]
    card = lambda key, icon, title, sub, body, foot: f"""<article class="bd-card" id="board-{key}">
              <div class="bd-top"><h3>{img(icon, 16)}{title}</h3>
              <p>{sub}</p></div>
              {body}
              <p class="bd-foot">{foot}</p>
            </article>"""
    cards = "\n            ".join([
        card("speech", "icon-microphone", "Best speech recognition",
             f"Word error rate (WER) is the share of words a model gets wrong. LLM-WER ignores differences that don’t change the "
             f"meaning, so the {lang} Index uses it to score transcripts. Lower is better.",
             table("Best speech recognition", ["WER", "LLM-WER"], s_rows),
             "Bars show WER. Blue can run on your own servers. Case and punctuation don’t count as errors." + llm_wer_leader(speech)),
        wer_card(page),
        card("text", "icon-language", "Best text models",
             f"How well each model answers our {'expert-vetted, linguist-reviewed' if reviewed(page) else 'expert-vetted'} {lang} "
             "golden questions, out of 100. Higher is better.",
             table("Best text models", ["Answers"], t_rows),
             f"Averaged over {page['questions']} voice notes and all {len(speech)} speech models. Blue models are open-weight and can run "
             "on your own servers."),
        card("native", "icon-bolt", "Best native audio",
             "One model listens and answers directly, with no separate speech recognition. Answer quality out of 100. Higher is better.",
             table("Best native audio", ["Answers", "Reply"], n_rows),
             f"Scored on answers alone, because there is no transcript to check. Don’t compare these with the {lang} Index."),
    ])
    jump = lambda target, icon, title, sub, cta: (
        f'<a class="jump" href="{slug}/#{target}" data-cta="language-jump-{cta}"><span>{img(icon, 16)}{img("icon-arrow", 12, "down")}</span>'
        f"<strong>{title}</strong><small>{sub}</small></a>")
    jumps = "\n            ".join([
        jump("board-speech", "icon-microphone", "Speech recognition", f"{len(speech)} models, ranked by word error rate", "speech"),
        jump("board-text", "icon-language", "Text models", f"{len(text)} language models, spoken questions", "text"),
        jump("board-native", "icon-bolt", "Native audio", f"{len(native)} models that listen without a transcript", "native"),
        jump("whatsapp", "icon-message", f"Best {len(csv_rows)} AI chains", "Speech and text models paired, best answers first", "whatsapp"),
    ])
    makers = build.js_dict("MAKERS")
    vendors = " and ".join(dict.fromkeys(makers[a["name"]] for a in sorted(native, key=lambda a: makers[a["name"]], reverse=True)))
    legend = lambda: (f'<div class="legend chips"><span data-g="sov" tabindex="0"><i class="sw sov"></i>Sovereign-deployable <em>{sum(1 for r in csv_rows if r[4])}</em></span>'
                      f'<span data-g="priv" tabindex="0"><i class="sw"></i>Private API <em>{sum(1 for r in csv_rows if not r[4])}</em></span></div>')
    used = [s["name"] for s in speech if s["name"] in {r[1] for r in csv_rows}]
    key = "".join(f"<span>{speech_icon(s, 16)}{full(s)}</span>" for s in used) + f'<span>{img("icon-mic-legend", 16)}Built-in audio</span>'
    # The chains are either every pair of the top models (Hausa) or simply the best-scoring pairs of all those tested.
    paired = len(csv_rows) == n_speech * n_text
    pairing = (f"These {len(csv_rows)} pair the top {n_speech} speech models with the top {n_text} text models" if paired else
               f"These are the best {len(csv_rows)} of the {data['pairs_tested']} we tested")
    left, clouds = data.get("strongest_left_out"), [full(s) for s in used if not self_hosted(s)]
    notes = [f"{lang} Index: 75% answer quality, 25% transcript accuracy. Cost is the average Gooey.AI charge recorded over the "
             f"{page['questions']} runs.{estimated_costs(page)} CO₂e covers the text model only."]
    if page.get("boards_note"):
        notes.append(page["boards_note"])
    if left and paired:
        notes.append(f"The {len(csv_rows)} come from pairing the top models, so some strong pairs are missing: {' + '.join(full(x) for x in left['name'].split(' + '))} scores "
                     f"{one(left['index'])}, which would be {ordinal(left['rank'])}.")
    if clouds:
        names = clouds[0] if len(clouds) == 1 else ", ".join(clouds[:-1]) + " and " + clouds[-1]
        notes.append(f"Sovereign-deployable: the language model is open-weight. {names} speech recognition still "
                     f"run{'s' if len(clouds) == 1 else ''} in {'its maker’s cloud' if len(clouds) == 1 else 'their makers’ clouds'}.")
    return {"boards": cards, "jumps": jumps, "legend": legend(), "speech_key": key,
            "chains_intro": f"A chain pairs a speech model with a text model. {pairing}, ranked by {lang} Index. "
                            f"Native audio models from {vendors} are shown alongside, scored on answers alone.",
            "chains_note": "<br />".join(notes), "boards_intro": page["boards_intro"]}


def ordinal(n: int) -> str:
    words = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth"]
    return words[n] if n < len(words) else f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


# ---------------------------------------------------------------------------------------------- charts

def charts(page: dict, data: dict, csv_rows: list, pricing: list, ecocost: list, workflows: list) -> str:
    """The four chain charts, one per row, with the native-audio models after a divider. As in metric_charts(), the
    columns are lists in the page's HTML and language-page.js only adds hover cards to the chains (data-i)."""
    lang = page["lang"]
    logos, makers = build.js_dict("LOGO_FILES"), build.js_dict("MAKERS")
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
        {"key": "carbon", "icon": "icon-leaf", "title": "CO₂e", "sub": "Grams per 1,000 questions. Lower is better. N/A: no estimate published yet.",
         "max": nice("carbon", [50, 100, 200, 350, 500, 1000]), "lines": [100, 200, 300, 400],
         "col": lambda v: str(build.js_round(v)), "foot": lambda v: one(v) + " g"},
    ]
    guesses = estimated(page)
    pct = lambda x: build.js_fixed(100 * x / PLOT_W, 3) + "%"
    out = []
    for ch in specs:
        k, key = 170 / ch["max"], ch["key"]
        order = lambda c: (c[key] is None, -c[key] if ch.get("high") else c[key] or 0, -c["score"])
        cols = sorted(chains, key=order)
        tail = sorted(native, key=order)
        y = lambda v: build.js_round(BASE_Y - v * k)
        plot, head_key = [], ""
        if key == "time":
            plot.append(f'<div class="wc-zone" style="height:{y(CALL_LIMIT)}px"></div><i class="wc-limit" style="top:{y(CALL_LIMIT)}px"></i>')
            head_key = f'<span class="wc-key"><i></i>{CALL_LIMIT} s limit for calls</span>'
        plot += [f'<i class="wc-line" style="top:{y(v)}px"></i>' for v in ch["lines"] if v <= ch["max"]]
        plot.append(f'<i class="wc-line base" style="top:{BASE_Y}px"></i>')
        divide = FIRST_X + len(cols) * PITCH - (PITCH - COL_W) / 2
        if tail:
            plot.append(f'<i class="wc-divide" style="left:{pct(divide)}"></i><span class="wc-native" style="left:{pct(divide + 6)}">Native audio</span>')
        plot.append('<span class="wc-tag" style="top:212px">ASR</span><span class="wc-tag" style="top:238px">LLM</span>')

        def link(c: dict, text: str) -> str:
            name = c["model"] + ("" if c["i"] is None else f" + {full(c['speech'])}")
            return (f'<a href="{escape(c["url"], quote=True)}" target="_blank" rel="noopener noreferrer" '
                    f'aria-label="Open the {escape(name)} {escape(lang)} run on Gooey.AI">{text}</a>')

        items = []
        for n, c in enumerate(cols + tail):
            v, grp = c[key], "sov" if c["sov"] else "priv"
            h = 0 if v is None else BASE_Y - y(v)
            i = "" if c["i"] is None else f' data-i="{c["i"]}"'
            col = "" if v is None else f'<i class="col" data-g="{grp}"{i} style="height:{h}px" aria-hidden="true"></i>'
            speech = " (native audio)" if c["i"] is None else f" + {escape(full(c['speech']))}"
            # A time label that would sit on the call-limit line gets a plain background so the line does not strike it out.
            struck = key == "time" and v is not None and BASE_Y - h - 18 <= y(CALL_LIMIT) <= BASE_Y - h - 4
            items.append(
                f'<li class="{grp}" style="left:{pct(FIRST_X + n * PITCH)}">{col}'
                f'<span class="val{" na" if v is None else " clear" if struck else ""}" data-g="{grp}" style="bottom:{h + 4}px">{"N/A" if v is None else ch["col"](v)}</span>'
                f'{speech_icon(c["speech"], 16).replace(" />", ASR_CLASS)}'
                f'<img src="assets/kinyarwanda/{logos[c["model"]]}.svg" alt="{escape(makers[c["model"]], quote=True)}" width="20" height="20" class="llm" />'
                f'<span class="name">{link(c, escape(build.CHART_LABEL.get(c["model"], c["model"])) + f'<span class="sr-only">{speech}</span>')}</span></li>')

        def best(sov: bool) -> str:
            c = next((c for c in cols if c["sov"] == sov and c[key] is not None
                      and not (key == "cost" and f"{c['model']} + {c['speech']}" in guesses)), None)   # an estimate is never the "best" cost
            if not c:
                return ""
            return (f'<div><i{SOV if sov else ""}></i><span>Best {"sovereign" if sov else "private"} · '
                    f'{link(c, f"{escape(c["model"])} + {escape(full(c["speech"]))}")}</span><b>{ch["foot"](c[key])}</b></div>')

        out.append(
            f'<article class="chart-card" data-metric="{key}"><div class="chart-head"><h3 class="chart-title">{img(ch["icon"], 16)}{ch["title"]}{head_key}</h3>'
            f'<p class="chart-sub">{ch["sub"]}</p></div>'
            f'<div class="wc-scroll" tabindex="0" role="group" aria-label="{escape(ch["title"], quote=True)} chart"><div class="wc-plot">{"".join(plot)}'
            f'<ol class="wc-bars" aria-label="{escape(ch["title"], quote=True)}, best first">{"".join(items)}</ol></div></div>'
            f'<div class="chart-foot"><hr /><div class="best">{best(True)}{best(False)}</div></div></article>')
    return "\n            ".join(out)


# ----------------------------------------------------------------------------------------------- picks

def picks(page: dict, csv_rows: list) -> str:
    """"Which chain should you pick?": the highest Index per hosting choice, for WhatsApp and for calls (chains whose
    median reply is under the call limit; when none is, the fastest)."""
    lang = page["lang"]

    def choose(sov: bool, call: bool) -> list:
        group = [r for r in csv_rows if r[4] == sov]
        fast = [r for r in group if r[3] < CALL_LIMIT]
        if call and not fast:
            return min(group, key=lambda r: r[3])
        return min(fast if call else group, key=lambda r: (-r[2], r[3]))

    def card(sov: bool, call: bool) -> str:
        model, speech, acc, time, _ = choose(sov, call)
        col = "sovereign-deployable" if sov else "private-api"
        href = build.new_url(lang, {"model": model, "speech": speech}, "voice agent" if call else "WhatsApp bot")
        return f"""<article class="pick-card">
              <div class="chain">{model_icon(model, 24)}<span>{model}</span><span class="plus">+</span>{speech_icon(speech, 16)}<span>{full(speech)}</span></div>
              <div class="stats">
                <div class="stat big"><b>{round(acc * 100 + 1e-9)}</b><span>{lang} Index</span></div>
                <div class="stat"><b>{time:.1f} s</b><span>response time</span></div>
              </div>
              <hr />
              <a class="cta" href="{href}" data-cta="language-pick-{col}-{"voice" if call else "whatsapp"}" target="_blank" rel="noopener noreferrer">Build agent with this{img("icon-arrow", 14)}</a>
            </article>"""

    def column(sov: bool) -> str:
        count = sum(1 for r in csv_rows if r[4] == sov)
        icon, title = ("icon-landmark", "Sovereign-deployable") if sov else ("icon-cloud", "Private API")
        return f"""<div class="matrix-col{" sovereign" if sov else ""}">
              <div class="col-head">
                <div class="rule"></div>
                <div class="col-title">{img(icon, 16)}<strong>{title}</strong><small>{count} chains</small></div>
              </div>
            {card(sov, True)}
            {card(sov, False)}
            </div>"""

    head = lambda icon, title, note="": f"""<div class="row-head">
                <span class="best-for">Best for</span>
                <div class="row-title">{img(icon, 16)}{title}</div>{note}
              </div>"""
    return f"""<section class="section" id="recommendations" aria-labelledby="pick-title">
        <div class="container pick">
          <div class="pick-head">
            <h2 id="pick-title">Which chain should you pick?</h2>
            <p>Two choices change the answer: where the models run, and whether people reach them by phone call or by message.</p>
          </div>
          <div class="matrix">
            <div class="matrix-rows">
              <div class="corner"></div>
              {head("icon-phone", "Voice calls", f"<p>Median reply under {CALL_LIMIT} s</p>")}
              {head("icon-whatsapp", "WhatsApp")}
            </div>
            {column(False)}
            {column(True)}
          </div>
        </div>
      </section>"""


# ----------------------------------------------------------------------------------------- featured lab

def lab(page: dict, data: dict, csv_rows: list, frag: str) -> str:
    """Fill featured.frag's {{lab_wer}} and {{lab_chains}} and add the source note under the card."""
    name = page["labSpeech"]
    place = [s["name"] for s in data["speech"]].index(name) + 1
    wer = one(data["speech"][place - 1]["wer"])
    rank = "the lowest" if place == 1 else f"{ordinal(place)} lowest"
    out = frag.replace("{{lab_wer}}", f"{wer}%, {rank} of {len(data['speech'])}").replace(
        "{{lab_chains}}", f"{sum(1 for r in csv_rows if r[1] == name)} of {len(csv_rows)} chains")
    note = (f'<p class="lab-note">Facts come from {name}’s website and press coverage. Leaderboard figures are from our '
            f'{page["updated"]} run.</p>\n          ')
    return out.replace('<div class="lab-partner">', note + '<div class="lab-partner">')


# ------------------------------------------------------------------------------------------------- FAQ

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


def config(page: dict, data: dict, csv_rows: list) -> dict:
    """What language-page.js needs beyond the usual config: the native-audio rows and where each chain runs."""
    return {"limit": CALL_LIMIT, "native": [[a["name"], a["answers"], a["time"], a["run"]] for a in data["native_audio"]],
            "where": [hosting(m, s, sov)[1] for m, s, _, _, sov in csv_rows]}
