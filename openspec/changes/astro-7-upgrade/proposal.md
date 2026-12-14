# Proposal

## Why

The site builds on Astro 4.16.19, three majors behind (latest is 7.5.1) and no longer
patched. `npm audit` on the current lockfile reports 15 advisories (1 critical, 10
high), and several can only be cleared by moving to Astro 7. Real exposure is low,
because the site is static files with no server, but the gap widens every month and
each skipped major makes the eventual jump harder. The prerequisites agreed in October
are all in place: CI runs Node 22, `compare_dist.py` can prove a build is unchanged,
and the daily workflow can redeploy a build on its own.

## What Changes

- `astro` moves 4.16.19 → 5.18.2 → 6.4.8 → 7.x (7.5.1 today), one major per commit,
  with a build comparison against `main` after each step.
- `BaseLayout.astro` imports `ClientRouter` instead of `ViewTransitions` (renamed in
  Astro 5, old name removed in 6). Behaviour is the same.
- `astro.config.mjs` sets `compressHTML: true` explicitly. Astro 7 changes the default
  to `'jsx'`, which removes whitespace between inline elements and would change
  rendered text.
- `tsconfig.json` gains the `include`/`exclude` entries Astro 5 expects; the empty
  `src/env.d.ts` is deleted; `.astro/settings.json` stops being tracked (the directory
  is already gitignored).
- `@astrojs/check` moves 0.9.10 → 0.9.12: 0.9.10 cannot load under Astro 7's
  dependency tree and 0.9.12 can (design.md, Results). TypeScript stays on 5.9.x
  (`@astrojs/check` does not accept TypeScript 7).
- `scripts/compare_dist.py` is tightened before any upgrade step: it now fails on a
  space lost between inline elements, on a changed link target or label, and on a
  dropped CSS vendor prefix, none of which it could see before. It gains its own
  tests (`scripts/test_compare_dist.py`), which CI runs.
- `astro.config.mjs` sets `vite.build.cssTarget` to the browsers Astro 4 built CSS
  for. Astro 7's default rewrote the `min-width` media queries in a syntax browsers
  older than about 2023 ignore.
- `RelatedArticles.astro` writes its byline spans on one line, because the Astro 7
  compiler keeps whitespace inside expressions that earlier versions dropped.
- **BREAKING** (contributors only): `engines.node` rises from `>=22.12.0` to
  `>=22.23.4`, the floor Astro 7.5 declares. CI already runs 22.23.5.
- Any template markup the stricter Astro 7 compiler rejects is corrected.
- README, CLAUDE.md and the architecture deep-dive name the new versions, and their
  description of the JavaScript the site ships is corrected (see design.md, Context).

Nothing a reader sees is intended to change: same URLs, same text, same links, same
styling. One thing improves: on 15 article pages whose source URL contains a `"` or a
bare `&`, the "read original" link is now escaped correctly, and on 5 of them it
points at the full URL instead of one cut off at the first quote.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `astro-project-setup`: the Node floor rises; the Astro major must be a supported
  one; the static-output requirement, whose "no JavaScript in the output" scenario is
  untrue, is replaced by one stating what the site has actually shipped since the
  redesign (framework navigation runtime only); and a new
  requirement says a framework upgrade must leave paths and visible text unchanged.

## Impact

- **Files changed:** `site/package.json`, `site/package-lock.json`,
  `site/astro.config.mjs`, `site/tsconfig.json`, `site/src/layouts/BaseLayout.astro`,
  `site/src/components/RelatedArticles.astro`,
  `site/src/env.d.ts` (deleted), `site/.astro/settings.json` (untracked);
  `scripts/compare_dist.py`, `scripts/test_compare_dist.py` (new), `scripts/README.md`,
  `.github/workflows/dependency-check.yml` (the unit-test step runs the new tests);
  `README.md`, `CLAUDE.md`, `docs/architecture-deep-dive.md`.
- **Not changed:** the Python pipeline, the database, the exported JSON, the daily
  workflow (it already requests Node 22).
- **Local development:** Node 22.23.4 or newer is required to install and build.
- **Verification:** `python scripts/compare_dist.py --build <baseline> HEAD` on Node 22
  after each major; Dependency Check's `site-build` job on the PR; a manual `workflow_dispatch`
  with `skip_fetch` after merge.
- **Rollback:** revert the merge commit and run the daily workflow with `skip_fetch`.
  No data is touched, so a rollback loses nothing.
- **Follow-ups this unblocks:** close Dependabot PR #16, which this change supersedes.
