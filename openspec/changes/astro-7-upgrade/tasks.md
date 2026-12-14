# Tasks

Work on the `astro-7-upgrade` branch. Read `design.md` first: the table under
"Breaking changes that reach this site" is the checklist behind groups 2 to 4, and
`README.md` in this folder is the step-by-step runbook with the commands.

## 1. Prepare

- [ ] 1.1 Verify the working machine has Node 22.23.4 or newer (`node --version`), installing it if not; `npm ci` in `site/` must finish with no `EBADENGINE` warning once task 4.1 raises the floor
- [ ] 1.2 Archive the `node-22-runtime` change (`/opsx:archive node-22-runtime`) so its edit to "Required dependencies" lands before this change's, and verify `openspec/specs/astro-project-setup/spec.md` says Node 22.12
- [ ] 1.3 Rebase the branch on current `main`, run `python scripts/export_for_astro.py`, build once on Astro 4 (`cd site && npm ci && npm run build`), and record the page count and build time from the log in the PR notes
- [ ] 1.4 Run `python scripts/compare_dist.py --build main main --sample 200` and verify it reports no differences, proving the comparison is clean before anything changes

## 2. Astro 5

- [ ] 2.1 Re-read https://docs.astro.build/en/guides/upgrade-to/v5/ in full and add any item that reaches this site but is missing from the design table
- [ ] 2.2 Install `astro@5.18.2` (exact pin) and verify `npm ls astro` shows it
- [ ] 2.3 In `site/src/layouts/BaseLayout.astro`, import and render `ClientRouter` in place of `ViewTransitions`, keeping `fallback="swap"`, and verify `grep -rn ViewTransitions site/src` returns nothing
- [ ] 2.4 Add `"include": [".astro/types.d.ts", "**/*"]` and `"exclude": ["dist"]` to `site/tsconfig.json`, delete `site/src/env.d.ts`, run `git rm --cached site/.astro/settings.json`, and verify `npx astro check` reports 0 errors
- [ ] 2.5 Run `npm run build` and verify it succeeds with the same page count as 1.3
- [ ] 2.6 Commit, run `python scripts/compare_dist.py --build main HEAD`, verify paths and visible text are identical (280 slugs are non-ASCII; confirm two of them, such as one Hebrew and one Korean, exist under `dist/article/` with unchanged directory names), and write down the cause of every markup, asset and inline-code group it reports

## 3. Astro 6

- [ ] 3.1 Re-read https://docs.astro.build/en/guides/upgrade-to/v6/ in full and add any item that reaches this site but is missing from the design table
- [ ] 3.2 Install `astro@6.4.8` (exact pin), run `npm run build`, and verify it succeeds with the same page count
- [ ] 3.3 Commit, run `python scripts/compare_dist.py --build main HEAD`, verify paths and visible text are identical (check category pagination links in particular), and write down the cause of every reported group

## 4. Astro 7

- [ ] 4.1 Install the newest `astro@7` (exact pin; 7.5.1 on 2026-12-14), set `engines.node` in `site/package.json` to the minimum that version declares (`npm view astro engines.node`), and verify `npm ci` raises no engine warning
- [ ] 4.2 Add `compressHTML: true` to `site/astro.config.mjs` with a comment saying why, and fix any template the compiler rejects, verifying `npx astro build` succeeds with the same page count
- [ ] 4.3 Make `astro check` pass following design decision 5 (latest `@astrojs/check`, then an override, then ask), and verify `npm run build` succeeds end to end
- [ ] 4.4 Commit, run `python scripts/compare_dist.py --build main HEAD`, verify paths and visible text are identical, and write down the cause of every reported group, including the CSS asset
- [ ] 4.5 Run `npm run preview` and check home, a category page, page 2 of a category and an article in light and dark mode at mobile and desktop widths; click home → category → page 2 → article → back and verify navigation, scroll position and the back button behave as on the live site
- [ ] 4.6 Compare the build time with 1.3 and verify it is under twice the baseline; if not, stop and investigate before continuing
- [ ] 4.7 Update `README.md` (tech stack, the note on JavaScript), `CLAUDE.md` (key conventions, tech stack, the `base` note if wording changed) and `docs/architecture-deep-dive.md` (Astro version, config excerpt, package versions, the "zero JavaScript" claims), and verify `grep -rn "Astro 4\|4\.16\.19" README.md CLAUDE.md docs/architecture-deep-dive.md` returns nothing

## 5. Ship

- [ ] 5.1 Run `npm audit` in `site/` and record the before and after counts in the PR description
- [ ] 5.2 Run `openspec validate astro-7-upgrade --strict` and verify it passes
- [ ] 5.3 Open the PR with the three comparison summaries and the explained difference groups, and verify the `site-build` job of Dependency Check passes
- [ ] 5.4 After the day's scheduled run has finished, merge, run `workflow_dispatch` on `daily-build.yml` with `skip_fetch: true`, and verify both jobs succeed
- [ ] 5.5 On https://nofrills.news verify the home page, a category page, an old article URL and a 404 URL all behave as before
- [ ] 5.6 Verify the next scheduled run succeeds and no `pipeline-failure` issue is open
- [ ] 5.7 Close Dependabot PR #16 with a note pointing at this change

## Workflow follow-up

- Archive this change once 5.6 is confirmed (`/opsx:archive astro-7-upgrade`).
- Decide whether to adopt `compressHTML: 'jsx'` and whether to drop the client router
  for a zero-JavaScript build; each would be its own change.
