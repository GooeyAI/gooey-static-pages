# gooey-static-pages

Static pages hosted on **Cloudflare Pages** (project: `gooey-static-pages`) and served through gooey.ai via a proxy (`serve_static_file`).

Cloudflare's deploys don't wait for GitHub Actions. Branches in the main repo get preview deploys; forks don't.

Adding or editing a page? See [AGENTS.md](AGENTS.md) — it covers the two
repo-wide checks (link validity, header/button consistency) that CI runs on
every PR.

Each folder in `src/pages/` maps to a URL path. `npm run build` (Astro) copies `public/` into `dist/`, the site root,
as it is, builds the pages (`src/pages/`), and adds `language/` and `models/` (the generated
pages' assets, data and share images, kept at the repo root). The Astro build is not live yet: until the cutover
([steps and rollback](docs/astro-migration.md)), production still deploys the repo root of `master`, with no build step.

```
gooey-static-pages/
├── public/
│   ├── sovereignty/           ← the assets of /sovereignty
│   │   ├── sovereignty.js     ← its charts, slides and globe flight
│   │   ├── globe.js
│   │   ├── globe-grid.bin
│   │   ├── art.js
│   │   ├── assets/ ...
│   │   └── images/ ...
│   ├── research/              ← the assets of /research
│   │   ├── data/              ← content snapshot pulled from the Sheet
│   │   ├── pdf/               ← the hosted paper PDFs
│   │   ├── papers/<slug>/     ← each paper's figures (fig-N.jpg) and share image
│   │   ├── assets/ ...
│   │   └── images/ ...
│   └── pages-sitemap.xml
├── src/
│   ├── pages/sovereignty/index.astro          ← /sovereignty (its images stay in public/)
│   ├── layouts/, components/, styles/         ← the shared page shell, header, footer and the
│   │                                             gooey-server design tokens (docs/design-tokens.md)
│   ├── components/<page>/     ← a large page's long sections
│   ├── styles/pages/          ← a large page's CSS, one file per page
│   ├── content/papers/        ← the research papers' text, one Markdown file each
│   └── data/seo.json          ← search tags, written by scripts/build_static_seo.py
├── language/, models/         ← the generated pages' assets and data, copied into dist/ by the build
└── dist/                      ← the built site (npm run build; not committed)
```

## How gooey.ai serves a page

The site is hosted at `https://gooey-static-pages.pages.dev`, and visitors reach it as `gooey.ai/<route>` through
`serve_static_file` in [`GooeyAI/GooeyAI` `routers/static_pages.py`](https://github.com/GooeyAI/GooeyAI/blob/master/routers/static_pages.py).
`recipe_or_handle_or_static` (`routers/root.py`) calls it last, so a workflow page or profile handle wins over a page
here. The server's `CLOUDFLARE_PAGES_URL` setting names the host it reads. For a path that no Gooey route matched:

1. `pages-sitemap.xml` is fetched and returned by gooey.ai itself, since crawlers only accept a sitemap from the host
   its URLs are on. It is a 503 if the fetch fails, the body is empty or the content type has no `xml`.
2. Any other path with a file extension gets a 308 redirect to the same path on `pages.dev`.
3. Any other path is a page (`/` is `index`). It is fetched from `pages.dev`, following redirects (`pages.dev` redirects
   `/route` to `/route/`); a 4xx or 5xx becomes a 404. In the HTML:
   - the first `<!-- GOOEY-BASE-HREF -->` becomes `<base href="<final pages.dev URL>" />`, followed by the app's Google
     tag. `language/assets/language-links.js` records CTA clicks only where that tag defines `gtag`;
   - for a logged-in user, the first `>Login<` becomes `>Hi, <name><` (their first name, or else email or phone number).

   Nothing else changes, and the address bar keeps the gooey.ai URL.

`python3 scripts/proxy_preview.py dist` imitates this locally. If `static_pages.py` changes, update that script and this
section.

So every built page must:

- be `<route>/index.html` in `dist/` (Astro's `build.format: 'directory'`);
- have `<!-- GOOEY-BASE-HREF -->` in its `<head>`, before any stylesheet, script or asset reference (`BaseLayout` does);
- use relative or root-absolute (`/_astro/…`, `/fonts/…`) asset URLs. The browser uses the first `<base>` only.
  Top-level pages have just the proxy's, so both kinds load from `pages.dev`, relative ones from the page's folder.
  Generated pages (`/language`, `/models`, `/research/papers`) put their own (`/language/`, `/models/` or `/research/`)
  before the placeholder, so their links stay on gooey.ai and their files load through the 308;
- carry the MegaMenu, whose Login button is the first `>Login<` in the page (`scripts/check_site_header.py`);
- keep in-page links on the page: `href="#id"` would resolve against `<base>`, so `BaseLayout` gives it the page's URL.

`scripts/seo.py` puts `https://gooey-static-pages.pages.dev/` in every `og:image`. Posts already shared use those URLs,
so that host must keep serving them.

## 📤 How to update the `/sovereignty` page

This repo is connected to **Cloudflare Pages**, so **pushing to GitHub deploys the site automatically**. No manual upload and no gooey.ai server deploy needed.

### 1. Edit the files

The text and markup are in `src/pages/sovereignty/index.astro` and, for its long sections, `src/components/sovereignty/`;
the CSS is in `src/styles/pages/sovereignty.css`, and its scripts and images are in `public/sovereignty/`. Check the
page with `npm run build` and `python3 scripts/proxy_preview.py dist`. Keep these in mind so it works when served
through gooey.ai:

- Use **relative** asset paths (`assets/x.png`, `images/y.png`): see [How gooey.ai serves a page](#how-gooeyai-serves-a-page).
- Leave the `<!-- prettier-ignore -->` comments: Prettier's line breaks would show as spaces in the text.

### 2. Commit and push

```bash
git add -A
git commit -m "Update sovereignty page"
git push
```

That's it — Cloudflare Pages picks up the push and builds a new deployment. Watch it under **Workers & Pages → `gooey-static-pages` → Deployments** in the [Cloudflare dashboard](https://dash.cloudflare.com/). On `master`, which production deploys, the repo root is published as the site root, so its `sovereignty/` folder is served at `/sovereignty`.

<details>
<summary>Manual deploy (only if you can't push, or to test a one-off)</summary>

**Until the cutover, deploy by hand only from `master`.** From a tree with the Astro build, these steps publish the
source files and no built pages.

```bash
wrangler login                                      # one time
wrangler pages deploy . --project-name gooey-static-pages
```

Or drag the **repo root** folder into **Create deployment** on the project's dashboard page.

</details>

### 3. Verify

- CDN (raw): https://gooey-static-pages.pages.dev/sovereignty/
- Live (through gooey.ai): https://gooey.ai/sovereignty

## 📤 How to update the `/research` page

The papers, featured articles and profiles live in a Google Sheet, but the page
**does not read the sheet when a visitor loads it** — that cost is paid at build
time instead. The content is baked into the page at build time from `src/data/research.json`,
so the page makes zero external calls for its own data.

Updating content is therefore two steps: edit the sheet, then run the sync.

### 1. Edit the sheet

Three tabs — **Papers**, **Articles**, **Profiles**:

| Tab | Columns |
| --- | --- |
| `Papers` | `slug, type, title, venue, date, note, note_url, logo, blurb, authors, pdf_url, tags, hidden` |
| `Articles` | `column, title, meta, url, hidden` — but see below: the Medium and Gooey Blog columns are pulled from feeds, not the Sheet |
| `Profiles` | `name, role, photo, link_label, link_url, hidden` |

- **`slug`** is what joins a row to its paper page — it must match the file name
  under `src/content/papers/`. Leave it blank and the page falls back to deriving a slug
  from the title, which is fine until someone rewords the title: the link then breaks
  silently. Fill it in for any paper that has a page.
- **`tags`** drives the filter chips — comma-separated, e.g. `Culture, India`. A new tag
  automatically becomes a new chip (sorted alphabetically after `All`).
- **`hidden`** — put `yes` to pull a row off the page without deleting it.
- **`logo` / `photo`** take a repo-relative path (`images/venues/icml-2026.png`) or a full
  `https://` URL. New image files go under `public/research/images/` and get committed.
- **`pdf_url` / `note_url` / `url`** must be `http(s)`. Anything else is stripped at render
  time — the sheet is domain-editable, so the page does not trust it.
- **Keep every column formatted as plain text** (select all → Format → Number → Plain
  text). Google auto-converts anything that looks like a date or number, and the export
  then returns **empty** for cells in that column that don't match the inferred type — a
  `date` column holding both `16 April` and `25–27 November` silently drops the second.
  The sync script warns when it sees a suspicious blank.

#### Featured Articles come from feeds

Two of the three Featured Articles columns are pulled live at sync time, so they do
not need Sheet rows at all:

| Column | Source |
| --- | --- |
| `Medium` | `https://medium.com/feed/@seanb` (RSS) |
| `Gooey Blog` | `https://blog.gooey.ai/llms.txt`, dated from the post description |
| `Events & Press` | the Sheet — there is no feed for these |

The newest three of each are used. Change the sources or the count in the `FEEDS`
dict at the top of `scripts/sync_research.py`.

**If a feed cannot be reached** the sync falls back to whatever the Sheet holds for
that column and prints a warning, so a network blip degrades to the old behaviour
rather than emptying a card. Medium in particular rate-limits and will occasionally
fail; re-run the sync. Each run reports its source, e.g.
`Articles 9 rows [Gooey Blog from feed (3), Medium from feed (3)]`.

Because of that fallback, leaving stale Medium or Gooey Blog rows in the Sheet is a
trap: they reappear the moment a fetch fails. Delete them.

### 2. Run the sync

```bash
python3 scripts/sync_research.py
```

It fetches the three tabs and rewrites:

- `public/research/data/*.csv` — a readable snapshot, so `git diff` shows exactly what content
  changed
- `src/data/research.json` — what the page actually renders, into its
  `<script type="application/json" id="research-data">` block

Use `--dry-run` to see what would change without writing. If a row of the Papers tab changed, also run
`prepare_pages.py`, `build_static_seo.py` and `build_og_images.py` (all in `scripts/`): the papers' search tags and share
images name their venue and date. If you removed a row, also run `npm run build` and
`python3 scripts/check_content.py --update`, and commit `scripts/testdata/content.json`. Then commit and push; Cloudflare
Pages deploys as usual. **Sheet edits are not live until this runs** — that is the
intended trade: no page-load dependency on Google.

The sheet id lives at the top of `scripts/sync_research.py`. The sheet still needs
**Anyone with the link = Viewer** for the script to read it, plus **gooey.ai as Editor**
so the team can edit it.

### Paper pages

Each paper has its own page, `/research/papers/<slug>/`, laid out to match the "Shaping AI Paper" artboard: sticky
contents sidebar, title, authors, abstract card, numbered sections, figures, and references.

A paper is one Markdown file, [`src/content/papers/<slug>.md`](src/content/papers/). Its details (title, description,
status, PDF, abstract, authors and the rows under the abstract) are at the top, between the `+++` lines; its text is
below them. The page is `src/pages/research/papers/[slug]/index.astro`, the same for every paper. Beyond ordinary
Markdown:

| Write | For |
| --- | --- |
| `## 1 Introduction {#introduction}` | a section: its number, title and the end of its address (`#introduction`) |
| `## References {#references .ruled}` | a closing section, with no number; `.ruled` draws a line above it |
| `![Figure 1: …](/research/papers/<slug>/fig-1.jpg)` on its own line | a figure with that caption |
| `> The quote`, then `>` and `> — Name, Role` | a quotation and who said it |
| `1. …` under References | the numbered references, shown as [1], [2], … |

To add a paper:

1. Put its PDF at `public/research/pdf/<slug>.pdf` and its figures at `public/research/papers/<slug>/fig-N.jpg`.
2. Copy an existing `src/content/papers/<slug>.md` and edit it. The file name must be the row's `slug` in the Sheet, or
   the slug derived from the row's title when that cell is blank: that is how the row in the list finds its page.
3. Run these, and commit what they write:

```bash
python3 scripts/prepare_pages.py       # search tags
python3 scripts/build_static_seo.py    # the research page's list of papers
python3 scripts/build_og_images.py     # the share image
npm run build
python3 scripts/build_sitemap.py
python3 scripts/check_content.py --update   # commit scripts/testdata/content.json
```

They fail if no row in the Sheet matches the paper, or if its PDF, a figure or a detail is missing. After changing only a
paper's text, run `npm run build` and `python3 scripts/check_content.py --update`, and commit
`scripts/testdata/content.json`.

`fig-N.jpg` files came out of the PDFs with `pdfimages -png`, de-duplicated (every
PDF carries masks and repeated page furniture), then downscaled to 1600px wide.

### Editing the page itself

Edit `src/pages/research/index.astro` for anything that isn't sheet content — the hero, "Focus areas", the card "All"
links (`COLUMN_LINKS`) and the chip icons (`TAG_ICONS`). "Our vision" is in `src/components/research/Vision.astro`, and
the CSS in `src/styles/pages/research.css`.
Don't hand-edit `src/data/research.json`; `sync_research.py` overwrites it.

`BaseLayout` supplies the `<!-- GOOEY-BASE-HREF -->` comment, the MegaMenu (with its Login button)
and the footer. Keep asset paths **relative** (`assets/x.png`, `images/y.png`); the files stay in
`public/research/`.

### Verify

- CDN (raw): https://gooey-static-pages.pages.dev/research/
- Live (through gooey.ai): https://gooey.ai/research
