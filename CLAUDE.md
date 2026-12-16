# NoFrills.news

## Project Overview
A minimal news aggregation site. Articles are found via Google News search queries,
extracted/summarized, stored in SQLite, and built into a static Astro site deployed
to GitHub Pages via GitHub Actions.

## Architecture
- **Pipeline:** Python script (gnews + Newspaper4k) → SQLite — no API key needed
- **Frontend:** Astro static site generator, reads from exported JSON
- **Storage:** SQLite database committed to repo at data/articles.db
- **CI/CD:** GitHub Actions, started daily by an AWS EventBridge rule
- **Hosting:** GitHub Pages, served at the custom domain nofrills.news

## Directory Structure
- `scripts/` — Python pipeline (fetch, extract, summarize, store, export)
- `site/` — Astro project
- `data/` — SQLite DB + exported JSON files
- `docs/` — Architecture deep-dive
- `feeds.config.json` — Search queries, category names, and gnews settings (edit this to add/remove feeds)
- `openspec/` — Specifications and change proposals

## Key Conventions
- No images or ads in the frontend
- No client-side frameworks and no scripts of our own. The only JS in the build is
  ~17 KB of Astro's navigation runtime: the client router (`<ClientRouter />` in
  BaseLayout.astro) and link prefetching (`prefetch.prefetchAll` in
  site/astro.config.mjs)
- `site/astro.config.mjs` pins two things Astro 7 would otherwise change:
  `compressHTML: true` (the `'jsx'` default removes whitespace between inline
  elements, running nav links and bylines together) and `vite.build.cssTarget`
  (the default rewrites `min-width` media queries in a syntax pre-2023 browsers
  ignore). Do not remove either without a `compare_dist.py` run
- Astro 7 keeps whitespace between elements inside a `{...}` expression, which
  earlier versions dropped. `RelatedArticles.astro` writes its byline spans on one
  line for that reason
- All article data flows: gnews query → Python → SQLite → JSON export → Astro build
- Dates on the site are absolute ("Dec 13, 2026", in a `<time>` element), never
  relative: a static page cannot know how long ago something was when it is read.
  `site/src/utils/formatTime.ts` reads and prints UTC, so builds do not depend on
  the machine's timezone. Do not reintroduce "3h ago"
- No article is dated after it was fetched. `export_for_astro.py` exports
  `created_at` in place of a later `published_date` (the database row is left
  alone) and `resolve_published_date()` applies the same rule to new rows
- `export_for_astro.py` also writes `data/meta.json` (`last_fetch`), which the
  masthead shows as "Updated ..." and the daily run commits
- `site/src/utils/articles.ts` sorts and groups the article list once per build;
  pages import it and must not sort `articles.json` themselves
- "More in <category>" comes from `site/src/utils/related.ts`: title-keyword
  matches within 30 days, then nearest in time, near-identical titles skipped
- The menu is a `<details>` "Categories" disclosure below 1200px and a single row
  (max 1500px) above. `Navbar.astro` renders the links twice and CSS shows one;
  that duplication is deliberate (no script, works in older browsers)
- Deduplication: check normalized title + source URL before processing
- gnews returns direct article URLs — no redirect parsing needed
- Summaries generated via Newspaper4k NLP; fallback truncates to ~300 words
- Every row records `extraction_method`: `newspaper4k` for current rows,
  `trafilatura` for rows predating the migration. `init_database()` adds the column
  and backfills older databases in place; the migration is idempotent
- Slugs are unique (a UNIQUE index on `articles.slug`) and assigned once at insert,
  never regenerated. The title-based slug is capped at 100 UTF-8 bytes; a clash takes
  the next free `-2`, `-3` suffix. `init_database()` resolves duplicates in older
  databases before adding the index, keeping each URL on the article Astro already
  published there
- Categories are derived from the articles actually stored, not from
  feeds.config.json — a new category only appears after its first successful fetch
- Pagination: 20 articles per page
- Feed config is the single control point for adding/removing feeds
- `site/astro.config.mjs` sets `base: '/'` for the custom domain; it must go back to
  `/nfn-openspec/` if the site ever returns to github.io

## Tech Stack
- Python 3.11+ with gnews, Newspaper4k (NLTK `punkt_tab` downloads on first run)
- Python deps: edit `scripts/requirements.in`; `scripts/requirements.txt` is a
  pip-compile lock (exact pins, compiled on Linux/3.11, no hashes) and the only
  file CI installs. Dependabot proposes weekly grouped upgrades; recompile command
  is in scripts/README.md
- Node.js 22+ with Astro 7 (CI runs 22; 22.23.4 is the floor Astro 7.5 declares, and local comparisons should run on Node 22 too). `site/package.json` pins exact versions (`site/.npmrc` sets
  `save-exact`); Dependabot proposes weekly grouped npm upgrades too
- SQLite3 (standard library)
- GitHub Actions for CI/CD. `daily-build.yml` has no `schedule:` trigger (GitHub
  started scheduled runs up to 20 hours late). An EventBridge rule in Andrew's AWS
  account dispatches it at 11:00 UTC with `scheduled: true`, using a fine-grained
  token owned by Kyle that does not expire. Runbook and token rotation:
  `docs/external-scheduler.md`. Do not add a cron back; it would run twice a day
- The daily run has two jobs:
  `fetch-and-build` commits the data and uploads the Pages artifact, then `deploy`
  publishes it. A failed deploy can be re-run alone ("Re-run failed jobs") within a
  day. Dependabot also proposes weekly action bumps, majors included
- A failed daily run opens (or comments on) a
  `pipeline-failure` issue mentioning @KyleWeiland and @Darthmaul; the next success
  closes it
- GitHub Pages for hosting

## Known Issues
- `data/articles.db` is committed every run and is ~64 MB (2026-12), past GitHub's
  50 MB advisory. At ~76 KB/day it reaches the hard 100 MB per-file limit around
  early 2028, after which the daily push fails

## Testing
- Test pipeline locally before pushing: `python scripts/fetch_articles.py`
- Unit tests: `python -m pytest scripts/test_pipeline.py scripts/test_compare_dist.py -q`
  (slugs, the slug migration, dedupe, junk detection, dates and the date clamp, config; and what the
  build comparison must catch). CI runs them in the
  `import-check` job on every PR touching `scripts/`
- After a dependency change, run `python smoke_test.py` from `scripts/` (or
  `--offline` for just the tokenizer and summarizer). CI runs it as the
  `pipeline-smoke` job in dependency-check.yml on every PR touching `scripts/`
- Before merging anything that changes the renderer (Astro upgrades, template
  edits), run `python scripts/compare_dist.py --build main HEAD`. Paths, visible
  text, and links and labels must be identical; every other group it reports must
  be explained
- Export and preview: `./scripts/run_local.sh`, or `python scripts/export_for_astro.py`
  then `cd site && npm run dev`
- The committed `data/articles.db` is already populated, so no seed data is needed
  for frontend work — export it and run the dev server
