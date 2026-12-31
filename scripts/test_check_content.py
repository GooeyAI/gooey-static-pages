#!/usr/bin/env python3
"""Regression tests for check_content.py: python3 scripts/test_check_content.py."""

import unittest

import check_content as cc


def page(headings=("h1: Title",), words=100, links=100, images=100):
    return {"headings": list(headings), "words": words, "links": links, "images": images}


class ReadTests(unittest.TestCase):
    def test_counts_only_what_is_shown_inside_main(self):
        html = """<header><h2>Menu</h2><a href="/">Home</a></header>
            <main><h2>Two<br>lines <em>here</em></h2><p>one two</p><a href="#x">three</a><img src="a.png">
            <script>var not_counted = 1;</script><style>p { color: red }</style></main>
            <footer><p>footer words</p><img src="b.png"></footer>"""
        self.assertEqual(cc.read_page(html),
                         {"headings": ["h2: Two lines here"], "words": 6, "links": 1, "images": 1})

    def test_a_heading_that_is_an_image_is_named_by_its_alt_text(self):
        html = '<main><h1>\n  <img src="a.png" alt="LokaLibrary">\n</h1></main>'
        self.assertEqual(cc.read_page(html)["headings"], ["h1: LokaLibrary"])


class CompareTests(unittest.TestCase):
    def problems(self, stored, found):
        return cc.compare({"a": stored}, {"a": found})

    def test_lost_heading(self):
        found = self.problems(page(["h1: Title", "h2: Labs"]), page(["h1: Title"]))
        self.assertEqual(found, ['/a: lost heading "h2: Labs"'])

    def test_lost_one_of_two_equal_headings(self):
        found = self.problems(page(["h3: Voice", "h3: Voice"]), page(["h3: Voice"]))
        self.assertEqual(found, ['/a: lost heading "h3: Voice"'])

    def test_a_count_may_fall_by_5_percent_and_no_more(self):
        for count in ("words", "links", "images"):
            with self.subTest(count=count):
                self.assertEqual(self.problems(page(), page(**{count: 95})), [])
                self.assertEqual(self.problems(page(), page(**{count: 94})), [f"/a: {count} fell from 100 to 94"])

    def test_new_headings_and_rising_counts_pass(self):
        self.assertEqual(self.problems(page(), page(["h1: Title", "h2: New"], 200, 200, 200)), [])

    def test_a_list_may_grow_but_not_shrink(self):
        stored = page() | {"lists": {"papers": 100}}
        self.assertEqual(self.problems(stored, page() | {"lists": {"papers": 101}}), [])
        self.assertEqual(self.problems(stored, page() | {"lists": {"papers": 99}}),
                         ["/a: the papers list fell from 100 to 99"])
        self.assertEqual(self.problems(stored, page()), ["/a: the papers list fell from 100 to 0"])

    def test_counts_the_headings_that_are_not_stored(self):
        stored = {"a": page(["h1: Title"])}
        found = {"a": page(["h1: Title", "h1: Title", "h2: New"])}
        self.assertEqual(cc.unstored_headings(stored, found), 2)

    def test_removed_and_added_pages(self):
        self.assertEqual(cc.compare({"a": page(), "b": page()}, {"a": page()}), ["/b: the page is gone"])
        self.assertEqual(cc.compare({"a": page()}, {"a": page(), "b": page()}), ["/b: a new page"])


if __name__ == "__main__":
    unittest.main()
