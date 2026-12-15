# Tasks

## 1. Dates

- [x] 1.1 `site/src/utils/formatTime.ts`: `parseDate` (no offset means UTC), `formatDate` (short and long, UTC, year always shown), `isoDate`, `formatStamp`; remove `formatRelativeTime`
- [x] 1.2 Show dates in `<time datetime>` in `ArticleLatest`, `ArticleCompact`, `ArticleItem`, `RelatedArticles` and the article page
- [x] 1.3 `export_for_astro.py`: `effective_published_date()` clamps a published date later than `created_at`; database untouched (51 rows affected on 2026-12-15)
- [x] 1.4 `fetch_articles.py`: `resolve_published_date()` never returns a date later than now
- [x] 1.5 Tests for both clamps in `scripts/test_pipeline.py`

## 2. Related articles

- [x] 2.1 `site/src/utils/articles.ts`: sort once, group by category once; home, category and article pages use it
- [x] 2.2 `site/src/utils/related.ts`: keyword matches within 30 days, time backfill, near-identical titles skipped, deterministic ties
- [x] 2.3 Article page takes its list from `relatedArticles(slug)`

## 3. Homepage

- [x] 3.1 Latest: at most one article per category
- [x] 3.2 "More headlines": the six next newest, labelled by category
- [x] 3.3 Category blocks: one "All N →" link with the count; bottom "View all" link removed
- [x] 3.4 CSS: no rule under either story of Latest's bottom row; space above the category grid and between its rows; two-line titles with reserved height
- [x] 3.5 Meta lines wrap between items instead of inside them (the year made them longer)

## 4. Menu and masthead

- [x] 4.1 `Navbar.astro`: "Categories" `<details>` disclosure naming the current category, plus the single row; `aria-current` on the current category
- [x] 4.2 CSS: disclosure below 1200px with 46px rows; row from 1200px, capped at 1500px, rule under the current category
- [x] 4.3 Export writes `data/meta.json`; masthead shows "Updated ..."; build works without the file
- [x] 4.4 `daily-build.yml` adds `data/meta.json` to the data commit

## 5. Documentation

- [x] 5.1 `CLAUDE.md`, `README.md`, `docs/architecture-deep-dive.md`

## 6. Verification

- [x] 6.1 `pytest scripts/test_pipeline.py scripts/test_compare_dist.py`: 82 passed on 2026-12-15. Run locally on Python 3.10 with unpinned dependencies and without `googlenewsdecoder` (it needs 3.11); CI runs the pinned set on 3.11
- [x] 6.2 `npm run build` (astro check and build) on Node 22.24.0, Astro 7.5.1: 0 errors, 23,471 pages
- [x] 6.3 Screenshots of the built site at 390, 820, 1200, 1280 and 1920px (dark mode): home, a category page, an article page
- [x] 6.4 Built HTML: no relative time outside article text; every sampled article page (2,235) lists four related articles
- [x] 6.5 `python scripts/compare_dist.py --build main HEAD` (2b0bda3 vs 12d71ea), results below
- [ ] 6.6 Not checked: light mode, real phones, Safari, the disclosure with a keyboard and a screen reader
- [ ] 6.7 After merge: run the workflow once by hand so `data/articles.json` is exported with the clamp

## compare_dist results

Run on 2026-12-15, Node 22.24.0. Exit status 1, as expected for a change whose purpose is
to change visible text and links.

| Section | Result | Explanation |
|---|---|---|
| Paths | 23,475 files (23,471 HTML) in both; none added or removed | No URL changed |
| JS | 17,189 B in both | No script added |
| CSS | 11,148 B -> 12,446 B | Menu, More headlines and grid rules |
| Vendor-prefixed tokens | `-webkit-line-clamp`, `-webkit-box`, `-webkit-box-orient` 1 -> 2; `-webkit-details-marker` 0 -> 1 | Two-line title clamp; hidden disclosure marker. None removed |
| Visible text | All 23,471 pages differ, in 22,504 distinct ways | Every page gains the "Updated" stamp and the "Categories" disclosure (the category names appear twice in the text, once per menu copy); dates change from relative to absolute; article pages get their own related list, which is why almost every page differs in its own way |
| Links and labels | Differ on every page | Second copy of the nine category links; related links per article; homepage links |

Not reviewed group by group: the 22,504 text variants were explained by cause, not read
individually. The export clamp is not in this comparison, because `data/articles.json`
is not regenerated in this change (task 6.7).
