#!/usr/bin/env python3
"""Write what the Astro language, model and research paper pages render: src/data/prepared/<kind>/<slug>.json, for the
language page (language/), its ai-agent page (ai-agent/) and its speech-to-text page (speech-to-text/);
src/data/prepared/model/<model>/<language>.json for each model's page in a language, and
src/data/prepared/model-ecocost/<model>.json for its EcoCost page; and src/data/prepared/papers/<slug>.json for a
research paper, which holds only its SEO tags (its text is src/content/papers/<slug>.md).

    python3 scripts/prepare_pages.py            # rewrite every file
    python3 scripts/prepare_pages.py --check    # fail if a file doesn't match its inputs (CI)

Every number, unit, chart position, FAQ answer and SEO tag is computed in scripts/build_language_pages.py (hub_parts,
agent_parts, stt_parts), scripts/build_model_pages.py (model_parts), scripts/build_model_ecocost.py (ecocost_parts) and
scripts/build_papers.py (paper_seo). Run this after the data in language/data/<code>/, a language's content file
(language/_src/languages/<slug>.json), language/_src/models.json, language/_src/models-ecocost.json, a paper's details
or public/research/data/Papers.csv changes, and commit the result.
"""

from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_language_pages as build  # noqa: E402
import build_model_ecocost  # noqa: E402
import build_model_pages  # noqa: E402
import build_papers  # noqa: E402

OUT = build.ROOT / "src" / "data" / "prepared"


def per_language(slugs, parts):
    return lambda: {slug: {"slug": slug, **parts(slug)} for slug in slugs()}


def per_model():
    return {f"{build_model_pages.MODELS[model]['slug']}/{slug}": build_model_pages.model_parts(model, slug)
            for model, slug in build_model_pages.model_slugs()}


def per_model_ecocost():
    return {build_model_pages.MODELS[model]["slug"]: build_model_ecocost.ecocost_parts(model)
            for model in build_model_ecocost.models()}


def per_paper():
    return {paper["slug"]: {"slug": paper["slug"], "seo": build_papers.paper_seo(paper)}
            for paper in build_papers.papers()}


# folder under OUT -> its pages: file name (its route's [params], joined by "/") -> what the page renders
KINDS = {"language": per_language(build.slugs, build.hub_parts),
         "ai-agent": per_language(build.agent_slugs, build.agent_parts),
         "speech-to-text": per_language(build.stt_slugs, build.stt_parts),
         "model": per_model, "model-ecocost": per_model_ecocost, "papers": per_paper}


def files() -> dict[pathlib.Path, str]:
    return {OUT / kind / f"{name}.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n"
            for kind, pages in KINDS.items() for name, data in pages().items()}


def main(argv: list[str]) -> int:
    want = files()
    if "--check" in argv:
        stale = [p for p, text in want.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
        stale += [p for p in OUT.rglob("*.json") if p not in want]
        if stale:
            print("stale (run: python3 scripts/prepare_pages.py):")
            for p in stale:
                print("  " + str(p.relative_to(build.ROOT)))
            return 1
        print(f"ok: {len(want)} prepared page file(s) match their inputs")
        return 0
    for p in OUT.rglob("*.json"):
        if p not in want:
            p.unlink()
    for p, text in want.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print(f"wrote {p.relative_to(build.ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
