#!/usr/bin/env python3
"""Regression tests for import_evaluation.py, on a made-up CSV: python3 scripts/test_import_evaluation.py."""

import csv
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import import_evaluation as ie

LANG = "Testish"
CHAINS = {1: "Alpha", 2: "Beta"}
# per chain: one score and one run time per question; each mean differs from its median
SCORES = {1: [0.2, 0.3, 0.7], 2: [0.9, 0.8, 0.4]}
SECONDS = {1: [1.0, 2.0, 9.0], 2: [4.0, 5.0, 30.0]}


def col(i, suffix):
    return f"({i} {CHAINS[i]} - {LANG}) {suffix}"


def score_col(i):
    return f"Overall Score - Output Text - {i} {CHAINS[i]} - {LANG}"


def made_up_rows():
    rows = []
    for q in range(3):
        row = {"Prompt_Target": f"invented question {q + 1}"}
        for i in CHAINS:
            row[col(i, "Run URL")] = f"run-{i}-{q + 1}"
            row[col(i, "Output Text")] = f"invented answer {i}-{q + 1}"
            row[col(i, "Run Time")] = SECONDS[i][q]
            row[score_col(i)] = SCORES[i][q]
        rows.append(row)
    return rows


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        patch = mock.patch.object(ie, "DATA", self.tmp / "data")
        patch.start()
        self.addCleanup(patch.stop)
        (self.tmp / "data" / "xxx").mkdir(parents=True)

    def run_import(self, rows, rescore=False):
        path = self.tmp / "2000-01-01.csv"
        with path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        out = ie.import_csv(path, "xxx", LANG, "2000-01-01", {2}, rescore)
        return json.loads(out.read_text(encoding="utf-8"))

    def figures(self, doc):
        return [(c["name"], c["accuracy"], c["latency"]) for c in doc["chains"]]

    def assert_stops(self, rows, *named):
        with self.assertRaises(SystemExit) as stop:
            self.run_import(rows)
        for text in named:
            self.assertIn(text, str(stop.exception))
        self.assertEqual(list((self.tmp / "data" / "xxx").iterdir()), [])

    def test_accuracy_is_the_mean_and_latency_the_median(self):
        doc = self.run_import(made_up_rows())
        self.assertEqual(self.figures(doc), [("Alpha", 0.4, 2.0), ("Beta", 0.7, 5.0)])
        self.assertEqual(doc["questions"], 3)

    def test_rows_hold_only_the_shown_questions(self):
        doc = self.run_import(made_up_rows())
        self.assertEqual([r["question"] for r in doc["rows"]], [2])
        self.assertEqual([a["text"] for a in doc["rows"][0]["answers"]], ["invented answer 1-2", "invented answer 2-2"])

    def test_published_scores_stay_until_rescore(self):
        rows = made_up_rows()
        published = self.figures(self.run_import(rows))
        for row in rows:
            row[score_col(1)] = 1.0
        self.assertEqual(self.figures(self.run_import(rows)), published)
        self.assertEqual(self.figures(self.run_import(rows, rescore=True))[0], ("Alpha", 1.0, 2.0))

    def test_blank_score_stops(self):
        rows = made_up_rows()
        rows[2][score_col(2)] = " "
        self.assert_stops(rows, score_col(2), "question 3")

    def test_blank_run_time_stops(self):
        rows = made_up_rows()
        rows[0][col(1, "Run Time")] = ""
        self.assert_stops(rows, col(1, "Run Time"), "question 1")

    def test_score_or_run_time_that_is_no_number_stops(self):
        for column in (score_col(2), col(1, "Run Time")):
            for value in ("nan", "inf", "-Infinity", "N/A"):
                with self.subTest(column=column, value=value):
                    rows = made_up_rows()
                    rows[1][column] = value
                    self.assert_stops(rows, column, "question 2")

    def test_missing_column_stops(self):
        for column in (col(2, "Run Time"), col(2, "Output Text"), score_col(2)):
            with self.subTest(column=column):
                rows = made_up_rows()
                for row in rows:
                    del row[column]
                # the importer can't know the rest of a missing score column's name, so it gives the start of it
                self.assert_stops(rows, column.removesuffix(f" {CHAINS[2]} - {LANG}"))


if __name__ == "__main__":
    unittest.main()
