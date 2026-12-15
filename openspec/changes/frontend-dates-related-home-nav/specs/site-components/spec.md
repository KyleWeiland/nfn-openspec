# Spec Delta

## MODIFIED Requirements

### Requirement: Navbar component
The system SHALL provide a Navbar component for site navigation that needs no script.

#### Scenario: Site branding
- **WHEN** the Navbar is rendered
- **THEN** it MUST display "NoFrills.news" as a linked site name

#### Scenario: Tagline
- **WHEN** the Navbar is rendered
- **THEN** it MUST display a tagline describing the site

#### Scenario: Last updated
- **WHEN** `data/meta.json` gives the time of the last fetch
- **THEN** the masthead MUST show it as "Updated <date>, <time> UTC"
- **THEN** the build MUST still succeed when the file is absent, without the stamp

#### Scenario: Category links
- **WHEN** the Navbar is rendered
- **THEN** it MUST display links to all categories from categories.json

#### Scenario: Home link
- **WHEN** the Navbar is rendered
- **THEN** it MUST include a link to the home page

#### Scenario: Narrow screens
- **WHEN** the Navbar is viewed below 1200px
- **THEN** the category links MUST be inside a "Categories" disclosure that is closed until activated
- **THEN** the disclosure MUST name the current category when there is one
- **THEN** each link MUST be at least 44px tall
- **THEN** the links MUST NOT require sideways scrolling

#### Scenario: Desktop layout
- **WHEN** the Navbar is viewed at 1200px or wider
- **THEN** category links MUST be displayed in a single row no wider than 1500px
- **THEN** the current category MUST be marked

## ADDED Requirements

### Requirement: Absolute dates
The site SHALL show article dates as absolute dates that do not depend on when the site was built.

#### Scenario: List date
- **WHEN** an article is shown in a list
- **THEN** its date MUST read like "Dec 13, 2026" inside a `<time>` element with a machine-readable `datetime`

#### Scenario: No relative times
- **WHEN** any page is built
- **THEN** it MUST NOT contain a time relative to the build, such as "3h ago" or "just now"

#### Scenario: Timezone independence
- **WHEN** the same data is built on machines in different timezones
- **THEN** the dates and the order of articles MUST be identical

### Requirement: Related articles
The article page SHALL list up to four other articles from the same category, chosen for that article.

#### Scenario: Keyword matches first
- **WHEN** articles in the same category within 30 days share distinctive title words with the article
- **THEN** they MUST be listed first, best match first

#### Scenario: Backfill by time
- **WHEN** fewer than four keyword matches exist
- **THEN** the list MUST be filled with the articles nearest in time

#### Scenario: No repeats of one story
- **WHEN** a candidate's title is nearly identical to the article's or to one already listed
- **THEN** it MUST be skipped

#### Scenario: Deterministic
- **WHEN** the same data is built twice
- **THEN** every article MUST get the same list
