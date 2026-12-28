#!/usr/bin/env python3
"""Write a language's leaderboard data (language/data/<code>/boards-<snapshot>.json) from its evaluation results.

    python3 scripts/build_language_boards.py <evaluation run folder> <slug>

The run folder is one language's output of the speech x LLM evaluation and needs three files:
weighted_scores.csv (one score per answer), llm_wer.csv (word error rate per recording) and results.csv (run links,
times and prices). A language whose boards file exists gets the leaderboard layout (language/_src/body-boards.tmpl):
best speech recognition, best text models, best native audio, then the chains on the page.

Only measured results are written. A board with no run behind it (typed questions, live calls) is left out of the file
and so off the page. Recordings outside the page's own evaluation CSV (an excluded question) are left out too.
"""

from __future__ import annotations

import csv
import json
import pathlib
import statistics
import sys
from collections import defaultdict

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
    if len(argv) != 2:
        raise SystemExit(__doc__)
    run, slug = pathlib.Path(argv[0]), argv[1]
    page = json.loads((LANG / "_src" / slug / "page.json").read_text())
    data, snap = LANG / "data" / page["code"], page["snapshot"]
    used = {r["ID"] for r in rows(data / f"evaluation-{snap}.csv")}
    if len(used) != page["questions"]:
        raise SystemExit(f"{slug}: page.json says {page['questions']} questions, evaluation-{snap}.csv has {len(used)}")

    wer = defaultdict(list)
    for r in rows(run / "llm_wer.csv"):
        if r["row"] in used:
            wer[SPEECH[r["ASR Model"]]].append((float(r["ASR WER"]), float(r["ASR LLM-WER"])))
    speech = [{"name": n, "wer": round(100 * statistics.mean(w for w, _ in v), 2),
               "llm_wer": round(100 * statistics.mean(l for _, l in v), 2), "recordings": len(v)} for n, v in wer.items()]
    speech.sort(key=lambda s: s["wer"])

    answers, index, native = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows(run / "weighted_scores.csv"):
        if r["row"] not in used:
            continue
        semantic = 100 * float(r["Semantic Score (0-1)"])
        if r["ASR Model"] == RAW_AUDIO:
            native[r["LLM"]].append(semantic)
        else:
            answers[r["LLM"]].append(semantic)
            asr = SPEECH_IN_SCORES.get(r["ASR Model"], r["ASR Model"])
            index[(r["LLM"], asr)].append(float(r["Overall Score (/100)"]))
    text = [{"name": n, "answers": round(statistics.mean(v), 2), "recordings": len(v)} for n, v in answers.items()]
    text.sort(key=lambda t: -t["answers"])

    direct = defaultdict(list)
    for r in rows(run / "results.csv"):
        if r["row"] in used and MODELS.get(r["LLM"]) in native and r["ASR Model"] not in SPEECH:
            direct[MODELS[r["LLM"]]].append(r)
    audio = []
    for name, scores in native.items():
        runs = direct[name]
        if len(runs) != len(scores):
            raise SystemExit(f"{slug}: {name} has {len(scores)} native-audio scores but {len(runs)} runs in results.csv")
        audio.append({"name": name, "answers": round(statistics.mean(scores), 2), "recordings": len(scores),
                      "time": round(statistics.median(float(r["LLM Run Time (s)"]) for r in runs), 3),
                      "cost_usd_per_1000": round(1000 * USD_PER_CREDIT * statistics.mean(float(r["LLM Price (credits)"]) for r in runs), 2),
                      "run": min(runs, key=lambda r: int(r["row"]))["LLM Run URL"]})
    audio.sort(key=lambda a: -a["answers"])

    # The strongest evaluated pair that is not one of the page's chains, for the note under the charts.
    with (data / f"summary-{snap}.csv").open(encoding="utf-8", newline="") as f:
        shown = {r["Workflow"]: 100 * float(r["Accuracy (mean)"]) for r in csv.DictReader(l for l in f if not l.startswith("#"))}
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
