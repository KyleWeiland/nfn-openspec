# Tasks

Work on the `astro-7-upgrade` branch. Read `design.md` first: the table under
"Breaking changes that reach this site" is the checklist behind groups 2 to 4, and
`README.md` in this folder is the step-by-step runbook with the commands.

## 1. Prepare

- [x] 1.1 Switch to Node 22 (`nvm use 22`) and verify `node --version` prints 22.23.4 or newer; every build and comparison in this change runs on Node 22, the major CI uses, not on the machine's default (done 2026-12-14: 22.23.4 under nvm on the WSL machine)
- [x] 1.2 Tighten `scripts/compare_dist.py` so it fails on whitespace lost between inline elements, on changed link targets and labels, on a changed non-asset file and on a dropped vendor-prefixed CSS token; add `scripts/test_compare_dist.py`, run it in the `import-check` job, and verify `python -m pytest scripts/test_compare_dist.py scripts/test_pipeline.py -q` passes (done 2026-12-14: 13 comparison tests and 57 pipeline tests pass)
- [x] 1.3 Archive the `node-22-runtime` change (`/opsx:archive node-22-runtime`) so its edit to "Required dependencies" lands before this change's, and verify `openspec/specs/astro-project-setup/spec.md` says Node 22.12 (done 2026-12-14: archived as `2026-12-14-node-22-runtime`)
- [x] 1.4 Rebase the branch on current `main` and record the baseline commit (`git rev-parse --short origin/main`) in the PR notes; every comparison below uses that commit as its first argument, not `main`, which moves daily (done 2026-12-14: baseline `a706ec7`; re-record if the branch is rebased before the upgrade commits)
- [x] 1.5 Run `python scripts/compare_dist.py --build <baseline> <baseline> --strict` and verify it reports the builds equivalent, proving two builds of the same commit are identical under the tightened checks; record the page count, build time and the list of vendor-prefixed CSS tokens it prints (done 2026-12-14: equivalent across all 23,471 pages; 121–131 s per build on WSL; tokens `-moz-osx-font-smoothing`, `-webkit-box`, `-webkit-box-orient`, `-webkit-font-smoothing`, `-webkit-line-clamp`, one each)
- [x] 1.6 Record peak memory of one Astro 4 build (`cd site && /usr/bin/time -v npm run build`, "Maximum resident set size") in the PR notes (done 2026-12-14: 1.45 GB peak, 2 min 27 s wall clock including `astro check`)

## 2. Astro 5

- [x] 2.1 Re-read https://docs.astro.build/en/guides/upgrade-to/v5/ from "Changed: params no longer decoded" to the end (the part read only through a summary) and add any item that reaches this site but is missing from the design table (done: nothing new; the tail covers params decoding and adapter/integration APIs)
- [x] 2.2 Install `astro@5.18.2` (exact pin) and verify `npm ls astro` shows it and `npm ls @astrojs/check @astrojs/language-server` still shows 0.9.10 and 2.17.2
- [x] 2.3 In `site/src/layouts/BaseLayout.astro`, import and render `ClientRouter` in place of `ViewTransitions`, keeping `fallback="swap"`, and verify `grep -rn ViewTransitions site/src` returns nothing
- [x] 2.4 Add `"include": [".astro/types.d.ts", "**/*"]` and `"exclude": ["dist"]` to `site/tsconfig.json`, delete `site/src/env.d.ts`, run `git rm --cached site/.astro/settings.json`, and verify `npx astro check` reports 0 errors (0 errors, 0 warnings, 3 hints, as on the baseline)
- [x] 2.5 Run `npm run build` and verify it succeeds with the same page count as 1.5
- [x] 2.6 Commit, run `python scripts/compare_dist.py --build <baseline> HEAD`, and verify it exits 0: paths, visible text, and links and labels identical (280 slugs are non-ASCII; confirm two of them, such as one Hebrew and one Korean, exist under `dist/article/` with unchanged directory names) (done: all 280 non-ASCII directories present and unchanged)
- [x] 2.7 Write down the cause of every markup, other-attribute, asset and inline-code group it reports; the router and prefetch scripts are expected to be renamed or inlined, and total `.js` must stay within a few KB of the baseline's 14.4 KB plus any per-page inline script, which is noted with its size (done: see design.md, Results; total JS 15,464 B, no inline scripts)

## 3. Astro 6

- [x] 3.1 Install `astro@6.4.8` (exact pin), run `npm run build`, and verify it succeeds with the same page count
- [x] 3.2 Commit, run `python scripts/compare_dist.py --build <baseline> HEAD`, verify it exits 0 (links and labels identical covers the `Astro.url.pathname` change that `Pagination.astro` depends on), and write down the cause of every reported group (done, with one finding: 15 pages' source links are now escaped correctly, design decision 10; everything else identical)

## 4. Astro 7

- [x] 4.1 Install the newest `astro@7` (exact pin; 7.5.1 on 2026-12-14), set `engines.node` in `site/package.json` to the minimum that version declares (`npm view astro engines.node`), and verify `npm ci` raises no engine warning
- [x] 4.2 Fix any template the new compiler rejects, make `astro check` pass following design decision 5 (keep 0.9.10, then latest, then an override, then ask), and verify `npm run build` succeeds end to end with the same page count (done: no template rejected; 0.9.10 failed to load, 0.9.12 passes, no override)
- [x] 4.3 Negative control: before setting `compressHTML`, build with Astro 7's default into a kept directory and run `python scripts/compare_dist.py <baseline dist> <that dist>`; verify it FAILS on visible text with the `·` separators and pagination running together, proving the comparison sees the regression this change guards against (if it passes, stop: the test is not doing its job) (done: fails on visible text on all 23,471 pages)
- [x] 4.4 Add `compressHTML: true` to `site/astro.config.mjs` with a comment saying why, and verify `npm run build` succeeds
- [x] 4.5 Commit, run `python scripts/compare_dist.py --build <baseline> HEAD --keep`, and verify it exits 0; if it fails only on a removed vendor-prefixed CSS token, apply design decision 8 (`vite.build.cssTarget`), rebuild and re-run, and ask before going further if a token is still missing (done: no token removed; fails only on the 15 links of decision 10. Two further fixes came out of this step: decisions 8 and 9)
- [x] 4.6 Diff the two kept stylesheets rule by rule (command in `scripts/README.md`) and write down each kind of change (colour serialisation, `url()` quoting, anything else); write down the cause of every other reported group (done: design.md, Results)
- [x] 4.7 Run `npm run preview` and check home, a category page, page 2 of a category, an article and one non-ASCII-slug article in light and dark mode at mobile and desktop widths, confirming titles and summaries are still clamped; click home → category → page 2 → article → back and verify navigation, scroll position and the back button behave as on the live site (done 2026-12-14 by Andrew: looks good)
- [x] 4.8 Compare build time and peak memory (`/usr/bin/time -v npm run build`) with 1.5 and 1.6 and verify time is under twice the baseline and memory under 8 GB; if not, stop and investigate before continuing (done: 128 s against 121–131 s; 1.09 GB against 1.45 GB)
- [x] 4.9 Update `README.md` (tech stack, the note on JavaScript), `CLAUDE.md` (key conventions, tech stack, the `base` note if wording changed), `docs/architecture-deep-dive.md` (Astro version, config excerpt, package versions, the "zero JavaScript" claims) and the "Astro 4 -> 7 migration" example in `.github/dependabot.yml`'s comments, and verify `grep -rn "Astro 4\|4\.16\.19" README.md CLAUDE.md docs/architecture-deep-dive.md .github` returns nothing (done)

## 5. Ship

- [x] 5.1 Run `npm audit` in `site/` and record the before and after counts in the PR description (done: 15 before, 4 moderate after)
- [x] 5.2 Run `openspec validate astro-7-upgrade --strict` and verify it passes
- [x] 5.3 Open the PR with the baseline commit, the three comparison summaries, the negative-control result and the explained difference groups, and verify all three Dependency Check jobs pass (`site-build`, and `import-check` now running the comparison's tests) (done: PR #27)
- [x] 5.4 After the day's scheduled run has finished, merge, run `workflow_dispatch` on `daily-build.yml` with `skip_fetch: true`, and verify both jobs succeed (done: merged 2026-12-14; run 49364360117 at 18:46 UTC succeeded)
- [x] 5.5 On https://nofrills.news verify the home page, a category page and its page 2 (following the pagination links), an old article URL, one non-ASCII article URL and a 404 URL all behave as before, with `·` separators still spaced and summaries still clamped (done: checked on the live site on 2026-12-14)
- [x] 5.6 Verify the next scheduled run succeeds and no `pipeline-failure` issue is open (done: scheduled run 49691035177 on 2026-12-16 01:15 UTC succeeded; no issue open)
- [x] 5.7 Close Dependabot PR #16 with a note pointing at this change if `@astrojs/check` moved past 0.9.12's problem; otherwise leave it open and note why on the PR (done: Dependabot closed PR #16 itself when #27 merged)

## Workflow follow-up

- Archive this change once 5.6 is confirmed (`/opsx:archive astro-7-upgrade`).
- Decide whether to remove foreign-language articles (about 110 of the 280 non-ASCII
  slugs; the other 166 are English headlines with accented letters). It needs a rule
  based on the title's language rather than the slug, a pipeline filter so they are
  not fetched again, and acceptance that their published URLs become 404s. Do it
  after this change has shipped, so the upgrade is compared on unchanged data.
- Decide whether to adopt `compressHTML: 'jsx'` and whether to drop the client router
  for a zero-JavaScript build; each would be its own change.
