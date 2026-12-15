"""Export articles and categories from SQLite to JSON for Astro."""

import sqlite3
import json
import os
import sys
import logging
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Get repository root (parent of scripts directory)
REPO_ROOT = Path(__file__).parent.parent
DB_PATH = REPO_ROOT / "data" / "articles.db"
ARTICLES_JSON = REPO_ROOT / "data" / "articles.json"
CATEGORIES_JSON = REPO_ROOT / "data" / "categories.json"
META_JSON = REPO_ROOT / "data" / "meta.json"


def _parse_utc(value):
    """Parse a stored ISO date; a value without an offset is read as UTC."""
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def effective_published_date(published_date, created_at):
    """Return the date the site should show and sort by.

    An article cannot have been published after we fetched it. Publishers do
    claim that (a collection page dated next June, a local time stored without
    its offset), and such a row would otherwise lead the homepage until its
    date arrived. When the published date is later than `created_at`, or cannot
    be read at all, `created_at` is used instead. The database row is not
    changed.
    """
    if not created_at:
        return published_date
    try:
        fetched = _parse_utc(created_at)
    except (ValueError, AttributeError):
        return published_date
    try:
        published = _parse_utc(published_date)
    except (ValueError, AttributeError):
        return created_at
    return created_at if published > fetched else published_date


def extract_source_name(url):
    """Extract a clean domain name from a URL, stripping www. prefix."""
    try:
        parsed = urlparse(url)
        domain = parsed.hostname or ""
        if domain.startswith("www."):
            domain = domain[4:]
        return domain
    except Exception:
        return ""


def clean_title(title):
    """Strip the ' - Source' suffix from article titles.

    Uses the last ' - ' delimiter to avoid removing hyphens in the actual title.
    """
    if " - " in title:
        return title.rsplit(" - ", 1)[0].strip()
    return title


def export_articles():
    """Export all articles from SQLite to JSON, ordered by date descending.

    Returns:
        List of article dictionaries, or None if export fails
    """
    try:
        # Ensure data directory exists
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)

        # Check if database exists
        if not DB_PATH.exists():
            logging.error(f"Database file not found: {DB_PATH}")
            return None

        # Connect to database
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        cursor = conn.cursor()

        # Fetch all articles, ordered by published_date descending (newest first)
        cursor.execute("""
            SELECT id, title, source_url, summary, category, published_date, slug,
                   extraction_method, created_at
            FROM articles
            ORDER BY published_date DESC
        """)

        # Convert rows to dictionaries, adding source_name and cleaning titles
        articles = []
        last_fetch = None
        for row in cursor.fetchall():
            article = dict(row)
            created_at = article.pop('created_at')
            if created_at and (last_fetch is None or created_at > last_fetch):
                last_fetch = created_at
            article['published_date'] = effective_published_date(
                article['published_date'], created_at)
            article['source_name'] = extract_source_name(article['source_url'])
            article['title'] = clean_title(article['title'])
            articles.append(article)

        # Write to JSON
        try:
            with ARTICLES_JSON.open('w', encoding='utf-8') as f:
                json.dump(articles, f, indent=2, ensure_ascii=False)
        except IOError as e:
            logging.error(f"Failed to write {ARTICLES_JSON}: {e}")
            conn.close()
            return None

        # When the newest article was fetched: the masthead's "Updated" stamp.
        # created_at is always written as UTC without an offset, so the string
        # comparison above is a time comparison.
        try:
            with META_JSON.open('w', encoding='utf-8') as f:
                json.dump({"last_fetch": last_fetch}, f, indent=2)
                f.write("\n")
        except IOError as e:
            logging.error(f"Failed to write {META_JSON}: {e}")
            conn.close()
            return None

        conn.close()
        logging.info(f"Exported {len(articles)} articles to {ARTICLES_JSON}")
        return articles

    except sqlite3.Error as e:
        logging.error(f"Database error during article export: {e}")
        return None
    except Exception as e:
        logging.error(f"Unexpected error during article export: {e}")
        return None


def export_categories(articles):
    """Export unique categories to JSON, sorted alphabetically.

    Args:
        articles: List of article dictionaries

    Returns:
        List of category strings, or None if export fails
    """
    try:
        # Extract unique categories
        categories = sorted(set(article['category'] for article in articles))

        # Write to JSON
        try:
            with CATEGORIES_JSON.open('w', encoding='utf-8') as f:
                json.dump(categories, f, indent=2, ensure_ascii=False)
        except IOError as e:
            logging.error(f"Failed to write {CATEGORIES_JSON}: {e}")
            return None

        logging.info(f"Exported {len(categories)} categories to {CATEGORIES_JSON}")
        return categories

    except Exception as e:
        logging.error(f"Error during category export: {e}")
        return None


def main():
    """Main export function."""
    logging.info("Exporting data from SQLite to JSON...")

    # Export articles
    articles = export_articles()
    if articles is None:
        logging.error("Article export failed. Exiting.")
        sys.exit(1)

    # Export categories
    categories = export_categories(articles)
    if categories is None:
        logging.error("Category export failed. Exiting.")
        sys.exit(1)

    logging.info("Export complete!")
    logging.info(f"  Articles: {len(articles)}")
    logging.info(f"  Categories: {', '.join(categories)}")
    sys.exit(0)


if __name__ == "__main__":
    main()
