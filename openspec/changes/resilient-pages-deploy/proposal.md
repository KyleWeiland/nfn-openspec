# Proposal

## Why

Seven of the 21 daily runs between 2026-11-23 and 2026-12-13 failed at "Deploy to GitHub
Pages" with `No artifacts named "github-pages" were found for this workflow run`
(issues #20, #21, #23, #24, #25). The artifact was uploaded every time. The deploy step
ran in the same job and asked the API for it about 0.4 seconds after the upload
finished, and the artifact listing had not always caught up. Each failure left the site
a day stale, because the only recovery was the next scheduled run.

The review that found this also found the workflow's actions three to four majors
behind (all forced onto Node 24 with a deprecation warning), scheduled runs starting 7
to 16 hours after the 06:00 UTC cron (one day skipped), and a 30-second checkout
because the job cloned the full history of a 64 MB database committed daily.

## What Changes

- `daily-build.yml` deploys in a separate `deploy` job that `needs: fetch-and-build`.
  It runs in the same workflow run, as soon as the build job succeeds. The job declares
  the `github-pages` environment and makes a second deploy attempt 30 seconds after a
  failed first one.
- `report-status` depends on both jobs; a failure in either opens or updates the
  `pipeline-failure` issue.
- Actions move to their current majors in both workflows: `checkout` v7,
  `setup-python` v7, `setup-node` v7, `configure-pages` v6, `upload-pages-artifact` v5,
  `deploy-pages` v5.
- Dependabot watches the `github-actions` ecosystem weekly, majors included.
- The cron moves from `0 6 * * *` to `17 5 * * *`.
- The checkout is shallow (`fetch-depth` default) instead of full history.
- `scripts/requirements.txt` gets a transitive refresh: 15 pins, fixing advisories in
  brotli, dnspython, filelock and soupsieve (soupsieve 3 -> 4 is a major). `w3lib`
  stays at 2.5.0, because 2.6.0 adds a new dependency (`frostwork`) that should be a
  deliberate choice rather than a side effect.

No application code changes.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `automated-pipeline`: schedule time; deploy is a second job in the execution
  sequence.
- `github-pages-deployment`: separate deploy job, retry, environment, action versions
  no longer pinned in the spec.
- `data-persistence`: shallow checkout.

## Impact

- **Files changed:** `.github/workflows/daily-build.yml`,
  `.github/workflows/dependency-check.yml`, `.github/dependabot.yml`,
  `scripts/requirements.txt`, `README.md`, `CLAUDE.md`, `scripts/README.md`,
  `docs/architecture-deep-dive.md`
- **Verification:** Dependency Check runs on the PR (workflow and `scripts/` changes
  both trigger it), covering the new checkout/setup actions and the refreshed lock.
  The Pages actions and the `deploy` job cannot run before merge: the `github-pages`
  environment only accepts `main`. After merge, a manual `workflow_dispatch` with
  `skip_fetch` exercises them.
- **Rollback:** revert the merge commit.
- **Not covered:** the retry and the job split address the artifact race and transient
  deploy errors. A long Pages outage still fails the run and opens an issue, as it
  should.
