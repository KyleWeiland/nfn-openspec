# Spec Delta

## MODIFIED Requirements

### Requirement: Daily automated execution
The workflow SHALL be started once a day by an external scheduler through the `workflow_dispatch` API. The workflow SHALL NOT declare a cron schedule of its own.

#### Scenario: Scheduled daily run
- **WHEN** the clock reaches 11:00 UTC on any day
- **THEN** the external scheduler MUST dispatch the workflow on `main` with the `scheduled` input set to true
- **THEN** the run MUST start within minutes, without manual intervention

#### Scenario: Scheduled run commit message
- **WHEN** a run is dispatched with `scheduled` set to true and data changed
- **THEN** the commit message MUST be "chore: daily article update [skip ci]"

#### Scenario: No in-repository schedule
- **WHEN** the workflow file is read
- **THEN** it MUST NOT contain a `schedule` trigger
