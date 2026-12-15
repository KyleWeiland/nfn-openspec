/**
 * Dates are shown as absolute dates, never as "3h ago". The site is static: a
 * relative time is worked out once, at build, and is wrong for every reader who
 * arrives later. Everything here reads and prints UTC, so a build gives the same
 * pages whatever the timezone of the machine that runs it.
 */

const HAS_ZONE = /(?:Z|[+-]\d{2}:?\d{2})$/i;

/**
 * Milliseconds since the epoch for a stored date, or NaN. A date-time without an
 * offset is read as UTC (JavaScript would read it as the build machine's local
 * time).
 */
export function parseDate(dateString: string | null | undefined): number {
  if (!dateString) return NaN;
  const s = dateString.trim();
  return new Date(s.includes("T") && !HAS_ZONE.test(s) ? `${s}Z` : s).getTime();
}

/** The value for a <time datetime="..."> attribute, or undefined. */
export function isoDate(dateString: string | null | undefined): string | undefined {
  const time = parseDate(dateString);
  return isNaN(time) ? undefined : new Date(time).toISOString();
}

/**
 * "Dec 13, 2026" (short, for lists) or "December 13, 2026" (long, for the
 * article page). The year is always shown, so no label depends on when the site
 * was built.
 */
export function formatDate(
  dateString: string | null | undefined,
  month: "short" | "long" = "short",
): string {
  const time = parseDate(dateString);
  if (isNaN(time)) return "";
  return new Date(time).toLocaleDateString("en-US", {
    month,
    day: "numeric",
    year: "numeric",
    timeZone: "UTC",
  });
}

/** "Dec 13, 20:37 UTC", for the masthead's "Updated" stamp. */
export function formatStamp(dateString: string | null | undefined): string {
  const time = parseDate(dateString);
  if (isNaN(time)) return "";
  const date = new Date(time);
  const day = date.toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" });
  const clock = date.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: "UTC" });
  return `${day}, ${clock} UTC`;
}

/**
 * Slugify a category name for use in URLs.
 */
export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

/**
 * Truncate text to a target length, breaking at word boundary.
 */
export function truncateText(text: string, maxLength: number = 160): string {
  if (!text || text.length <= maxLength) return text || "";
  const truncated = text.slice(0, maxLength);
  const lastSpace = truncated.lastIndexOf(" ");
  return (lastSpace > 0 ? truncated.slice(0, lastSpace) : truncated) + "…";
}
