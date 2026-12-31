#!/usr/bin/env python3
"""Regression tests for site_paths.served(), which check_links.py --base uses to find the pages a change touched:
python3 scripts/test_site_paths.py."""

import pathlib
import tempfile
import unittest

from site_paths import REPO, SRC, _owner, served


class ServedTests(unittest.TestCase):
    def test_dynamic_route_gives_the_pages_it_builds(self):
        pages = served(REPO / "src/pages/language/[slug]/ai-agent/index.astro")
        self.assertIn("language/kinyarwanda/ai-agent/index.html", pages)
        self.assertFalse([p for p in pages if "[" in p])

    def test_prepared_data_gives_its_own_page(self):
        self.assertEqual(served(REPO / "src/data/prepared/language/kinyarwanda.json"),
                         ["language/kinyarwanda/index.html"])
        # a route with two [params] takes them from the file's path, in order
        self.assertEqual(served(REPO / "src/data/prepared/model/kimi-k3/hausa.json"),
                         ["models/kimi-k3/hausa/index.html"])

    def test_markdown_gives_its_own_page(self):
        slug = "ai-across-cultures-shaping-ai"
        self.assertEqual(served(REPO / f"src/content/papers/{slug}.md"), [f"research/papers/{slug}/index.html"])

    def test_shared_component_gives_built_pages(self):
        pages = served(REPO / "src/components/Footer.astro")
        self.assertIn("language/swahili/index.html", pages)
        self.assertIn("ecocost/index.html", pages)
        self.assertFalse([p for p in pages if "[" in p])

    def test_page_component_and_stylesheet_give_that_page_alone(self):
        for path in ("src/components/sovereignty/Hero.astro", "src/styles/pages/sovereignty.css"):
            self.assertEqual(served(REPO / path), ["sovereignty/index.html"], path)
        # research/papers/[slug] is a section of its own, so /research keeps its files
        self.assertEqual(served(REPO / "src/components/research/Vision.astro"), ["research/index.html"])

    def test_folder_without_a_page_of_its_name_is_shared(self):
        for path in ("src/components/language/Faq.astro", "src/styles/pages/no-such-page.css", "src/styles/global.css"):
            self.assertIn("ecocost/index.html", served(REPO / path), path)

    def test_folder_with_a_dynamic_route_is_shared_even_with_a_page_of_its_name(self):
        with tempfile.TemporaryDirectory() as folder:
            pages = pathlib.Path(folder)
            for route in ("language/index.astro", "language/[slug]/index.astro"):
                (pages / route).parent.mkdir(parents=True, exist_ok=True)
                (pages / route).touch()
            self.assertIsNone(_owner(SRC / "components/language/Faq.astro", pages))

    def test_deleted_page_gives_nothing(self):
        self.assertEqual(served(REPO / "src/pages/no-such-page/index.astro"), [])


if __name__ == "__main__":
    unittest.main()
