"""The research papers' search and sharing tags, for scripts/prepare_pages.py.

A paper is one Markdown file, src/content/papers/<slug>.md: its details are the TOML front matter between the +++ lines,
its text is the body. Astro renders it at /research/papers/<slug>/ (src/pages/research/papers/[slug]/index.astro), and
the research page links the paper's row to it.
"""

from __future__ import annotations

import csv
import pathlib
import re
import sys
import tomllib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import seo  # noqa: E402
import site_paths  # noqa: E402

CONTENT = site_paths.SRC / "content" / "papers"
RESEARCH = site_paths.source("research")
PAPERS_CSV = RESEARCH / "data" / "Papers.csv"
# The logos the research page shows beside a paper, keyed by the Sheet's `orgs` column (blank = all of them).
ORG_MARKS = {"gooey": "research/assets/gooey-robot.png", "rca": "research/images/orgs/rca.png"}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
          "november", "december"]


def slugify(title: str) -> str:
    """Must stay in step with slugify() in src/pages/research/index.astro."""
    return re.sub(r"[^a-z0-9]+", "-", title.replace("&", " and ").lower()).strip("-")


def papers() -> list[dict]:
    """Every paper's front matter, with its slug and its row in the research page's list (research/data/Papers.csv,
    synced from the Sheet), in that list's order."""
    with PAPERS_CSV.open(encoding="utf-8") as f:
        # joined as the research page joins them: by the `slug` column, or by a slug derived from the row's title
        rows = {(row.get("slug") or "").strip() or slugify(row["title"]): row for row in csv.DictReader(f)}
    files = {p.stem: p for p in CONTENT.glob("*.md")}
    if unlisted := sorted(files.keys() - rows.keys()):
        raise SystemExit(f"ERROR: no row on the research page links to {unlisted}: rename the file in "
                         f"{CONTENT.relative_to(site_paths.REPO)}/, or put its name in the Sheet's `slug` column")
    out = []
    for slug, row in rows.items():
        if slug in files:
            _, front_matter, _ = files[slug].read_text(encoding="utf-8").split("+++\n", 2)
            paper = tomllib.loads(front_matter)
            if paper["pdf"].endswith(".pdf") and not (RESEARCH / paper["pdf"]).is_file():
                raise SystemExit(f"ERROR: {slug}: public/research/{paper['pdf']} does not exist")
            out.append({**paper, "slug": slug, "row": row})
    return out


def iso_month(date: str) -> str | None:
    """'July 2026' -> '2026-07'."""
    m = re.search(r"([A-Za-z]+)\s+(\d{4})", date)
    if m and m.group(1).lower() in MONTHS:
        return f"{m.group(2)}-{MONTHS.index(m.group(1).lower()) + 1:02d}"
    return None


def paper_seo(paper: dict) -> str:
    """Search and sharing tags: share card, ScholarlyArticle and breadcrumbs."""
    slug, title = paper["slug"], paper["title"]
    path = f"research/papers/{slug}"
    authors = paper["authors"]
    byline = ", ".join(a["name"] for a in authors)
    row = paper["row"]
    note, where, date = (row.get(k, "").strip() for k in ("note", "venue", "date"))
    logo = row.get("logo", "").strip()
    logo = f"research/{logo}" if logo and not logo.startswith("http") and (RESEARCH / logo).is_file() else None
    orgs = [o for o in re.split(r"[,;|\s]+", row.get("orgs", "").lower()) if o]
    marks = [f for key, f in ORG_MARKS.items() if not orgs or key in orgs]
    # The panel carries the paper (venue logo, title, authors); the band names where it was presented.
    card = {"eyebrow": "Research paper" + (f" · {date}" if date else ""), "title": note or title,
            "paper": {"logo": logo, "title": title, "byline": byline, "marks": marks}}
    if (RESEARCH / "papers" / slug / "fig-1.jpg").exists():
        card["visual"] = {"kind": "photo", "src": f"research/papers/{slug}/fig-1.jpg"}
    alt = f"{title}, a Gooey.AI research paper by {byline}" + (f", {note}" if note else "") + "."
    image = seo.og_image(path, card, alt)
    article = {
        "@type": "ScholarlyArticle", "@id": seo.url(path) + "#article", "headline": title[:110], "name": title,
        "description": paper["description"], "abstract": paper["abstract"], "url": seo.url(path),
        "mainEntityOfPage": seo.url(path), "inLanguage": "en", "publisher": {"@id": seo.ORG["@id"]},
        "image": {"@type": "ImageObject", "url": image[0], "width": 1200, "height": 630},
        "author": [{"@type": "Person", "name": a["name"],
                    "affiliation": {"@type": "Organization", "name": a["affiliation"]}} for a in authors],
    }
    if "Keywords" in paper["meta"]:
        article["keywords"] = paper["meta"]["Keywords"]
    if note:
        event = {"@type": "PublicationEvent", "name": note}
        if where:
            event["location"] = {"@type": "Place", "name": where}
        if iso_month(date):
            event["startDate"] = iso_month(date)
        article["publication"] = event
    if paper["pdf"].endswith(".pdf"):
        article["associatedMedia"] = {"@type": "MediaObject", "encodingFormat": "application/pdf",
                                      "contentUrl": seo.ASSETS + "research/" + paper["pdf"]}
    graph = [seo.ORG, article, seo.breadcrumbs(path, [("Home", seo.SITE), ("Research", seo.url("research")), (title, None)])]
    # A paper keeps its published title in full: the brand goes on only when it still fits Google's 60 characters.
    page_title = next((t for t in (f"{title} — Gooey.AI Research", f"{title} — Gooey.AI") if len(t) <= seo.TITLE_MAX), title)
    return seo.head(path=path, title=page_title, description=paper["description"], og_title=title, og_type="article",
                    image=image, graph=graph, exact_title=True)
