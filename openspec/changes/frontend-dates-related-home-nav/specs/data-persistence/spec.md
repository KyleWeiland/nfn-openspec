# Spec Delta

## MODIFIED Requirements

### Requirement: JSON files persistence
The workflow SHALL commit the updated articles.json, categories.json and meta.json files back to the repository after export.

#### Scenario: JSON export commit
- **WHEN** export_for_astro.py creates articles.json, categories.json and meta.json
- **THEN** the workflow MUST add all three files to git staging
- **THEN** the workflow MUST commit them with the database in a single commit
