#!/usr/bin/env python3
"""Regression tests for the figures the pages compute: python3 scripts/test_calculations.py."""

import json
import pathlib
import unittest

import build_model_ecocost as eco
from build_language_pages import js_round, money
from build_model_pages import and_join, competition_rank, rank_phrase

# shared with test_ecocost_format.mjs: the slider's JavaScript must format as the page was built
CASES = json.loads((pathlib.Path(__file__).parent / "testdata" / "ecocost_format.json").read_text(encoding="utf-8"))


class RankTests(unittest.TestCase):
    def test_tied_values_share_a_rank_and_the_next_one_is_skipped(self):
        self.assertEqual(competition_rank([90, 85, 85, 70], 85, False), 2)
        self.assertEqual(competition_rank([90, 85, 85, 70], 70, False), 4)

    def test_lower_is_better(self):
        self.assertEqual(competition_rank([1.2, 3.4], 1.2, True), 1)

    def test_phrase_says_when_tied(self):
        self.assertEqual(rank_phrase(2, [90, 85, 85], 85), "#2 of 3, tied")
        self.assertEqual(rank_phrase(1, [90, 85, 85], 90), "#1 of 3")


class FormatTests(unittest.TestCase):
    def test_halves_round_up(self):
        self.assertEqual(js_round(84.5), 85)  # Python's round() gives 84

    def test_money_drops_cents_from_a_thousand(self):
        self.assertEqual(money(999.994), "$999.99")
        self.assertEqual(money(1000), "$1,000")

    def test_and_join(self):
        self.assertEqual(and_join(["a"]), "a")
        self.assertEqual(and_join(["a", "b", "c"]), "a, b and c")


class EcoCostFormatTests(unittest.TestCase):
    def test_shared_cases(self):
        functions = {"amount": eco.amt, "span": eco.span, "duration": eco.duration, "duration_span": eco.duration_span}
        self.assertTrue(CASES, "testdata/ecocost_format.json has no cases")
        for case in CASES:
            with self.subTest(fn=case["fn"], args=case["args"]):
                self.assertEqual(functions[case["fn"]](*case["args"]), case["expected"])


if __name__ == "__main__":
    unittest.main()
