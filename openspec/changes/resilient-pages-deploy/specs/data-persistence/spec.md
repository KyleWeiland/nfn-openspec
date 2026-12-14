# Spec Delta

## MODIFIED Requirements

### Requirement: Repository checkout
The workflow SHALL check out the repository in a way that allows committing and pushing data files, without downloading history it does not need.

#### Scenario: Shallow repository checkout
- **WHEN** the workflow begins
- **THEN** it MUST check out only the latest commit of the branch
- **THEN** it MUST use the GITHUB_TOKEN for checkout authentication
