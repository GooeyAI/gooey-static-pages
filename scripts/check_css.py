#!/usr/bin/env python3
"""Fail when the same CSS rule body is written in two files.

    python3 scripts/check_css.py

It reads every .css file and <style> block under src/, and language/assets/*.css. A body is a rule's set of
declarations, whatever the selector, their order or their spacing; only bodies of 3 or more count. Rules inside an
@media (or other at-rule) block only match rules under the same condition. Shared rules belong in
src/styles/global.css.

BASELINE is the repeats still left. More fails. Fewer passes and says so, so a correct edit to one of two copies, or
two branches that each remove a repeat, can't turn CI red; lower BASELINE then.
"""

from __future__ import annotations

import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402
from check_tokens import blank_comments  # noqa: E402

MIN_DECLARATIONS = 3
BASELINE = 57
# A quoted string or url() is one token, so a brace or semicolon inside it doesn't split a rule.
TOKEN = re.compile(r"""url\([^)]*\)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[{};]|[^{};"'u]+|.""", re.S)


def rules(css: str):
    """(offset, at-rule conditions, selector, declarations) for each {...} block that holds declarations."""
    stack: list[tuple[int, str, list[str]]] = []  # (offset, prelude, declarations) of each open block
    text, start = "", 0
    for m in TOKEN.finditer(blank_comments(css)):
        token = m.group()
        if token not in "{};":
            if not text.strip():
                start = m.start() + len(token) - len(token.lstrip())
            text += token
            continue
        if token == "{":
            stack.append((start, " ".join(text.split()), []))
        elif stack:
            if ":" in text:
                prop, value = text.split(":", 1)
                value = re.sub(r"\s*,\s*", ", ", " ".join(value.split()))
                stack[-1][2].append(f"{prop.strip().lower()}: {value}")
            if token == "}":
                offset, selector, decls = stack.pop()
                if decls:
                    yield offset, tuple(prelude for _, prelude, _ in stack), selector, decls
        text = ""


def stylesheets():
    """(path, offset, css) for each piece of CSS that is checked."""
    assets = sorted((site_paths.REPO / "language" / "assets").glob("*.css"))
    for path in sorted(site_paths.SRC.rglob("*")) + assets:
        if path.suffix == ".css":
            yield path, 0, path.read_text(encoding="utf-8")
        elif path.suffix == ".astro":
            for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", path.read_text(encoding="utf-8"), flags=re.S):
                yield path, m.start(1), m.group(1)


def repeated_bodies() -> list[tuple[tuple[str, ...], frozenset[str], list[str]]]:
    """(conditions, body, places) for each body found in two or more files."""
    found: dict = collections.defaultdict(list)
    for path, start, css in stylesheets():
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(site_paths.REPO).as_posix()
        for offset, conditions, selector, decls in rules(css):
            body = frozenset(decls)
            if len(body) >= MIN_DECLARATIONS:
                line = text.count("\n", 0, start + offset) + 1
                found[conditions, body].append((rel, f"{rel}:{line} {selector}"))
    return [
        (conditions, body, [place for _, place in places])
        for (conditions, body), places in found.items()
        if len({rel for rel, _ in places}) > 1
    ]


def main() -> int:
    repeated = repeated_bodies()
    count = len(repeated)
    if count > BASELINE:
        for conditions, body, places in repeated:
            print(" ".join(conditions), "{ " + "; ".join(sorted(body)) + " }")
            print("".join(f"  {place}\n" for place in places), end="")
        print(
            f"\n{count} rule bodies are repeated across files; {BASELINE} allowed. "
            "Keep one copy, in src/styles/global.css if pages share it."
        )
        return 1
    print(f"ok: {count} rule bodies repeated across files, {BASELINE} allowed")
    if count < BASELINE:
        print(f"BASELINE in scripts/check_css.py can be lowered to {count}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
