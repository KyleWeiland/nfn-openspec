# Astro 7 upgrade: runbook

The commands for working through `tasks.md`, in order. Why each step exists is in
`design.md`; this file is only the how. Run `/opsx:apply astro-7-upgrade` to have
Claude walk the task list with you, or follow it by hand.

Status on 2026-12-14: planning only. No site code has been changed on this branch.

## Before you start

```bash
git fetch origin
git checkout astro-7-upgrade
git rebase origin/main          # main moves every day (data commit)
node --version                  # must be >= 22.23.4 for Astro 7.5
python --version                # 3.11+ for the pipeline scripts
```

If Node is older, install the current Node 22 first. Astro 5 and 6 will install on an
older 22.x, but Astro 7.5 will not.

Baseline, so you have numbers to compare against (tasks 1.3 and 1.4):

```bash
python scripts/export_for_astro.py
cd site && npm ci && npm run build      # note "N page(s) built in Xs"
cd ..
python scripts/compare_dist.py --build main main --sample 200   # expect: no differences
```

Reference from the desktop on 2026-12-14: 23,471 pages in 104 s; CI takes 80-95 s.
Assets were one stylesheet (11.2 KB) and three scripts (14.4 KB together).

## The loop, once per major

```bash
cd site
npm install --save-exact astro@<version>
# ...make the edits for this major (below)...
npm run build                   # astro check && astro build
cd ..
git add -A site && git commit -m "build(site): upgrade Astro to <major>"
python scripts/compare_dist.py --build main HEAD
```

`compare_dist.py --build` builds each ref in a temporary worktree, so commit before
running it. It exits non-zero if paths or visible text differ: that is a stop, not a
warning. Markup, asset and inline-code groups are expected; note the cause of each for
the PR description. Add `--keep` to inspect the two builds afterwards.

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
params. The comparison's path section must be empty.

### Astro 6 — `astro@6.4.8`

Upgrade guide: https://docs.astro.build/en/guides/upgrade-to/v6/

No edits are expected. Watch for: category pagination links (`Pagination.astro` builds
them from `Astro.url.pathname`, whose encoding rules changed) and the CSS asset.

### Astro 7 — newest `astro@7` (`npm view astro version`)

Upgrade guide: https://docs.astro.build/en/guides/upgrade-to/v7/

1. `site/package.json`: set `engines.node` to what `npm view astro engines.node`
   prints (`>=22.23.4` for 7.5.1).
2. `site/astro.config.mjs`: add `compressHTML: true`. Astro 7 defaults to `'jsx'`,
   which deletes whitespace between inline elements and would change rendered text.
3. Fix anything the new compiler rejects (unclosed tags, a block element inside `<p>`).
4. If `astro check` fails with `convertToTsx is not a function`, follow design.md
   decision 5: try the newest `@astrojs/check`, then an `overrides` pin.

Watch for: the CSS diff (Lightning CSS rewrites colours and may drop vendor prefixes)
and the script assets (the router runtime will differ).

Then check by eye, which the comparison cannot do for you:

```bash
cd site && npm run preview
```

Home, a category, page 2 of it, an article; light and dark; narrow and wide. Click
home → category → page 2 → article → back.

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
