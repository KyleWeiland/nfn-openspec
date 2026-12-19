# Spec Delta

## MODIFIED Requirements

### Requirement: Google News URL decoding
The system SHALL decode Google News internal URLs (matching `news.google.com`) to actual article URLs using the `googlenewsdecoder` library before passing them to the processing stage. A Google News URL that cannot be decoded SHALL NOT be passed to the processing stage.

#### Scenario: Google News internal URL decoded
- **WHEN** gnews returns a URL matching `news.google.com/rss/articles/...`
- **THEN** the system decodes it to the actual article URL before processing

#### Scenario: Decoding fails
- **WHEN** `googlenewsdecoder` raises an exception, reports failure or returns no decoded URL
- **THEN** the system MUST log a warning naming the article and the reason
- **THEN** the system MUST skip the article and count it as a decode failure

#### Scenario: Non-Google URL passed through
- **WHEN** gnews returns a URL that does not contain `news.google.com`
- **THEN** the system uses it as-is without decoding
