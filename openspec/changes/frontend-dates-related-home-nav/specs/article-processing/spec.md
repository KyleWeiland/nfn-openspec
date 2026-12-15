# Spec Delta

## ADDED Requirements

### Requirement: Published date resolution
The pipeline SHALL store a published date that is never later than the time of the fetch.

#### Scenario: Date in the future
- **WHEN** the date from gnews or Newspaper4k is later than the current UTC time
- **THEN** the current UTC time MUST be stored instead

#### Scenario: Date without an offset
- **WHEN** the date has no timezone offset
- **THEN** it MUST be compared as UTC

#### Scenario: No date available
- **WHEN** neither source gives a date
- **THEN** the current UTC time MUST be stored
