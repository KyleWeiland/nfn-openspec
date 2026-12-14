# Tasks

## 1. Deploy job

- [x] 1.1 Move the deploy step of `.github/workflows/daily-build.yml` into a `deploy` job with `needs: fetch-and-build` and `environment: github-pages`, and verify the YAML parses with three jobs
- [x] 1.2 Add a second deploy attempt that runs only when the first fails, after a 30-second wait
- [x] 1.3 Make `report-status` depend on both jobs and report failure when either fails

## 2. Workflow hygiene

- [x] 2.1 Bump every action in both workflows to its current major, after reading each major's release notes for breaking changes (none apply: no dotfiles in `site/dist`, no `pip-install` input, explicit npm cache settings)
- [x] 2.2 Add the `github-actions` ecosystem to `.github/dependabot.yml`
- [x] 2.3 Change the cron to `17 5 * * *` and drop `fetch-depth: 0`

## 3. Python lock

- [x] 3.1 Refresh the transitive pins in `scripts/requirements.txt` for Linux / Python 3.11, holding `w3lib` at 2.5.0, and verify OSV reports no advisories for the result
- [x] 3.2 Install the lock on Python 3.11 and verify `pip check`, `pytest scripts/test_pipeline.py` (57 passed) and `smoke_test.py` (all checks passed) on 2026-12-14

## 4. Documentation

- [x] 4.1 Update the schedule and workflow description in `README.md`, `CLAUDE.md` and `docs/architecture-deep-dive.md`, and the lock-refresh note in `scripts/README.md`

## 5. Verification

- [ ] 5.1 Open the PR and verify all three Dependency Check jobs pass
- [ ] 5.2 After merge, run `workflow_dispatch` on `daily-build.yml` with `skip_fetch: true`, and verify both jobs succeed and the site is served
- [ ] 5.3 Verify the next scheduled run starts near 05:17 UTC and succeeds
- [ ] 5.4 After two weeks, verify no run failed with "No artifacts named github-pages"
- [ ] 5.5 Run `openspec validate resilient-pages-deploy --strict` (the CLI was not installed where this change was written)
