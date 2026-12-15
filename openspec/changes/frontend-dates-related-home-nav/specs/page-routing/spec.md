# Spec Delta

## MODIFIED Requirements

### Requirement: Home page with pagination
The system SHALL provide a home page at `/` that summarises the newest articles. The home page is a single page; paginated listings live on the category pages.

#### Scenario: Latest
- **WHEN** a user visits the root URL
- **THEN** the page MUST lead with the five newest articles, taking at most one from each category

#### Scenario: More headlines
- **WHEN** more articles exist than Latest shows
- **THEN** the six next newest MUST follow, each labelled with its category

#### Scenario: Category blocks
- **WHEN** the home page is rendered
- **THEN** each category MUST show its three newest articles and one link to all of its articles, with the count
- **THEN** every block in the grid MUST be the same height

#### Scenario: Newest first ordering
- **WHEN** articles are ordered
- **THEN** they MUST be ordered by published date descending, compared as instants in time

#### Scenario: Pagination size
- **WHEN** articles are displayed on a category page
- **THEN** a maximum of 20 articles MUST be shown per page
