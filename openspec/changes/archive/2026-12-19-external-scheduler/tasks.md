# Tasks

Order matters: 1.x merges before the EventBridge rule
sends the `scheduled` input.

## 0. Token

- [x] 0.1 Kyle creates the fine-grained token per `docs/external-scheduler.md` and shares it with Andrew
- [x] 0.2 Andrew checks it with the `curl` call in `docs/external-scheduler.md` (expect 204)

## 1. Workflow

- [x] 1.1 Remove the `schedule:` trigger and its comment from `.github/workflows/daily-build.yml`
- [x] 1.2 Add a `scheduled` boolean input (default `false`) to `workflow_dispatch`
- [x] 1.3 Commit message: `chore: daily article update [skip ci]` when `inputs.scheduled` is true; the `skip_fetch` and manual messages otherwise
- [x] 1.4 Report the trigger in the `pipeline-failure` issue as `eventbridge` when `inputs.scheduled` is true
- [x] 1.5 Verify the YAML parses and a manual run without inputs still behaves as before (done: manual run 49806485280 on 2026-12-16 13:21 UTC succeeded and committed as "manual article update")

## 2. EventBridge

- [x] 2.1 Create the connection, API destination and rule per `docs/external-scheduler.md` (11:00 UTC)
- [ ] 2.2 Trigger a first run by moving the cron a few minutes ahead; confirm the run and 0 failed invocations; restore the cron (not confirmed at archive time: run 49802973342 on 2026-12-16 13:03 UTC, started with the token, is probably this test; the invocation count is only visible in AWS)
- [ ] 2.3 Create the FailedInvocations alarm (still open at archive time, 2026-12-19; `docs/external-scheduler.md` step 5)

## 3. Documentation

- [x] 3.1 `CLAUDE.md`, `README.md`, `docs/architecture-deep-dive.md`: daily run is started by EventBridge at 11:00 UTC; token owner and expiry date; how to rotate (runbook moved to `docs/external-scheduler.md`)
- [x] 3.2 Confirm three consecutive daily runs start within a few minutes of 11:00 UTC, then archive this change (done: runs on 2026-12-17, -18 and -19 each started at 11:00:45 UTC with `scheduled: true` and succeeded)
