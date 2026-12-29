#!/usr/bin/env python3
"""Verify every page carries the MegaMenu (src/components/Header.astro, through BaseLayout).

    npm run build
    python3 scripts/check_site_header.py

It reads every page in dist/. Each must have the menu, and the menu's Login button must hold the first ">Login<" in the
page: the gooey.ai proxy turns the first one into "Hi, <name>". (Prettier can split that text over lines; Header.astro
keeps the button on one line with <!-- prettier-ignore -->.)
"""

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import site_paths  # noqa: E402

ROOT = site_paths.built()
MEGA_HEADER = 'id="megaHeader"'
LOGIN_BUTTON = '<span class="mega-login-text">Login</span>'


def check_page(rel: str, text: str) -> list[str]:
    problems = []
    if MEGA_HEADER not in text:
        problems.append(f"{rel}: has no MegaMenu ({MEGA_HEADER} from src/components/Header.astro); build it on BaseLayout")
    button_at = text.find(LOGIN_BUTTON)
    if button_at == -1 or text.find(">Login<") != button_at + LOGIN_BUTTON.index(">Login<"):
        problems.append(f"{rel}: the first \">Login<\" must be the MegaMenu's Login button ({LOGIN_BUTTON}): the "
                        "gooey.ai proxy swaps the first one for the user's name")
    return problems


def main() -> int:
    pages = sorted(ROOT.rglob("index.html"))
    problems = [p for page in pages
                for p in check_page(page.relative_to(ROOT).as_posix(), page.read_text(encoding="utf-8"))]
    if problems:
        print("\n".join(problems))
        return 1
    print(f"ok: {len(pages)} page(s) carry the MegaMenu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
