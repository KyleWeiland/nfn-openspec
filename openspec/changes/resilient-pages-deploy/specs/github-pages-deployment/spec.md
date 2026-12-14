# Spec Delta

## MODIFIED Requirements

### Requirement: GitHub Pages configuration
The workflow SHALL configure GitHub Pages environment using the official configure-pages action.

#### Scenario: Pages environment setup
- **WHEN** the workflow prepares for deployment
- **THEN** it MUST use the official actions/configure-pages action to set up the Pages environment
- **THEN** the configuration MUST complete successfully before artifact upload

### Requirement: Artifact upload
The workflow SHALL upload the built Astro site from site/dist/ as a Pages artifact.

#### Scenario: Built site upload
- **WHEN** the Astro build completes successfully
- **THEN** the workflow MUST upload the site/dist directory using the official actions/upload-pages-artifact action
- **THEN** the artifact MUST be prepared for Pages deployment

### Requirement: Pages deployment
The workflow SHALL deploy the uploaded artifact to GitHub Pages using the official deploy-pages action, in a job separate from the one that uploads the artifact.

#### Scenario: Successful deployment
- **WHEN** the Pages artifact is uploaded
- **THEN** the workflow MUST use the official actions/deploy-pages action to deploy
- **THEN** the deployment MUST complete and the site MUST be accessible at the GitHub Pages URL

#### Scenario: Separate deploy job
- **WHEN** the job that uploads the artifact succeeds
- **THEN** a deploy job that depends on it MUST deploy the artifact in the same workflow run
- **THEN** the deploy job MUST declare the github-pages environment

#### Scenario: Deploy re-run
- **WHEN** the deploy job fails and is re-run on its own within the artifact's retention period
- **THEN** it MUST deploy the already-uploaded artifact without fetching or building again

### Requirement: Deployment failure handling
The workflow SHALL retry a failed deployment once, and fail the deploy job if the retry also fails.

#### Scenario: Transient deployment failure
- **WHEN** the first deploy attempt fails
- **THEN** the workflow MUST wait and make a second attempt
- **THEN** the job MUST succeed if the second attempt succeeds

#### Scenario: Deployment failure
- **WHEN** both deploy attempts fail
- **THEN** the workflow job MUST be marked as failed
- **THEN** the failure MUST be visible in the GitHub Actions UI for debugging
- **THEN** the failure MUST be reported the same way as a failure of the build job

## ADDED Requirements

### Requirement: Supported action versions
The workflows SHALL use action versions that run on a Node.js runtime GitHub currently supports, and Dependabot SHALL propose their updates.

#### Scenario: Action updates proposed
- **WHEN** a new version of an action used by a workflow is released
- **THEN** Dependabot MUST propose it through the github-actions ecosystem, major versions included
