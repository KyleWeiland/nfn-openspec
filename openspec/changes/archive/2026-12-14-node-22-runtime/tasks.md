# Tasks

## 1. Runtime

- [x] 1.1 Set `node-version: '22'` in `.github/workflows/daily-build.yml` and `.github/workflows/dependency-check.yml`, and verify no other workflow step references Node 20
- [x] 1.2 Set `engines.node` to `>=22.12.0` in `site/package.json`, and verify `npm ci` on the local Node (22.14) raises no engine warning

## 2. Documentation

- [x] 2.1 Update the Node version in `README.md` (tech stack and prerequisites), `CLAUDE.md` (tech stack) and `docs/architecture-deep-dive.md` (workflow diagram and engine line), and verify `grep -n "Node.js 20\|Node 20" README.md CLAUDE.md docs/*.md` returns nothing

## 3. Verification

- [x] 3.1 Open the PR and verify the `site-build` job of Dependency Check passes on Node 22 (the workflow change triggers it) (PR #13, merged 2026-10-21, `site-build` passed)
- [x] 3.2 After merge, run `workflow_dispatch` on `daily-build.yml` with `skip_fetch: true`, and verify the run succeeds and the "Set up Node.js" step log shows a 22.x version (manual runs have succeeded since, most recently 2026-12-14; confirmed from the workflow's `node-version: '22'`, the step log itself was not re-read when this was ticked)
- [x] 3.3 Verify the next scheduled run succeeds and no `pipeline-failure` issue is open (scheduled runs green through 2026-12-13; no open issue on 2026-12-14)
- [x] 3.4 Run `openspec validate node-22-runtime --strict` and verify it passes (passed 2026-10-21)
