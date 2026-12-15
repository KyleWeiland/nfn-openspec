# Tasks

Deferred until the token exists. Order matters: 1.x merges before the EventBridge rule
sends the `scheduled` input.

## 0. Token

- [ ] 0.1 Kyle creates the fine-grained token per `setup.md` and shares it with Andrew
- [ ] 0.2 Andrew checks it with the `curl` call in `setup.md` (expect 204)

## 1. Workflow

- [ ] 1.1 Remove the `schedule:` trigger and its comment from `.github/workflows/daily-build.yml`
- [ ] 1.2 Add a `scheduled` boolean input (default `false`) to `workflow_dispatch`
- [ ] 1.3 Commit message: `chore: daily article update [skip ci]` when `inputs.scheduled` is true; the `skip_fetch` and manual messages otherwise
- [ ] 1.4 Report the trigger in the `pipeline-failure` issue as `eventbridge` when `inputs.scheduled` is true
- [ ] 1.5 Verify the YAML parses and a manual run without inputs still behaves as before

## 2. EventBridge

- [ ] 2.1 Create the connection, API destination and rule per `setup.md` (11:00 UTC)
- [ ] 2.2 Trigger a first run by moving the cron a few minutes ahead; confirm the run and 0 failed invocations; restore the cron
- [ ] 2.3 Create the FailedInvocations alarm

## 3. Documentation

- [ ] 3.1 `CLAUDE.md`, `README.md`, `docs/architecture-deep-dive.md`: daily run is started by EventBridge at 11:00 UTC; token owner and expiry date; how to rotate
- [ ] 3.2 Confirm three consecutive daily runs start within a few minutes of 11:00 UTC, then archive this change
