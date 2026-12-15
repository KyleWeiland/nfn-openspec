# Spec Delta

## ADDED Requirements

### Requirement: Published date not later than fetch
The export SHALL NOT give an article a published date later than the time it was fetched.

#### Scenario: Future-dated row
- **WHEN** a row's `published_date` is later than its `created_at`
- **THEN** the exported `published_date` MUST be the `created_at` value
- **THEN** the database row MUST NOT be modified

#### Scenario: Ordinary row
- **WHEN** a row's `published_date` is not later than its `created_at`
- **THEN** the exported `published_date` MUST be the stored value, unchanged

#### Scenario: Unreadable date
- **WHEN** a row's `published_date` cannot be parsed
- **THEN** the exported `published_date` MUST be the `created_at` value

### Requirement: Export metadata
The export SHALL write `data/meta.json` with the time of the newest fetch.

#### Scenario: Last fetch
- **WHEN** the export script is executed
- **THEN** `data/meta.json` MUST contain `last_fetch`, the greatest `created_at` in the database
