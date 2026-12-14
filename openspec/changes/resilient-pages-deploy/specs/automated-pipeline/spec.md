# Spec Delta

## MODIFIED Requirements

### Requirement: Daily automated execution
The workflow SHALL execute automatically once a day using a cron schedule trigger set away from the top of the hour.

#### Scenario: Scheduled daily run
- **WHEN** the clock reaches 05:17 UTC on any day
- **THEN** the workflow is queued automatically without manual intervention

#### Scenario: Off-peak schedule
- **WHEN** the cron expression is read
- **THEN** its minute field MUST NOT be 0, because GitHub delays or drops scheduled runs queued at the top of the hour

### Requirement: Pipeline execution sequence
The workflow SHALL execute the following steps in order: fetch articles, export data, build site, commit changes, deploy to Pages. Deployment SHALL run as a separate job in the same workflow run.

#### Scenario: Successful pipeline execution
- **WHEN** the workflow runs
- **THEN** it MUST execute fetch_articles.py before export_for_astro.py
- **THEN** it MUST export data before building the Astro site
- **THEN** it MUST build the site before committing data changes
- **THEN** it MUST commit changes before deploying to GitHub Pages

#### Scenario: Deploy follows build in the same run
- **WHEN** the build job succeeds
- **THEN** the deploy job MUST start in the same workflow run without waiting for another trigger
- **THEN** the deploy job MUST NOT run when the build job fails
