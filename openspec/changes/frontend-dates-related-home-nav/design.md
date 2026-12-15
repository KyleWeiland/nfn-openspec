# Design

## Dates

**Absolute, not relative.** A static page cannot know how long ago something happened
when it is read. Keeping relative times correct would need a script of our own in the
page, which the project rules out. Dates use `<time datetime>`, so a later change could
still enhance them without touching the markup.

**The year is always shown** ("Dec 13, 2026"). Dropping it for the current year would
make labels depend on the build date again, which is the class of bug being removed.

**UTC throughout.** `parseDate` reads a date-time without an offset as UTC; JavaScript
alone would read it as the build machine's local time, so a local build and CI
disagreed about order and day. `formatDate` prints in UTC.

**Clamp in the export, not the database.** `effective_published_date(published,
created_at)` returns `created_at` when the published date is later than it or cannot be
read. The database keeps what the publisher said. The pipeline applies the same rule at
insert (`resolve_published_date`), so new rows are right at the source.

Rows with no usable date still get the fetch time. They are no longer misleading at
day granularity, and telling them apart would need a schema change; left out.

## Related articles (`site/src/utils/related.ts`)

- `utils/articles.ts` sorts the list once and groups it by category once. Pages import
  that; none sort for themselves.
- Per category: title words (lowercased, stop words and words under three letters
  dropped), each weighted by `log(N / articles containing it)`, so "quantum" counts for
  nothing in Quantum Computers and "Moza" counts for a lot in Sim Racing.
- Candidates: same category, within 30 days either side. Score: cosine similarity of
  the weighted words. Kept when 0.18 <= score < 0.8; at 0.8 and above the title is the
  same story and is skipped, against the current article and against earlier picks.
- Fill to four with the nearest in time, alternating newer and older.
- Ties break on position in the sorted list, so two builds of the same data agree.

Measured on 22,347 articles (prototype): 59 s -> under 3 s for the related lists;
about 45 distinct lists -> about 22,000.

## Menu

`<details>` gives a tap-to-open menu with no script, and with Astro's client router a
navigation replaces the page, so it is closed again on arrival. CSS cannot force a
`<details>` open on older browsers, so the links are rendered twice (disclosure and
row) and a media query shows one. The hidden copy is `display: none`, so it is out of
the accessibility tree and never prefetched.

Rejected: a sideways-scrolling strip (taps land on the wrong item while scrolling); a
checkbox toggle (single copy of the links, but worse for keyboard and screen readers).

Breakpoint 1200px: nine labels at the row's font size need about 1,150px. Cap 1500px.

## Homepage

- Bottom-row rules use `:nth-child`/`:nth-last-child` so they hold for any count.
- Equal block heights come from clamping titles to two lines and reserving two lines
  (`min-height`). Subgrid would align rows without clamping, but arrived in browsers in
  late 2023 and the build targets older ones.
- Category blocks may repeat an article shown in Latest; a block that skipped its own
  newest story would look stale.

## "Updated" stamp

The time of the newest fetch (`max(created_at)`), not the build time: a rebuild without
a fetch should not claim fresh news, and a build-time stamp would differ between any
two builds and drown `compare_dist.py`. Navbar reads `data/meta.json` through
`import.meta.glob`, so a checkout without the file still builds.
