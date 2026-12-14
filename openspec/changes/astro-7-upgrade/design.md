# Design

## Context

See proposal.md for motivation. What shapes the approach:

- **The site is small and plain.** 13 source files, about 600 lines of templates, one
  global stylesheet. No adapter, integrations, content collections, images, Markdown,
  middleware or client framework. Most of the breaking changes in Astro 5, 6 and 7 do
  not reach it.
- **The build is large.** About 23,500 pages from a 44 MB `data/articles.json` that
  every page module imports. Nobody can review the output by eye, so
  `scripts/compare_dist.py` is the acceptance test.
- **The site ships a little JavaScript, and the docs misdescribe it.** A baseline
  build on 2026-12-14 (Astro 4.16.19, 23,471 pages, 104 s on the desktop) puts three
  scripts in `_assets/`: `hoisted.*.js` (12.1 KB, the view-transitions client router
  from `<ViewTransitions />` in `BaseLayout.astro`), `index.*.js` (2.2 KB) and
  `page.*.js` (40 bytes), about 14.4 KB in all, plus one 11.2 KB stylesheet. README
  and CLAUDE.md attribute all the JavaScript to prefetch; the main spec says there is
  none. Most of it is the client router.
- **280 of 22,347 article slugs contain non-ASCII characters**, so Astro 5's change
  to how route params are decoded has to be checked against published URLs. 166 of
  them are English headlines with an accented Latin letter (Türkiye, Nürburgring,
  León); the rest are in other scripts (Korean, Chinese, Japanese, Devanagari, Arabic,
  Hebrew, Cyrillic). None contains a `%`, and the guides describe the decoding changes
  only for percent-encoded values, so no difference is expected; the path and link
  checks confirm it. Deleting these articles to sidestep the question was considered
  and rejected for this change: it would remove 166 ordinary English articles, turn
  published URLs into 404s, and change the data between the two builds being
  compared. Removing foreign-language articles is a separate question (see tasks.md,
  Workflow follow-up).
- **Tooling floor.** Astro 7.5.1 declares `engines.node >=22.23.4`. CI resolves
  `node-version: '22'` to 22.23.5. The desktop this plan was written on has 22.14.0,
  which is too old. The WSL machine has 22.23.4 under nvm but defaults to Node 26;
  the work is done on Node 22 so local evidence comes from the major CI builds with.
- **Type checking is fragile right now.** Dependabot PR #16 (`@astrojs/check` 0.9.12)
  fails with `convertToTsx is not a function`. It passed on 2026-12-03 and broke after
  a rebase on 2026-12-10, and failed again on 2026-12-14. 0.9.12 pulls
  `@astrojs/language-server` 2.17.4, which requires `@astrojs/astro2tsx` ^0.1.6
  (published 2026-12-07); that is the suspect but it is not confirmed. `main` locks
  `@astrojs/check` 0.9.10 with language-server 2.17.2, which works. `@astrojs/check`
  accepts TypeScript 5 or 6 only.
- **The built stylesheet depends on vendor prefixes.** `global.css` uses
  `-webkit-line-clamp`, `display: -webkit-box` and `-webkit-box-orient` (the only way
  to clamp titles and summaries to N lines) and the two font-smoothing properties.
  Astro 7's CSS minifier may drop prefixes, and nothing in the HTML changes when it
  does.
- **The comparison script had blind spots, fixed on this branch before any upgrade
  step.** As written it replaced every tag with a space and dropped attribute values,
  so it could not see a space lost between two inline elements (what `'jsx'`
  compression does), a changed `href`, or changed `<meta>` content. It now compares
  visible text whitespace-sensitively across inline elements, compares links and
  labels, lists vendor-prefixed CSS tokens, and fails on any of them.
  `scripts/test_compare_dist.py` holds a test for each.

### Breaking changes that reach this site

Taken from the official upgrade guides on 2026-12-14, re-read that day with the
complete heading list of each (v6 and v7 in full; the last fifth of v5, from "params
no longer decoded" on, through a summary — task 2.1 re-reads that part). Every heading
not in this table concerns something the site does not have: adapters, integrations,
content collections, images, Markdown, actions, middleware, i18n, endpoints, env
variables, or a custom Vite config.

| Major | Change | Effect here | Action |
|---|---|---|---|
| 5 | `<ViewTransitions />` renamed `<ClientRouter />` | `BaseLayout.astro` imports the old name | Rename import and tag |
| 5 | Types come from `.astro/types.d.ts`; `src/env.d.ts` no longer generated | tsconfig has no `include`; `src/env.d.ts` is empty | Add `include`/`exclude`, delete the file |
| 5 | Route `params` are no longer decoded automatically | 280 article slugs contain non-ASCII characters | Path comparison must show zero differences; spot-check two of those pages |
| 5 | `paginate()` URLs include `base` | `base` is `/`, so no effect; `Pagination.astro` builds numbered links itself from `Astro.url.pathname` | Check prev/next and numbered links in the comparison |
| 5 | Scripts render where declared, no longer hoisted or bundled together | The site has no `<script>` tags of its own, but the router and prefetch scripts come from Astro components and are affected: expect `hoisted.*.js` to be renamed or split, and possibly a small inline script per page | Explain the asset and inline-code groups; total shipped JS must stay in the same range |
| 5 | Vite 6 | No Vite config or plugins | None |
| 5 | Non-boolean attributes render their value explicitly (`x="false"`) | Templates pass only strings (`aria-current="page"`) | Links-and-labels and other-attribute sections must be clean |
| 5 | Some public types removed from `astro` | `GetStaticPaths` and `Page` are imported | `astro check` must pass |
| 6 | Node 22.12+, Vite 7 | Already on Node 22 | None |
| 6 | `<ViewTransitions />` removed | Covered by the v5 rename | None |
| 6 | `getStaticPaths()` params must be strings | Slugs and category slugs are strings; `paginate()` supplies the page param | Build must pass |
| 6 | `Astro.url.pathname` may be partially decoded for percent-encoded segments | `Pagination.astro` derives links from it; category slugs are ASCII | Links-and-labels section must be identical |
| 6 | Styles and scripts render in declared order | One global stylesheet | Check the CSS asset in the comparison |
| 6 | Prefetch always tries `<link rel="prefetch">` first, falling back to `fetch()` | `prefetchAll` with the `viewport` strategy | Behaviour only; covered by the browser check |
| 6 | `astro:transitions` internals deprecated (removed in 7); `handleForms` prop removed | Only `ClientRouter` is imported, with `fallback` | None |
| 6 | `import.meta.env` values always inlined | Only `BASE_URL` is read | Links-and-labels section must be identical |
| 7 | Rust compiler only; unclosed tags and invalid nesting are errors | Unknown until built | Fix any template it rejects |
| 7 | `compressHTML` default becomes `'jsx'` | Would delete whitespace between inline elements (bylines, pagination) | Set `compressHTML: true` |
| 7 | Vite 8 minifies CSS with Lightning CSS | Colour and `url()` serialisation changes; vendor prefixes may be dropped, and the site needs five (see Context) | The comparison fails if a prefixed token disappears; then set `vite.build.cssTarget` (decision 8). Review the rule-by-rule CSS diff either way |
| 7 | Advanced routing on by default; `src/fetch.ts` is a reserved filename | No such file | None |
| 7 | Queued rendering is the default | 23,500 pages rendered through a new code path | Build time and peak memory against the baseline (task 4.6) |

### What the site uses, checked against the current documentation

Checked on 2026-12-14 against the v7 reference pages, so that nothing is carried
forward on the strength of "it still builds":

| Used here | Status in Astro 7 |
|---|---|
| `<ViewTransitions fallback="swap" />` | Renamed `ClientRouter` in 5 ("No functionality has changed"), old name removed in 6. `ClientRouter` is current and not deprecated |
| `fallback="swap"` | Supported; values are still `animate` (default), `swap`, `none` |
| `transition:animate="none"` on `<html>` | Documented, same meaning (disables the default fade) |
| `prefetch.prefetchAll`, `prefetch.defaultStrategy: 'viewport'` | Both current. `ClientRouter` turns `prefetchAll` on by default anyway; the explicit setting stays |
| `output: 'static'`, `site`, `base`, `build.assets` | Current, no change notes |
| `getStaticPaths`, `paginate()`, rest route `[...page]` | Current; params must be strings or undefined, which they are |
| `import.meta.env.BASE_URL`, `Astro.url.pathname`, `Astro.props` | Current |
| `astro/tsconfigs/strict` | Current |
| `astro check && astro build` | Still the documented build script |

One thing is not deprecated but is flagged by the docs as on its way out: they say
browser-native cross-document view transitions mean `<ClientRouter />` "will
increasingly become unnecessary". That is the same question as "is zero JavaScript
still a goal" (Open Questions) and is not part of this change.

The guides do not state requirements for TypeScript or `@astrojs/check`, and say
nothing about `build.format`, asset naming, JSON imports or build concurrency. Those
are verified by building, not assumed.

## Goals / Non-Goals

**Goals:**

- Astro on the current major, with the build output proven equivalent to `main`.
- A checkpoint after each major, so a regression is attributable to one step.
- `npm run build` (`astro check && astro build`) still gates CI.
- Documentation that states the versions and the shipped JavaScript correctly.

**Non-Goals:**

- No visual or content changes, and no new Astro features (content layer, fonts,
  `'jsx'` whitespace mode, experimental build flags).
- Not removing the client router or prefetch to reach zero JavaScript. That is a
  product decision for a separate change.
- Not moving to TypeScript 6 or 7.
- Not cleaning up the unused `jsx`/`jsxImportSource` options in `tsconfig.json`, unless
  the new toolchain rejects them.
- No change to how article data is loaded, even though importing 44 MB of JSON into
  every page is wasteful. Only revisit it here if the upgrade makes the build fail or
  run more than twice as long.

## Decisions

### 1. Step through 5 and 6 rather than jumping to 7

One commit per major on a single branch, each followed by
`python scripts/compare_dist.py --build main HEAD`. The upgrade guides assume stepwise
upgrades, and a difference found at step 5 has a list of about five possible causes
instead of fifteen.

*Alternative: jump straight to 7.* Fewer builds (each comparison builds twice, a few
minutes), but any difference has to be bisected by hand afterwards. Rejected because
the saving is about ten minutes.

### 2. One pull request, not three

The three commits land together. Each intermediate state is verified locally by the
comparison, and CI's `site-build` runs on the final state.

*Alternative: a PR per major, with a daily run between each.* More production
evidence per step, but it stretches the work over three days and leaves the site on
Astro 5 and 6 — both of which still carry advisories — for no user benefit. Rejected.
The comparison script exists so that this evidence can be had locally.

### 3. Pin `compressHTML: true`

Astro 7's `'jsx'` default removes whitespace between inline elements. The templates
rely on it in places like `<span>date</span> <span class="sep">·</span>`. Setting the
old value keeps the output identical and keeps "visible text must be identical" a
valid test for this change.

*Alternative: adopt `'jsx'` and add `{" "}` where needed.* Smaller HTML, but it turns
an upgrade into a template rewrite and makes the comparison noisy. It can be a
follow-up change once the upgrade has settled.

### 4. Keep the client router, renamed

`<ClientRouter fallback="swap" />` with `transition:animate="none"` on `<html>` is a
like-for-like replacement. Check the v5 guide's notes on the rename for any change in
default behaviour before accepting it.

### 5. Keep `astro check` in the build, and choose the `@astrojs/check` version by test

After each major, run `npm run build`. If `astro check` fails for a reason unrelated
to the site's own types:

1. Leave `@astrojs/check` at 0.9.10 with its locked language-server 2.17.2: it is the
   combination known to work, and installing a new `astro` does not move it.
2. If it fails on a newer Astro, try the latest `@astrojs/check`. On 2026-12-14 that
   is 0.9.12, the version failing in PR #16, so expect to need step 3.
3. If that fails with the `convertToTsx` error, pin `@astrojs/language-server` or
   `@astrojs/astro2tsx` to the last working version through `overrides` in
   `package.json`, with a comment naming the upstream issue.
4. Only as a last resort, and only with Andrew's agreement, change the build script to
   `astro build` alone and open a follow-up to restore the check.

If the upgrade lands on 0.9.10, PR #16 stays open (Dependabot will keep rebasing it
until upstream is fixed); if it lands on a newer version, PR #16 is closed.

### 6. Target the newest 7.x at the time of the work

7.5.1 is current on 2026-12-14. Use whatever `npm view astro version` reports on the
day, and record it in the PR. Exact pins stay (`save-exact`).

### 7. Accept markup differences that are explained; reject text and path differences

`compare_dist.py` exits non-zero on differences in paths, visible text (including a
space lost between inline elements), links and labels (`<a href>`, `<meta content>`,
`title`, `alt`, `aria-label`), files outside `_assets/`, and on a vendor-prefixed CSS
token disappearing. Those block the merge. Markup, other attribute values, asset and
inline-code differences are expected (new router runtime, new CSS serialisation,
possibly attribute ordering) and each reported group must be written up in the PR
description with its cause, as CLAUDE.md already requires.

The baseline is a fixed commit, not `main`: `data/articles.json` is committed and
`main` gains a data commit every day, so `--build main HEAD` reports thousands of
path differences the day after the branch was last rebased. Record the baseline
commit in task 1.3 and compare against it (or rebase and re-record) throughout.

### 8. Keep the vendor prefixes; set `cssTarget` only if one is dropped

If the Astro 7 build drops any of the five prefixed tokens, set
`vite.build.cssTarget` to the browser list the v7 guide gives as Vite's default
(`['chrome111', 'edge111', 'firefox114', 'safari16.4', 'ios16.4']`) and rebuild. If a
token is still dropped with that target, stop and ask: the remaining options change
either the CSS source or the minifier, and that is a decision, not a fix.

*Alternative: set `cssTarget` up front.* Rejected because it changes how every rule
is serialised for a problem that may not occur; the comparison now detects it.

## Risks / Trade-offs

- **The Rust compiler rejects a template** → It is a build error with a file and line,
  so it cannot ship silently. Fix the markup. The templates are small.
- **Whitespace or entity handling changes visible text despite `compressHTML: true`**
  → The comparison fails on it (tested in `test_compare_dist.py`, and proven against a
  real build by task 4.3's negative control). Investigate before continuing; do not
  relax the test.
- **Lightning CSS drops a prefix or rewrites a rule in a way that changes rendering**
  → A dropped prefix fails the comparison (decision 8). Other rewrites show only as a
  size change, so diff the two stylesheets rule by rule (`--keep`, then the `diff`
  command in scripts/README.md) and open the home page, a category page and an
  article page in light and dark mode at mobile and desktop widths, on the preview
  server, before opening the PR. Check that titles and summaries are still clamped.
- **Local evidence comes from a different Node than production** → Run every build
  and comparison on Node 22 (`nvm use 22`), the major CI uses.
- **Non-ASCII slugs produce different paths under Astro 5's undecoded params** → The
  comparison's path check catches it. If it happens, the fix belongs in the route
  (`decodeURI`), never in the stored slugs: published URLs must not move.
- **Build time or memory regresses on 23,500 pages** → Queued rendering is new in 7
  and every page module imports 44 MB of JSON. Record build time and peak memory
  (`/usr/bin/time -v`) before and after. CI today takes 80–95 s on a 16 GB runner.
  Investigate anything over twice the baseline time or over 8 GB; an out-of-memory
  failure is a blocker.
- **The client router behaves differently in Astro 7** → The comparison cannot see
  behaviour. Click through home → category → page 2 → article → back on the preview
  server and confirm navigation, scroll position and the back button.
- **`astro check` cannot be made to pass** → Decision 5's fallback, with agreement.
- **A daily run happens mid-merge** → Merge after the day's scheduled run has
  finished, then deploy with a manual `skip_fetch` run so there is a full day to watch
  it before the next scheduled run.
- **Two unarchived changes modify the same spec requirement** → `node-22-runtime` and
  this change both modify "Required dependencies" in `astro-project-setup`. Archive
  `node-22-runtime` first (its remaining verification tasks have long since been met),
  or the later archive will overwrite the earlier one's text.
- **`minimal-styling`'s purpose line still says "no client-side JavaScript"** → Its
  requirements are about styling being CSS-only and remain true; only the summary
  sentence is stale. Left for whichever change settles the zero-JavaScript question.

## Migration Plan

1. Prepare the machine (Node 22, ≥ 22.23.4), archive `node-22-runtime`, fix the
   baseline commit, record its build time and memory.
2. Astro 5: upgrade, apply the v5 edits, build, compare, commit.
3. Astro 6: upgrade, build, compare, commit.
4. Astro 7: upgrade, prove the comparison catches `'jsx'` compression, set
   `compressHTML`, fix compiler errors, build, compare, manual browser check, commit.
5. Update docs, open the PR with the comparison results, wait for `site-build`.
6. Merge after the day's scheduled run; trigger the daily workflow with `skip_fetch`;
   check the live site.
7. Watch the next scheduled run.

**Rollback:** revert the merge commit on `main`, then run the daily workflow with
`skip_fetch: true`. The site is back on the Astro 4 build within a few minutes. No
data migration is involved in either direction.

## Open Questions

- Does the newest `@astrojs/check` work with Astro 7, or is an override needed? Found
  out at task 4.3; decision 5 covers both outcomes.
- Is zero JavaScript still a goal? If so, removing the client router and prefetch is a
  small follow-up change, and the docs now point at browser-native view transitions
  as the replacement for the router. It does not affect this one.
