/**
 * "More in <category>": which articles to list beside an article.
 *
 * First, articles in the same category from the 30 days either side whose titles
 * share distinctive words with this one, best match first. Then, if that leaves
 * fewer than four, the articles nearest in time, alternating newer and older.
 * A title that is nearly the same as this article's, or as one already picked, is
 * skipped: the same wire story from five outlets should not fill the list.
 *
 * Everything is derived from the article list alone, with fixed tie-breaks, so
 * two builds of the same data give the same lists.
 */
import { articlesByCategory, articleTime, type Article } from "./articles";

const MAX_RELATED = 4;
const WINDOW_MS = 30 * 24 * 60 * 60 * 1000;
/** Below this similarity a keyword match is noise. */
const MIN_SIMILARITY = 0.18;
/** At or above this, two titles are the same story. */
const SAME_STORY = 0.8;

const STOP_WORDS = new Set(
  (
    "the a an and or of to in on for with at by from as is are was be has have its it this that " +
    "new how why what will can after over into amid says say more than not but you your our their " +
    "his her about just now out up all may could would first"
  ).split(" "),
);

interface Entry {
  article: Article;
  time: number;
  /** Title word -> weight. Words that are rare within the category weigh more. */
  weights: Map<string, number>;
  norm: number;
}

function titleWords(title: string): string[] {
  const words = title.toLowerCase().match(/[a-z0-9]+/g) ?? [];
  return [...new Set(words)].filter((word) => word.length > 2 && !STOP_WORDS.has(word));
}

/** Cosine similarity of two titles' weighted words, 0 to 1. */
function similarity(a: Entry, b: Entry): number {
  let shared = 0;
  for (const [word, weight] of a.weights) {
    if (b.weights.has(word)) shared += weight * weight;
  }
  return shared / (a.norm * b.norm);
}

// slug -> the article's category list and its position in it.
const index = new Map<string, { list: Entry[]; position: number }>();

for (const articles of articlesByCategory.values()) {
  const words = articles.map((article) => titleWords(article.title));
  const documentCount = new Map<string, number>();
  for (const list of words) {
    for (const word of list) documentCount.set(word, (documentCount.get(word) ?? 0) + 1);
  }
  const list: Entry[] = articles.map((article, i) => {
    const weights = new Map(
      words[i].map((word) => [word, Math.log(articles.length / documentCount.get(word)!)] as const),
    );
    let sum = 0;
    for (const weight of weights.values()) sum += weight * weight;
    return { article, time: articleTime(article), weights, norm: Math.sqrt(sum) || 1 };
  });
  list.forEach((entry, position) => index.set(entry.article.slug, { list, position }));
}

/** Up to four articles to show beside the article with this slug. */
export function relatedArticles(slug: string): Article[] {
  const found = index.get(slug);
  if (!found) return [];
  const { list, position } = found;
  const self = list[position];

  // The list is newest first: lower positions are newer, higher are older.
  const candidates: { entry: Entry; position: number; score: number }[] = [];
  for (let i = position - 1; i >= 0 && list[i].time - self.time <= WINDOW_MS; i--) {
    candidates.push({ entry: list[i], position: i, score: similarity(self, list[i]) });
  }
  for (let i = position + 1; i < list.length && self.time - list[i].time <= WINDOW_MS; i++) {
    candidates.push({ entry: list[i], position: i, score: similarity(self, list[i]) });
  }

  const picked: Entry[] = [];
  const isNew = (entry: Entry) =>
    !picked.includes(entry) && picked.every((other) => similarity(other, entry) < SAME_STORY);

  candidates
    .filter((c) => c.score >= MIN_SIMILARITY && c.score < SAME_STORY)
    .sort((a, b) => b.score - a.score || a.position - b.position)
    .forEach((c) => {
      if (picked.length < MAX_RELATED && isNew(c.entry)) picked.push(c.entry);
    });

  for (
    let distance = 1;
    picked.length < MAX_RELATED && (position - distance >= 0 || position + distance < list.length);
    distance++
  ) {
    for (const i of [position - distance, position + distance]) {
      const entry = list[i];
      if (
        entry &&
        picked.length < MAX_RELATED &&
        similarity(self, entry) < SAME_STORY &&
        isNew(entry)
      ) {
        picked.push(entry);
      }
    }
  }

  return picked.map((entry) => entry.article);
}
