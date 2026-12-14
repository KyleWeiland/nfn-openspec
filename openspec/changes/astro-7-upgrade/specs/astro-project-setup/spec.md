# Spec Delta

## MODIFIED Requirements

### Requirement: Required dependencies
The system SHALL include necessary npm dependencies for Astro static site generation.

#### Scenario: Astro core dependency
- **WHEN** package.json is read
- **THEN** astro package MUST be listed in dependencies

#### Scenario: Supported Astro release
- **WHEN** the astro version in package.json is changed
- **THEN** the new version MUST belong to a major release line that receives security fixes at the time of the change

#### Scenario: Node version requirement
- **WHEN** package.json is read
- **THEN** engines.node MUST specify version 22.23.4 or higher
- **THEN** it MUST be at least the minimum Node.js version the pinned astro version declares

## ADDED Requirements

### Requirement: Static output with framework runtime only
The system SHALL configure Astro for static output mode, shipping no application JavaScript beyond the framework's own navigation runtime.

#### Scenario: Static output mode
- **WHEN** the Astro config is read
- **THEN** output MUST be set to 'static'

#### Scenario: Framework navigation runtime only
- **WHEN** the site is built
- **THEN** every JavaScript file in the output directory MUST come from the framework's link prefetching or client-side page navigation
- **THEN** no client-side UI framework and no project-authored script MUST be included in the output directory

#### Scenario: Whitespace between inline elements preserved
- **WHEN** the site is built
- **THEN** whitespace that separates inline elements in the templates MUST still separate them in the generated HTML

### Requirement: Stable output across framework upgrades
A change to the Astro version or its build configuration SHALL leave the set of generated pages and their visible text unchanged, unless the change states otherwise.

#### Scenario: Same pages after an upgrade
- **WHEN** the site is built from the same data before and after a framework upgrade
- **THEN** both builds MUST contain the same set of page paths

#### Scenario: Same visible text after an upgrade
- **WHEN** the site is built from the same data before and after a framework upgrade
- **THEN** the visible text of every page MUST be identical, ignoring build-time-relative timestamps

#### Scenario: Same links and labels after an upgrade
- **WHEN** the site is built from the same data before and after a framework upgrade
- **THEN** every link target, metadata value and element label (title, alt, aria-label) MUST be identical on every page

#### Scenario: Vendor-prefixed styles preserved
- **WHEN** the site is built before and after a framework upgrade
- **THEN** every vendor-prefixed property and value in the stylesheet before the upgrade MUST still be present after it

#### Scenario: Browser support preserved
- **WHEN** the site is built before and after a framework upgrade
- **THEN** the stylesheet MUST NOT use syntax that the browsers targeted before the upgrade do not support, such as range-syntax media queries in place of min-width

#### Scenario: Markup differences explained
- **WHEN** the two builds differ in markup, other attribute values, assets or inline code
- **THEN** each group of differences MUST be explained before the upgrade is merged

## REMOVED Requirements

### Requirement: Static output configuration
**Reason**: Its "Zero JavaScript shipping" scenario has been untrue since the redesign added link prefetching and the client router; the site ships about 14 KB of framework navigation runtime.
**Migration**: Replaced by "Static output with framework runtime only", which keeps the static output scenario and states what JavaScript is allowed.
