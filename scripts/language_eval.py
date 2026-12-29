"""A language's evaluation results, as the page builders read them.

The evaluator CSV (every question, answer, score and run link) is private: it is never committed. scripts/
build_language_data.py keeps a copy in private-data/ (gitignored) and writes the part the pages show to
language/data/<code>/evaluation-<snapshot>.json, which is committed and served:

    questions      how many recordings each chain answered
    question_set   a fingerprint of the questions' text, to tell whether two snapshots asked the same ones
    chains         each chain's score (0-1) and median response time in seconds
    hero           the recording the hero voice note plays (hero.voice.question in the content file, else the first)
    samples        the sample cards' questions: the expert transcript, and every chain's answer, score, time and run

So a build, and CI, need no CSV. The snapshots published before December 2026 have no such file: they are read from
the CSVs committed then (summary-<snapshot>.csv, and evaluation-latest.csv or evaluation-<snapshot>.csv). LEGACY_CSVS
lists those; check_language_pages.py fails on any other CSV in language/data/.
"""

from __future__ import annotations

import csv
import functools
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "language" / "data"
PRIVATE = ROOT / "private-data" / "language"
csv.field_size_limit(10**8)

# CSVs published before the evaluator CSV became private. Don't add to this list.
LEGACY_CSVS = {
    "kinyarwanda-2026-08-30.csv",
    "hau/evaluation-2026-08-30.csv", "hau/summary-2026-08-30.csv",
    "kik/evaluation-latest.csv", "kik/summary-2026-08-30.csv",
    "kin/evaluation-2026-01-12.csv", "kin/evaluation-latest.csv",
    "kin/summary-2026-01-12.csv", "kin/summary-2026-08-30.csv",
    "swa/evaluation-2026-08-30.csv", "swa/summary-2026-08-30.csv",
}


def read_csv(path: pathlib.Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def json_path(code: str, snapshot: str) -> pathlib.Path:
    return DATA / code / f"evaluation-{snapshot}.json"


def private_csv(code: str, snapshot: str) -> pathlib.Path:
    """Where the evaluator CSV is kept on this computer."""
    return PRIVATE / code / f"evaluation-{snapshot}.csv"


def raw_rows(code: str, snapshot: str) -> list[dict]:
    """The evaluator CSV's rows, for the scripts that prepare data (never needed to build the pages)."""
    for path in (private_csv(code, snapshot), DATA / code / f"evaluation-{snapshot}.csv", DATA / code / "evaluation-latest.csv"):
        if path.exists() and not (path.name == "evaluation-latest.csv" and json_path(code, snapshot).exists()):
            return read_csv(path)
    raise SystemExit(f"{code}: this script needs the evaluator CSV, which is not in the repository. "
                     f"Save it as {private_csv(code, snapshot).relative_to(ROOT)}")


# ------------------------------------------------------------------------------------- from the evaluator CSV

def by_id(rows: list[dict]) -> dict[int, dict]:
    """Rows by question number. A question left out of the evaluation leaves a gap in the IDs."""
    return {int(r["ID"]) if (r.get("ID") or "").isdigit() else n: r for n, r in enumerate(rows, 1)}


def chain_columns(rows: list[dict], lang: str) -> dict[int, str]:
    """Chain index in the CSV's columns -> the chain's name there."""
    found = (re.fullmatch(r"\((\d+) (.+?) - %s\) Run URL" % re.escape(lang), c) for c in rows[0])
    return {int(m.group(1)): m.group(2) for m in found if m}


def score_column(rows: list[dict], i: int) -> str:
    """A language whose Index is an overall score has "Overall Score" columns; the others score semantic similarity."""
    for start in (f"Overall Score - Output Text - {i} ", f"Compare Semantics Similarity - Output Text - {i} "):
        col = next((c for c in rows[0] if c.startswith(start)), None)
        if col:
            return col
    raise SystemExit(f"chain {i} has no score column in the evaluator CSV")


def plain_answer(text: str) -> str:
    """An answer as the cards show it: no model reasoning, no echoed transcript line, no markdown bold."""
    text = text.strip()
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip() or text
    text = re.sub(r'^🎧:\s*"[^"]*"\s*', "", text).strip() or text
    return text.replace("**", "")


def expert_text(row: dict) -> str:
    return (row.get("Prompt_Target") or row.get("Question_Target") or "").strip()


def question_set(rows: list[dict]) -> str | None:
    col = next((k for k in ("Prompt_Target", "Question_Target", "Prompt_Source", "Prompt") if rows and k in rows[0]), None)
    if not col:
        return None
    return hashlib.sha256("\n".join(sorted({r[col].strip() for r in rows})).encode()).hexdigest()[:16]


def extract(rows: list[dict], lang: str, sample_questions: list[int], hero_question: int) -> dict:
    """The hero, samples and question_set parts of evaluation-<snapshot>.json."""
    ids, names = by_id(rows), chain_columns(rows, lang)
    if hero_question not in ids:
        raise SystemExit(f"{lang}: hero.voice.question {hero_question} is not in the evaluation")
    hero = ids[hero_question]
    samples = []
    for q in sample_questions:
        row = ids[q]
        samples.append({"question": q, "expert": expert_text(row), "answers": [
            {"chain": name, "answer": plain_answer(row[f"({i} {name} - {lang}) Output Text"]),
             "score": round(float(row[score_column(rows, i)]) * 100),
             "runtimeSeconds": float(row[f"({i} {name} - {lang}) Run Time"]),
             "runUrl": row[f"({i} {name} - {lang}) Run URL"]} for i, name in names.items()]})
    return {"questions": len(rows), "question_set": question_set(rows),
            "hero": {"question": hero_question, "audio": hero.get("input_audio", ""), "text": expert_text(hero),
                     "english": (hero.get("question") or hero.get("Prompt_Source") or hero.get("Question_Source") or "").strip()},
            "samples": samples}


# ----------------------------------------------------------------------------------------- for the builders

def summary(code: str, snapshot: str) -> list[tuple[str, float, float]]:
    """(chain, score 0-1, median seconds) for every chain of a snapshot, in the evaluation's order."""
    path = json_path(code, snapshot)
    if path.exists():
        return [(c["chain"], c["score"], c["seconds"]) for c in json.loads(path.read_text(encoding="utf-8"))["chains"]]
    with (DATA / code / f"summary-{snapshot}.csv").open(encoding="utf-8", newline="") as f:
        rows = csv.DictReader([l for l in f if not l.startswith("#") and l.strip()])
        return [(r["Workflow"].strip(), float(r["Accuracy (mean)"]), float(r["Latency (median)"])) for r in rows]


def is_private(page: dict) -> bool:
    """Whether the page's evaluator CSV is unpublished."""
    return json_path(page["code"], page["snapshot"]).exists()


@functools.lru_cache(maxsize=None)
def _evaluation(code: str, snapshot: str, lang: str, hero_question: int) -> dict:
    path = json_path(code, snapshot)
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["hero"]["question"] != hero_question:
            raise SystemExit(f"{path.relative_to(ROOT)} has recording {data['hero']['question']} for the hero voice note, "
                             f"not hero.voice.question {hero_question}: run scripts/build_language_data.py --refresh {code}")
        return data
    samples = json.loads((DATA / code / "samples.json").read_text(encoding="utf-8"))["samples"]
    return extract(raw_rows(code, snapshot), lang, [s["questionNumber"] for s in samples], hero_question)


def evaluation(page: dict) -> dict:
    """What the page shows from its current evaluation (see the top of this file)."""
    return _evaluation(page["code"], page["snapshot"], page["lang"], page["hero"].get("voice", {}).get("question", 1))


def sample(page: dict, question: int) -> dict:
    found = next((s for s in evaluation(page)["samples"] if s["question"] == question), None)
    if not found:
        raise SystemExit(f"{page['slug']}: question {question} is in samples.json but not in evaluation-{page['snapshot']}.json")
    return found


def asked_same_questions(page: dict, snapshot: str) -> bool:
    """Whether an archived snapshot asked the same questions as the current one; False when that can't be checked."""
    now = evaluation(page)["question_set"]
    path = json_path(page["code"], snapshot)
    if path.exists():
        then = json.loads(path.read_text(encoding="utf-8"))["question_set"]
    else:
        old = DATA / page["code"] / f"evaluation-{snapshot}.csv"
        then = question_set(read_csv(old)) if old.exists() else None
    return now is not None and now == then
