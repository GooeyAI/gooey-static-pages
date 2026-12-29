#!/usr/bin/env python3
"""Write a language's leaderboard data (language/data/<code>/boards-<snapshot>.json) from its evaluation results.

    python3 scripts/build_language_boards.py <evaluation run folder> <slug> [--rerun "<old model>=<evaluator.csv>"]

The run folder is one language's output of the speech x LLM evaluation and needs three files:
weighted_scores.csv (one score per answer), results.csv (run links, times and prices) and llm_wer.csv (word error rate
per recording; read from results.csv when the run has none). Prices missing from results.csv come from exact_costs.csv.
--rerun replaces a model that was evaluated again later, on another version, with the scores in that evaluation's CSV. A language whose boards file exists gets the leaderboard layout
(scripts/language_boards.py, src/components/language/boards/):
best speech recognition, best text models, best native audio, then the chains on the page.

Only measured results are written. A board with no run behind it (typed questions, live calls) is left out of the file
and so off the page. Recordings outside the page's own evaluation CSV (an excluded question) are left out too.
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import language_eval  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LANG = ROOT / "language"
RAW_AUDIO = "(raw audio, no ASR)"
SPEECH = {"elevenlabs_scribe_v3": "ElevenLabs", "gemini_transcribe_1": "Gemini Transcribe", "intron": "Intron",
          "mansa": "Mansa", "meta_omnilingual_asr_llm_7b": "Omnilingual", "gpt_transcribe": "GPT Transcribe",
          "mai_transcribe_2_5": "MAI Transcribe"}
SPEECH_IN_SCORES = {"Gemini-Transcribe": "Gemini Transcribe", "GPT-Transcribe": "GPT Transcribe",
                    "MAI-Transcribe": "MAI Transcribe"}
MODELS = {"claude_fable_5_2": "Claude Fable 5.2", "gpt_6_3_astra": "GPT-6.3 Astra", "gemini_4_neon": "Gemini 4 Neon"}
USD_PER_CREDIT = 0.01


def rows(path: pathlib.Path) -> list[dict]:
    csv.field_size_limit(10**9)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(argv: list[str]) -> int:
    rerun = argv[3].partition("=") if len(argv) == 4 and argv[2] == "--rerun" else None
    if len(argv) != 2 and not rerun:
        raise SystemExit(__doc__)
    run, slug = pathlib.Path(argv[0]), argv[1]
    page = json.loads((LANG / "_src" / "languages" / f"{slug}.json").read_text())
    data, snap = LANG / "data" / page["code"], page["snapshot"]
    used = {r["ID"] for r in language_eval.raw_rows(page["code"], snap)}
    if len(used) != page["questions"]:
        raise SystemExit(f"{slug}: its content file says {page['questions']} questions, the evaluator CSV has {len(used)}")

    results = rows(run / "results.csv")
    wer, heard = defaultdict(list), set()
    for r in rows(run / "llm_wer.csv") if (run / "llm_wer.csv").exists() else results:
        if r["row"] in used and r["ASR Model"] in SPEECH and (r["row"], r["ASR Model"]) not in heard:
            heard.add((r["row"], r["ASR Model"]))   # results.csv repeats a recording once per text model
            wer[SPEECH[r["ASR Model"]]].append((float(r["ASR WER"]), float(r["ASR LLM-WER"])))
    speech = [{"name": n, "wer": round(100 * statistics.mean(w for w, _ in v), 2),
               "llm_wer": round(100 * statistics.mean(l for _, l in v), 2), "recordings": len(v)} for n, v in wer.items()]
    speech.sort(key=lambda s: s["wer"])

    answers, index, native = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows(run / "weighted_scores.csv"):
        if r["row"] not in used:
            continue
        if rerun and r["LLM"] == rerun[0]:
            continue
        semantic = 100 * float(r["Semantic Score (0-1)"])
        if r["ASR Model"] == RAW_AUDIO:
            native[r["LLM"]].append(semantic)
        else:
            answers[r["LLM"]].append(semantic)
            asr = SPEECH_IN_SCORES.get(r["ASR Model"], r["ASR Model"])
            index[(r["LLM"], asr)].append(float(r["Overall Score (/100)"]))
    if rerun:
        again = [r for r in rows(pathlib.Path(rerun[2])) if r["ID"] in used]
        prefix = re.compile(r"Compare Semantics Similarity - Output Text - \d+ (.+) \+ (.+)")
        for column in again[0]:
            m = prefix.fullmatch(column)
            if m:
                asr = SPEECH_IN_SCORES.get(m[2], m[2])
                for r in again:
                    semantic = 100 * float(r[column])
                    answers[m[1]].append(semantic)
                    index[(m[1], asr)].append(0.75 * semantic + 25 * (1 - float(r[f"{m[2]} ASR LLM-WER"])))
    text = [{"name": n, "answers": round(statistics.mean(v), 2), "recordings": len(v)} for n, v in answers.items()]
    text.sort(key=lambda t: -t["answers"])

    direct = defaultdict(list)
    for r in results:
        if r["row"] in used and MODELS.get(r["LLM"]) in native and r["ASR Model"] not in SPEECH:
            direct[MODELS[r["LLM"]]].append(r)
    costs = {}
    if (run / "exact_costs.csv").exists():
        costs = {r["web_url"]: r["price_credits"] for r in rows(run / "exact_costs.csv") if r["price_credits"]}
    price = lambda r: float(r.get("LLM Price (credits)") or costs[r["LLM Run URL"]])
    audio = []
    for name, scores in native.items():
        runs = direct[name]
        if len(runs) != len(scores):
            raise SystemExit(f"{slug}: {name} has {len(scores)} native-audio scores but {len(runs)} runs in results.csv")
        audio.append({"name": name, "answers": round(statistics.mean(scores), 2), "recordings": len(scores),
                      "time": round(statistics.median(float(r["LLM Run Time (s)"]) for r in runs), 3),
                      "cost_usd_per_1000": round(1000 * USD_PER_CREDIT * statistics.mean(price(r) for r in runs), 2),
                      "run": min(runs, key=lambda r: int(r["row"]))["LLM Run URL"]})
    audio.sort(key=lambda a: -a["answers"])

    # The strongest evaluated pair that is not one of the page's chains, for the note under the charts.
    shown = {chain: 100 * score for chain, score, _ in language_eval.summary(page["code"], snap)}
    left_out = [(statistics.mean(v), f"{m} + {a}") for (m, a), v in index.items() if f"{m} + {a}" not in shown]
    missing = None
    if left_out:
        value, name = max(left_out)
        missing = {"name": name, "index": round(value, 2), "rank": 1 + sum(1 for v in shown.values() if v > value)}

    out = data / f"boards-{snap}.json"
    out.write_text(json.dumps({
        "snapshot": snap, "questions": len(used), "pairs_tested": len(index),
        "note": "speech: mean word error rate per recording, in percent (llm_wer forgives spelling and number variants "
                "and is the one the Index uses). text: mean answer score (semantic similarity, 0-100) over every speech "
                "engine. native_audio: the model answers the recording itself; answer score only.",
        "speech": speech, "text": text, "native_audio": audio, "strongest_left_out": missing,
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
