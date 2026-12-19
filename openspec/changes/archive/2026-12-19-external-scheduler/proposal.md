# Proposal

**Status: in progress.** Decided 2026-12-15. The token exists and was checked on
2026-12-16; the workflow change is done. The EventBridge rule exists and the docs are
updated; the first-run check, the alarm and three on-time runs are still open (see `tasks.md`).

## Why

GitHub starts the daily scheduled run hours late, and later every month:

| Period | Cron | Started (UTC) | Delay |
|---|---|---|---|
| Mid-October 2026 | 06:00 | about 10:30 | 4.5 h |
| Mid-November 2026 | 06:00 | about 14:00 | 8 h |
| 2026-12-05 to 12-13 | 06:00 | 14:48 to 22:33 | 9 to 16.5 h |

The 2026-12-01 slot ran 18.5 hours late (00:35 on 12-02). Moving the cron off the top
of the hour (`17 5 * * *`, change `resilient-pages-deploy`) did not help: the first
05:17 slot, on 2026-12-15, had not started eight hours later. Scheduled workflows are
best-effort on GitHub's side and nothing in the repository can change that.

## What Changes

- An AWS EventBridge scheduled rule calls GitHub's `workflow_dispatch` API for
  `daily-build.yml` at 11:00 UTC every day. Setup is in `docs/external-scheduler.md`.
- `daily-build.yml` loses its `schedule:` trigger entirely and gains a `scheduled`
  boolean input, so a run started by EventBridge commits as
  `chore: daily article update [skip ci]` like scheduled runs do today.
- Docs describe the external trigger, who owns the token, and when it expires.

## Capabilities

### Modified Capabilities

- `automated-pipeline`: the daily run is started by an external scheduler through
  `workflow_dispatch`; the workflow has no cron of its own.

## Impact

- **Files changed:** `.github/workflows/daily-build.yml`, `CLAUDE.md`, `README.md`,
  `docs/architecture-deep-dive.md`.
- **Outside the repository:** one EventBridge connection, API destination and rule in
  Andrew's AWS account; one fine-grained GitHub token owned by Kyle.
- **Cost:** scheduled rules are free; API destinations are billed per invocation
  (about $0.20 per million at the time of writing), so one call a day is effectively
  nothing. Confirm on the AWS bill after the first month.
- **New failure mode:** if the token expires or is revoked, no run starts, so the
  `pipeline-failure` issue (which needs a run) never opens. `docs/external-scheduler.md` covers a
  CloudWatch alarm on failed invocations and a renewal reminder.
