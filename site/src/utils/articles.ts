/**
 * The article list, sorted once and grouped by category once.
 *
 * Pages import this instead of sorting data/articles.json themselves. The module
 * is evaluated a single time per build, so 22,000 article pages share one sort
 * where each used to filter and sort the whole list again.
 */
import raw from "../../../data/articles.json";
import { parseDate } from "./formatTime";

export type Article = (typeof raw)[number];

const times = new Map<string, number>();
for (const article of raw) {
  const time = parseDate(article.published_date);
  times.set(article.slug, isNaN(time) ? 0 : time);
}

/** Publication time in milliseconds; 0 when the stored date cannot be read. */
export function articleTime(article: { slug: string }): number {
  return times.get(article.slug) ?? 0;
}

/** Every article, newest first. Equal times keep the order of the export. */
export const sortedArticles: Article[] = [...raw].sort(
  (a, b) => articleTime(b) - articleTime(a),
);

/** Each category's articles, newest first. */
export const articlesByCategory = new Map<string, Article[]>();
for (const article of sortedArticles) {
  const list = articlesByCategory.get(article.category);
  if (list) list.push(article);
  else articlesByCategory.set(article.category, [article]);
}
