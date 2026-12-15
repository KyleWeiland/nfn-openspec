# Proposal

## Why

A review of the live site on 2026-12-15 found four reader-facing problems.

- **Dates were wrong.** List pages showed relative times ("3m ago") computed once, at
  build, and left on the page until the next build. Any article dated in the future
  showed "just now" and sorted first: "About the Collection", dated 2027-06-09 by its
  publisher, had led the homepage since 2026-10-13 and would have stayed until June.
  51 rows are dated after the moment they were fetched. About 10% of new rows since
  September carry no usable date and are stamped with the fetch time, so they
  outranked everything and read "just now" at build. In simulations of the last eight
  builds, the top five stories were all "just now" or minutes old every time.
- **"More in <category>" was the same four articles everywhere.** Every article in a
  category listed that category's newest four: about 45 distinct lists across 22,347
  pages. Each page also re-filtered and re-sorted the whole article list to get them,
  about 59 seconds per build.
- **The homepage grid was uneven.** One story in the bottom row of Latest had a rule
  under it and the other did not; the category grid had no space above it and none
  between its rows; blocks differed in height with the length of their titles.
- **The menu did not collapse.** On a phone it was a two-column, five-row grid of
  small links above the content. On desktop it wrapped to a ragged second row.

## What Changes

- **Dates are absolute.** Lists show "Dec 13, 2026" in a `<time>` element; nothing on
  the site depends on when it was built. Dates are read and printed as UTC, so a build
  on any machine gives the same pages.
- **No article is dated after its fetch.** The export writes `created_at` in place of a
  `published_date` that is later than it (the database row is untouched), and the
  pipeline applies the same rule to new rows at insert.
- **Related articles are related.** Up to four from the same category within 30 days,
  ranked by shared title keywords, then filled with the nearest in time. Near-identical
  titles are skipped. Built from a per-category index computed once per build.
- **Homepage.** Latest takes at most one article per category. A "More headlines" strip
  of six follows. Category blocks have one link ("All 2,248 →"), space above and
  between rows, and two-line titles so every block is the same height.
- **Menu.** Below 1200px, a "Categories" disclosure (`<details>`, no script) that is
  closed until tapped and names the current category. From 1200px, a single row across
  the window, capped at 1500px, with a rule under the current category.
- **Masthead** shows when articles were last fetched ("Updated Dec 13, 20:38 UTC"),
  read from a new `data/meta.json` that the export writes and the workflow commits.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `site-components`: navbar behaviour; date display; related-articles component.
- `page-routing`: what the home page shows.
- `json-export`: published-date clamp; `meta.json`.
- `article-processing`: published date never later than the fetch.
- `data-persistence`: `meta.json` is committed with the other exports.

## Impact

- **Files changed:** `site/src/` (components, pages, `utils/`, `styles/global.css`),
  `scripts/export_for_astro.py`, `scripts/fetch_articles.py`, `scripts/test_pipeline.py`,
  `.github/workflows/daily-build.yml` (one path added to `git add`), `data/meta.json`
  (new), docs.
- **Not changed:** URLs, slugs, the database, the no-scripts-of-our-own rule.
- **Visible text and links change on every page** (dates, menu, related lists). That is
  the point of the change; `compare_dist.py` output is recorded in `tasks.md` with each
  group explained.
- **After merge:** `data/articles.json` is deliberately not regenerated in this change
  (the daily job rewrites it, and a hand-committed copy invites conflicts). Until the
  next pipeline run exports it, the 51 future-dated rows keep their publisher dates.
  Run the workflow once by hand after merging.
