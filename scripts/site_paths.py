"""Where the site's files are kept in this repo, and where the built site is.

`npm run build` (Astro, see README.md) writes the site to dist/:

    src/pages/<route>/   the pages (index.astro)
    public/<route>/      their assets, copied as they are
    language/, models/   the generated Astro pages' assets, data and share images, copied by astro.config.mjs, without
                         language/_src/

So research/index.html is built from src/pages/research/index.astro, and research/pdf/... is kept in public/, but language/... and models/... are kept at the repo root. Builders write to
source(path). Checks of what the site serves read built(), so run `npm run build` before them.
"""

from __future__ import annotations

import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = REPO / "public"
SRC = REPO / "src"
ASTRO_PAGES = SRC / "pages"
PREPARED = SRC / "data" / "prepared"  # scripts/prepare_pages.py's output, one file per generated page
CONTENT = SRC / "content"  # Markdown, one file per page, at the same path as the page's prepared file
DIST = REPO / "dist"
AT_REPO_ROOT = ("language", "models")  # served folders kept at the repo root, not in public/
NOT_SERVED = REPO / "language" / "_src"


def source(path: str) -> pathlib.Path:
    """The repo file behind a served path: 'research/index.html' -> public/research/index.html, or
    src/pages/research/index.astro if that page is built with Astro."""
    path = path.strip("/")
    astro = (ASTRO_PAGES / path).with_suffix(".astro")
    if path.endswith("index.html") and astro.is_file():
        return astro
    return (REPO if path.split("/", 1)[0] in AT_REPO_ROOT else PUBLIC) / path


def served(file: pathlib.Path) -> list[str]:
    """The served paths a repo file ends up in (the inverse of source()): its own for a page or asset, its page for a
    prepared data or Markdown file, a top-level page's own for its components (src/components/<page>/) and stylesheet
    (src/styles/pages/<page>.css), every Astro page's for a file they share (any other layout, component or style, or
    src/data/seo.json), none if the site doesn't serve it."""
    file = file.resolve()
    if PUBLIC in file.parents:
        return [file.relative_to(PUBLIC).as_posix()]
    if ASTRO_PAGES in file.parents:
        return _built_by(file) if file.suffix == ".astro" and file.is_file() else []  # a deleted page builds nothing
    if PREPARED in file.parents:
        return [_fill(route, file) for route in _routes() if _prepared_kind(route) == _kind(file)]
    if CONTENT in file.parents:
        return served((PREPARED / file.relative_to(CONTENT)).with_suffix(".json"))
    if SRC in file.parents:
        if page := _owner(file):
            return _built_by(page)
        return [page for route in _routes() for page in _built_by(route)]
    if REPO in file.parents and NOT_SERVED not in file.parents:
        rel = file.relative_to(REPO)
        if rel.parts[0] in AT_REPO_ROOT:
            return [rel.as_posix()]
    return []


def _owner(file: pathlib.Path, pages: pathlib.Path = ASTRO_PAGES) -> pathlib.Path | None:
    """The top-level page a component or stylesheet in src/ belongs to by its path, if there is one."""
    parts = file.relative_to(SRC).parts
    if parts[0] == "components" and len(parts) > 2:
        name = parts[1]
    elif parts[:2] == ("styles", "pages") and len(parts) == 3:
        name = file.stem
    else:
        return None
    page = pages / name / "index.astro"
    # beside a [param] route, as in pages/language/, the folder's files are that route's too
    if not page.is_file() or any(child.name.startswith("[") for child in page.parent.iterdir()):
        return None
    return page


def _routes() -> list[pathlib.Path]:
    return sorted(ASTRO_PAGES.rglob("*.astro"))


def _kind(data: pathlib.Path) -> str:
    return data.relative_to(PREPARED).parts[0]


def _prepared_kind(route: pathlib.Path) -> str | None:
    """The folder of src/data/prepared/ a dynamic route (one with [params]) builds its pages from; None for a static
    page."""
    if "[" not in route.as_posix():
        return None
    found = re.search(r"data/prepared/([\w-]+)/", route.read_text(encoding="utf-8"))
    if not found:
        sys.exit(f"{route.relative_to(REPO)}: a dynamic route must read its pages from src/data/prepared/<kind>/")
    return found.group(1)


def _fill(route: pathlib.Path, data: pathlib.Path) -> str:
    """The page a route builds from one prepared file: its [params] are the file's path below the kind's folder, in
    order (ai-agent/kinyarwanda.json -> kinyarwanda)."""
    values = iter(data.relative_to(PREPARED / _kind(data)).with_suffix("").parts)
    return re.sub(r"\[[^/\]]+\]", lambda _: next(values), route.relative_to(ASTRO_PAGES).with_suffix(".html").as_posix())


def _built_by(route: pathlib.Path) -> list[str]:
    """The served paths an Astro page file builds: one for a static page, one per prepared file for a dynamic route."""
    kind = _prepared_kind(route)
    if kind is None:
        return [route.relative_to(ASTRO_PAGES).with_suffix(".html").as_posix()]
    return [_fill(route, data) for data in sorted((PREPARED / kind).rglob("*.json"))]


def built() -> pathlib.Path:
    """dist/, or exit if the site hasn't been built."""
    if not DIST.is_dir():
        sys.exit("dist/ does not exist: run `npm run build` first (this check reads the built site)")
    return DIST
