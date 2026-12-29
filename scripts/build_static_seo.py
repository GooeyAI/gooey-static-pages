#!/usr/bin/env python3
"""Search and sharing tags for the top-level pages (sovereignty, ecocost, research, lokalibrary, ...).

    python3 scripts/build_static_seo.py            # rewrite src/data/seo.json
    python3 scripts/build_static_seo.py --check    # fail if it is stale, or a page has no entry

The tags come from scripts/static_seo.json, by the same code as the generated pages (scripts/seo.py): title,
description, canonical gooey.ai URL, Open Graph and X tags, icons, JSON-LD and a 1200x630 share card. They are written
to src/data/seo.json under the page's folder name, and src/components/Seo.astro renders them. Edit the config, not
seo.json.

A new top-level page must be added to static_seo.json (the --check fails until it is). Its entry:

    name          short name for breadcrumbs ("EcoCost")
    title         at most 60 characters, ending " — Gooey.AI" when that fits
    description   120-155 characters
    type          "Article" (a paper, proposal or essay), "WebPage", or "CollectionPage" (a hub)
    section, published, updated, authors [[name, url], ...]     Articles: label, ISO dates, bylines
    parent        [name, folder] when the page sits under another one (sovereignty under research)
    list          "papers": the hub lists the research paper pages (research only)
    card          {"eyebrow", "title", and "banner": image path (3:1 shows whole; "position" to aim a crop)
                   or "wall": "venues" for the research venue logos}
    image_alt     what the share card shows, for screen readers and the og:image:alt tag

After editing, run this script, then python3 scripts/build_og_images.py to render any changed card.
"""

from __future__ import annotations

import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_papers  # noqa: E402
import seo  # noqa: E402
import site_paths  # noqa: E402

CONFIG = site_paths.REPO / "scripts" / "static_seo.json"
SEO_DATA = site_paths.SRC / "data" / "seo.json"


def venues() -> list[str]:
    """Local venue logos from the research page's own list (research/data/Papers.csv), in list order."""
    out = []
    with site_paths.source("research/data/Papers.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            logo = (row.get("logo") or "").strip()
            if row.get("hidden", "").strip() or not logo or logo.startswith("http"):
                continue
            path = f"research/{logo}"
            if site_paths.source(path).is_file() and path not in out:
                out.append(path)
    return out


def paper_pages() -> list[dict]:
    """The research paper pages, in the order the research page lists them."""
    return [{"@type": "ListItem", "position": i + 1, "name": p["title"], "url": seo.url(f"research/papers/{p['slug']}")}
            for i, p in enumerate(build_papers.papers())]


def card_for(c: dict) -> dict:
    card = {"eyebrow": c["eyebrow"], "title": c["title"]}
    if c.get("banner"):
        card["visual"] = {"kind": "banner", "src": c["banner"], **({"position": c["position"]} if c.get("position") else {})}
    if c.get("wall") == "venues":
        card["wall"] = {"label": "Papers and talks at", "logos": venues()[:9],
                        "byline": "Gooey.AI with the Royal College of Art",
                        "marks": ["research/assets/gooey-robot.png", "research/images/orgs/rca.png"]}
    return card


def tags(folder: str, p: dict) -> str:
    image = seo.og_image(folder, card_for(p["card"]), p["image_alt"])
    u = seo.url(folder)
    short = p["title"].removesuffix(" — Gooey.AI")
    trail = [("Home", seo.SITE)] + ([(p["parent"][0], seo.url(p["parent"][1]))] if p.get("parent") else []) + [(p["name"], None)]
    graph = [seo.ORG]
    if p["type"] == "Article":
        art = {"@type": "Article", "@id": u + "#article", "headline": short, "description": p["description"], "url": u,
               "mainEntityOfPage": u, "inLanguage": "en", "publisher": {"@id": seo.ORG["@id"]},
               "image": {"@type": "ImageObject", "url": image[0], "width": 1200, "height": 630},
               "author": ([{"@type": "Person", "name": n, "url": link} for n, link in p["authors"]] if p.get("authors")
                          else {"@id": seo.ORG["@id"]})}
        for key, prop in (("section", "articleSection"), ("published", "datePublished"), ("updated", "dateModified")):
            if p.get(key):
                art[prop] = p[key]
        graph.append(art)
    else:
        page = seo.webpage(folder, p["title"], p["description"], image, kind=p["type"])
        if p.get("list") == "papers":
            page["mainEntity"] = {"@type": "ItemList", "itemListElement": paper_pages()}
        graph.append(page)
    graph.append(seo.breadcrumbs(folder, trail))
    article = {"section": p.get("section"), "published": p.get("published"), "modified": p.get("updated")}
    return seo.head(path=folder, title=p["title"], description=p["description"], og_title=short,
                    og_type="article" if p["type"] == "Article" else "website", image=image, graph=graph,
                    article=article if p["type"] == "Article" else None).strip()


def pages() -> dict[str, str]:
    """Each top-level page's tags, by folder: what src/data/seo.json holds."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    for folder in config:
        if not (site_paths.ASTRO_PAGES / folder / "index.astro").is_file():
            raise SystemExit(f"static_seo.json lists {folder!r}, but there is no src/pages/{folder}/index.astro")
    return {folder: tags(folder, p) for folder, p in config.items()}


def unconfigured() -> list[str]:
    """Top-level pages (src/pages/<name>/index.astro) with no entry in static_seo.json."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    return sorted(d.name for d in site_paths.ASTRO_PAGES.iterdir() if (d / "index.astro").is_file() and d.name not in config)


def main(argv: list[str]) -> int:
    problems = [f"src/pages/{name}/index.astro has no entry in scripts/static_seo.json; add one (see this script's docstring)"
                for name in unconfigured()]
    written = pages()
    text = json.dumps(written, indent=2, ensure_ascii=False) + "\n"
    if not SEO_DATA.exists() or SEO_DATA.read_text(encoding="utf-8") != text:
        if "--check" in argv:
            problems.append("src/data/seo.json is stale; run python3 scripts/build_static_seo.py")
        else:
            SEO_DATA.write_text(text, encoding="utf-8")
            print("wrote src/data/seo.json")
    if problems:
        print("\n".join(problems))
        return 1
    if "--check" in argv:
        print(f"ok: {len(written)} top-level page(s) have current SEO tags")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
