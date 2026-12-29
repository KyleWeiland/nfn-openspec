# Spec Delta

## MODIFIED Requirements

### Requirement: Logging output
The system SHALL log informational messages for successful operations and error messages for failures to standard output, and SHALL end each run with a summary that counts failures per stage.

#### Scenario: Successful article processing
- **WHEN** an article is successfully stored
- **THEN** the system logs a message indicating title and category

#### Scenario: Error logging
- **WHEN** any error occurs
- **THEN** the system logs the error with context (URL, feed, stage)

#### Scenario: Run summary
- **WHEN** the run finishes
- **THEN** the summary MUST report the number of search results found, articles stored, duplicates skipped, URL decode failures and extraction failures as separate numbers

### Requirement: Exit status
The system SHALL exit with status code 0 when at least one article was stored or recognised as a duplicate, regardless of individual failures, and SHALL exit with status code 2 when the run was empty.

#### Scenario: Partial success
- **WHEN** 5 of 10 articles fail but 5 succeed
- **THEN** the script exits with status code 0

#### Scenario: Only duplicates
- **WHEN** no article is stored and at least one result is skipped as a duplicate
- **THEN** the script exits with status code 0

#### Scenario: Every article fails
- **WHEN** search results are found, none is a duplicate and none is stored
- **THEN** the script MUST log an error with the per-stage counts and exit with status code 2

#### Scenario: No search results at all
- **WHEN** every configured query returns no results
- **THEN** the script MUST log an error and exit with status code 2

#### Scenario: Empty run under GitHub Actions
- **WHEN** the run was empty and the `GITHUB_ACTIONS` environment variable is `true`
- **THEN** the error MUST also be printed as an `::error::` workflow annotation
