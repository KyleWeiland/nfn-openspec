# Astro Project Setup Specification

## Purpose

Defines how the Astro project in site/ is initialized and configured to produce a fully static build suitable for GitHub Pages.

## Requirements

### Requirement: Astro project initialization
The system SHALL create an Astro project in the `site/` directory at the repository root.

#### Scenario: Project directory creation
- **WHEN** the Astro project is initialized
- **THEN** a `site/` directory MUST exist at repository root with Astro scaffolding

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

### Requirement: GitHub Pages base path
The system SHALL configure a base path for GitHub Pages deployment.

#### Scenario: Base path configuration
- **WHEN** the Astro config is read
- **THEN** a base path placeholder MUST be configured for future deployment URL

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

### Requirement: Build and dev scripts
The system SHALL provide npm scripts for development and production builds.

#### Scenario: Development server script
- **WHEN** npm run dev is executed
- **THEN** a local development server MUST start

#### Scenario: Production build script
- **WHEN** npm run build is executed
- **THEN** static HTML/CSS files MUST be generated in dist/ directory

#### Scenario: Preview script
- **WHEN** npm run preview is executed
- **THEN** the built site MUST be served locally for testing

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
