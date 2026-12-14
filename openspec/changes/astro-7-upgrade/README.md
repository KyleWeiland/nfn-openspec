# Astro 7 upgrade: runbook

The commands for working through `tasks.md`, in order. Why each step exists is in
`design.md`; this file is only the how. Run `/opsx:apply astro-7-upgrade` to have
Claude walk the task list with you, or follow it by hand.

Status on 2026-12-14: the upgrade is done on this branch through Astro 7.5.1 and the
docs (task groups 1 to 4, except the browser check 4.7). Results are at the end of
`design.md`. What follows is the record of how it was done; three things turned out
differently from the plan and are noted where they apply.

## Before you start

```bash
git fetch origin
git checkout astro-7-upgrade
git rebase origin/main          # main moves every day (data commit)
BASE=$(git rev-parse --short origin/main)   # the baseline; write it in the PR notes
nvm use 22                      # CI builds on Node 22; so does this change
node --version                  # must be >= 22.23.4 for Astro 7.5
python --version                # 3.11+; on WSL use .venv/bin/python
```

If Node 22 is older than that, install the current Node 22 first. Astro 5 and 6 will
install on an older 22.x, but Astro 7.5 will not. Do not use a newer major locally
(the WSL default is Node 26): the comparison would then be evidence about a runtime
production does not use.

Compare against `$BASE`, never `main`. `data/articles.json` is committed and `main`
gains a data commit daily, so a comparison against a newer `main` reports every new
article as a path difference. If you rebase, set `BASE` again and start the
comparisons over.

Baseline, so you have numbers to compare against (tasks 1.5 and 1.6):

```bash
python -m pytest scripts/test_compare_dist.py -q                # the comparison's own tests
python scripts/compare_dist.py --build $BASE $BASE --strict     # expect: OK: builds are equivalent
cd site && npm ci && /usr/bin/time -v npm run build             # note pages, seconds, "Maximum resident set size"
cd ..
```

Reference from 2026-12-14, baseline `a706ec7`, Astro 4.16.19: 23,471 pages. On the
desktop 104 s; on the WSL machine (Node 22.23.4) 121-131 s and 1.45 GB peak memory;
CI takes 80-95 s. Assets were one stylesheet (11,172 B) and three scripts (14,388 B
together), no inline scripts, and five vendor-prefixed CSS tokens. Two builds of the
baseline compared as equivalent on every page under `--strict`.

## The loop, once per major

```bash
cd site
npm install --save-exact astro@<version>
# ...make the edits for this major (below)...
npm run build                   # astro check && astro build
cd ..
git add -A site && git commit -m "build(site): upgrade Astro to <major>"
python scripts/compare_dist.py --build $BASE HEAD
```

`compare_dist.py --build` builds each ref in a temporary worktree, so commit before
running it. It exits non-zero if paths, visible text (including a space lost between
two inline elements), links and labels, or non-asset files differ, or if a
vendor-prefixed CSS token disappears: that is a stop, not a warning. Markup, other
attribute values, asset and inline-code groups are expected; note the cause of each
for the PR description. Add `--keep` to inspect the two builds afterwards.

After each install, check the type-check toolchain did not move:
`npm ls @astrojs/check @astrojs/language-server` should still show 0.9.10 and 2.17.2.

### Astro 5 — `astro@5.18.2`

Upgrade guide: https://docs.astro.build/en/guides/upgrade-to/v5/

1. `site/src/layouts/BaseLayout.astro`: change the import to
   `import { ClientRouter } from 'astro:transitions';` and the tag to
   `<ClientRouter fallback="swap" />`.
2. `site/tsconfig.json`: add
   `"include": [".astro/types.d.ts", "**/*"]` and `"exclude": ["dist"]`.
3. Delete `site/src/env.d.ts` (it is empty).
4. `git rm --cached site/.astro/settings.json` (the directory is already gitignored).

Watch for: article paths. 280 slugs are non-ASCII and Astro 5 stopped decoding route
params. The comparison's path section must be empty. Also expect the script assets to
change: Astro 5 stops hoisting and bundling scripts, so `hoisted.*.js` is renamed or
split and a small inline script may appear on every page. Note the sizes.

### Astro 6 — `astro@6.4.8`

Upgrade guide: https://docs.astro.build/en/guides/upgrade-to/v6/

No edits are expected. As it happened, this step changed 15 "read original" links:
Astro 6 escapes `"` and `&` in attribute values, which fixes links Astro 4 and 5 cut
off at the first quote (design.md, decision 10). The comparison fails on exactly
those pages from here on; anything else in "Links and labels" is a real problem.

Watch for: category pagination links (`Pagination.astro` builds
them from `Astro.url.pathname`, whose encoding rules changed; the "Links and labels"
section must be identical) and the CSS asset.

### Astro 7 — newest `astro@7` (`npm view astro version`)

Upgrade guide: https://docs.astro.build/en/guides/upgrade-to/v7/

1. `site/package.json`: set `engines.node` to what `npm view astro engines.node`
   prints (`>=22.23.4` for 7.5.1).
2. Fix anything the new compiler rejects (unclosed tags, a block element inside `<p>`).
3. If `astro check` fails, follow design.md decision 5: 0.9.10 is the known-good
   version, the newest `@astrojs/check` (0.9.12) is the one failing in PR #16, so the
   likely fix is an `overrides` pin.
4. Negative control (task 4.3), before the next step. Build the baseline once with
   `--keep`, build this state with Astro 7's default compression, and compare the two
   directories. It must FAIL on visible text:

   ```bash
   python scripts/compare_dist.py --build $BASE $BASE --keep --sample 1   # prints the kept worktree paths
   (cd site && npm run build)
   python scripts/compare_dist.py <kept baseline>/site/dist site/dist
   git worktree remove --force <each kept worktree>
   ```

5. `site/astro.config.mjs`: add `compressHTML: true`. Astro 7 defaults to `'jsx'`,
   which deletes whitespace between inline elements and would change rendered text.
6. Commit and compare with `--keep`. If the only failure is "vendor-prefixed CSS
   removed", add to the config and rebuild (design.md decision 8):

   ```js
   vite: { build: { cssTarget: ['chrome111', 'edge111', 'firefox114', 'safari16.4', 'ios16.4'] } }
   ```

7. Read the CSS change rule by rule:

   ```bash
   diff <(tr '}' '\n' < BEFORE/_assets/*.css) <(tr '}' '\n' < AFTER/_assets/*.css)
   ```

As it happened: 0.9.10 failed on Astro 7 and 0.9.12 passed without an override; the
compiler rejected nothing; `RelatedArticles.astro` needed its byline spans on one line
(decision 9); and `cssTarget` was set to `['chrome87', 'edge88', 'firefox78',
'safari14']`, not the list above, because the default rewrote the media queries
(decision 8).

Watch for: the vendor-prefix list in the Assets section (five tokens before, the same
five after), the CSS diff (Lightning CSS rewrites colours), the script assets (the
router runtime will differ), and build time and memory (`/usr/bin/time -v npm run
build`; queued rendering is new in 7).

Then check by eye, which the comparison cannot do for you:

```bash
cd site && npm run preview
```

Home, a category, page 2 of it, an article, an article with a non-ASCII slug; light
and dark; narrow and wide. Titles and summaries still clamped to their line counts.
Click home → category → page 2 → article → back.

## Finishing

```bash
cd site && npm audit            # record the counts; 15 before the upgrade
npx -y @fission-ai/openspec@2.4.1 validate astro-7-upgrade --strict
```

Update README.md, CLAUDE.md and docs/architecture-deep-dive.md (task 4.7), push, open
the PR, and paste in the three comparison summaries.

Merge after the day's scheduled run has finished, then run the workflow by hand with
`skip_fetch: true` and check https://nofrills.news.

## If something goes wrong

- **Before merge:** each major is its own commit. `git reset --hard <previous commit>`
  returns to the last good step.
- **After merge:** revert the merge commit on `main` and run the daily workflow with
  `skip_fetch: true`. No data is involved, so nothing is lost.
