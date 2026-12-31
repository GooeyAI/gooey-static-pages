#!/usr/bin/env python3
"""Fail when a built page has lost content.

    npm run build
    python3 scripts/check_content.py
    python3 scripts/check_content.py --update    # accept what the pages hold now, and commit testdata/content.json

For every page in dist/ it compares what is inside <main> (the menu and footer are shared by all pages) with
testdata/content.json: each heading, and the numbers of words, links and images. It fails when a heading is gone, a
count is more than 5% lower, or a page appeared or disappeared. New headings and higher counts pass.

/research draws its lists in the browser from src/data/research.json, so their lengths are stored too, and any fall
fails: each row is one paper, article or profile. Other content drawn in the browser isn't covered.
"""

from __future__ import annotations

import argparse
import collections
import html.parser
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402

STORED = pathlib.Path(__file__).resolve().parent / "testdata" / "content.json"
RESEARCH = site_paths.SRC / "data" / "research.json"
HEADINGS = {f"h{level}" for level in range(1, 7)}
COUNTS = ("words", "links", "images")
ALLOWED_FALL = 5  # percent: rewording, not a lost section


class Main(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.headings: list[str] = []
        self.words = self.links = self.images = 0
        self.in_main = self.hidden = False
        self.heading: list[str] | None = None  # the text of the open heading

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "main":
            self.in_main = True
        if not self.in_main:
            return
        if tag in ("script", "style"):
            self.hidden = True
        elif tag in HEADINGS:
            self.heading = []
        elif tag == "br" and self.heading is not None:
            self.heading.append(" ")
        elif tag == "a" and "href" in dict(attrs):
            self.links += 1
        elif tag == "img":
            self.images += 1
            if self.heading is not None:  # a heading that is a picture, such as a wordmark
                self.heading.append(dict(attrs).get("alt") or "")

    def handle_endtag(self, tag: str) -> None:
        if tag == "main":
            self.in_main = False
        elif tag in ("script", "style"):
            self.hidden = False
        elif tag in HEADINGS and self.heading is not None:
            self.headings.append(f"{tag}: {' '.join(''.join(self.heading).split())}")
            self.heading = None

    def handle_data(self, data: str) -> None:
        if not self.in_main or self.hidden:
            return
        self.words += len(data.split())
        if self.heading is not None:
            self.heading.append(data)


def read_page(text: str) -> dict:
    main = Main()
    main.feed(text)
    main.close()
    return {"headings": main.headings, "words": main.words, "links": main.links, "images": main.images}


def read_site(site: pathlib.Path) -> dict[str, dict]:
    pages = {page.parent.relative_to(site).as_posix(): read_page(page.read_text(encoding="utf-8"))
             for page in site.rglob("index.html")}
    if "research" in pages:
        data = json.loads(RESEARCH.read_text(encoding="utf-8"))
        pages["research"]["lists"] = {name: len(rows) for name, rows in data.items() if isinstance(rows, list)}
    return pages


def compare(stored: dict[str, dict], found: dict[str, dict]) -> list[str]:
    problems = [f"/{route}: the page is gone" for route in sorted(stored.keys() - found.keys())]
    problems += [f"/{route}: a new page" for route in sorted(found.keys() - stored.keys())]
    for route in sorted(stored.keys() & found.keys()):
        old, new = stored[route], found[route]
        lost = collections.Counter(old["headings"]) - collections.Counter(new["headings"])
        problems += [f'/{route}: lost heading "{heading}"' for heading in lost.elements()]
        problems += [f"/{route}: {count} fell from {old[count]} to {new[count]}" for count in COUNTS
                     if new[count] * 100 < old[count] * (100 - ALLOWED_FALL)]
        for name, length in old.get("lists", {}).items():
            now = new.get("lists", {}).get(name, 0)
            if now < length:
                problems.append(f"/{route}: the {name} list fell from {length} to {now}")
    return problems


def unstored_headings(stored: dict[str, dict], found: dict[str, dict]) -> int:
    """Headings on stored pages that aren't stored, so losing them again would pass."""
    return sum((collections.Counter(found[route]["headings"]) - collections.Counter(stored[route]["headings"])).total()
               for route in stored.keys() & found.keys())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--update", action="store_true", help="store what the built pages hold now")
    args = ap.parse_args()
    found = read_site(site_paths.built())
    if args.update:
        STORED.write_text(json.dumps(found, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"ok: stored the content of {len(found)} page(s) in {STORED.relative_to(site_paths.REPO)}")
        return 0
    stored = json.loads(STORED.read_text(encoding="utf-8"))
    problems = compare(stored, found)
    if new := unstored_headings(stored, found):
        print(f"note: {new} new heading(s) aren't stored yet; --update stores them")
    if problems:
        print("\n".join(problems))
        print("If this is meant, accept it with: python3 scripts/check_content.py --update")
        return 1
    print(f"ok: {len(found)} page(s) keep their headings, words, links and images")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
