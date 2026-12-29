# Proposal

## Why

On 2026-12-19 the daily run finished green and published nothing new. Google answered
every URL-decoding request from the runner with HTTP 429 (a redirect to
`google.com/sorry`), all 80 articles failed, nothing was committed, and the site was
redeployed with the previous day's data. No `pipeline-failure` issue opened, because
`fetch_articles.py` exits 0 whatever happens to the articles. The current spec says so
on purpose: "Complete failure ... exits with status code 0 (pipeline ran successfully,
no data matched criteria)".

It was not the first time. On 2026-11-25 the search step was blocked instead: all nine
queries returned nothing, "Total articles processed: 0", exit 0, green run. Nobody
noticed that one. Those are the only two days since June with a successful fetching run
and no article stored (every other day stored between 41 and 125), so about one run in
thirteen over the last four weeks was silently empty.

The search window is one day (`period: "1d"`), so a blocked day's articles are mostly
gone unless someone re-runs the workflow within about a day. That only happens if
someone is told.

Two details of the December run make it worse than it needs to be:

- `decode_url()` falls back to the undecoded `news.google.com` URL when decoding
  fails, and logs nothing when the decoder answers "not successful" rather than
  raising. Newspaper4k then requests that Google URL, which never yields an article
  (none of the 22,589 stored rows has a `news.google.com` URL). On a blocked day this
  doubles the requests sent to the host that is already rate-limiting us, and the log
  blames extraction ("No text extracted") for what was a decoding failure.
- The run summary has one "Failed" number, so the log does not say which stage failed.

## What Changes

- `fetch_articles.py` exits with status 2 when a run was **empty**: no article stored
  and no duplicate seen. It logs one error line with the counts per stage, and under
  GitHub Actions also prints it as an `::error::` annotation so the reason shows on
  the run page. Exit 0 stays for every other outcome, including a run where every
  result was a duplicate (a second run on the same day) and a run where some articles
  were stored and the rest failed.
- No workflow change is needed for the alert: a non-zero exit already stops the job
  before build, commit and deploy, and `report-status` opens or comments on the
  `pipeline-failure` issue. The site stays on the previous deploy, which is what an
  empty run publishes today anyway.
- An article whose Google News URL cannot be decoded is skipped and counted as a
  decode failure. It is no longer handed to Newspaper4k. Every decode failure is
  logged, including the "not successful" answer.
- The run summary reports results found, stored, duplicates, decode failures and
  extraction failures separately.
- `CLAUDE.md` and `README.md` stop saying that gnews returns direct article URLs; it
  returns Google News URLs that `googlenewsdecoder` resolves.

### Not in this change

- **Automatic retry.** Both blocks started with the first request of the run, which
  points at the runner's shared IP address rather than our request rate, so waiting
  and retrying inside the same job is unlikely to help; a new run gets a new runner.
  The options are a manual re-run from the issue (what this change gives), or the
  workflow dispatching itself once after an empty run (`actions: write` and an
  attempt counter). Decide after seeing how often the issue opens.
- **Failing on a partly blocked run.** Failing the step discards whatever was stored,
  so a run with any stored article stays green. The per-stage counts make a partial
  block visible in the log.
- **Stopping early** once decoding is clearly blocked, a different decoder, proxies,
  or moving the 11:00 UTC start time. There is no evidence yet that the time matters.

## Capabilities

### New Capabilities

_None._

### Modified Capabilities

- `pipeline-orchestration`: the exit status distinguishes an empty run (2) from a run
  that stored or recognised at least one article (0); the summary reports failures
  per stage.
- `article-fetching`: an undecodable Google News URL is skipped instead of being used
  as a fallback.

## Impact

- **Files changed:** `scripts/fetch_articles.py`, `scripts/article_fetching.py`,
  `scripts/test_pipeline.py`, `CLAUDE.md`, `README.md`,
  `docs/architecture-deep-dive.md`, `scripts/README.md` if it describes exit codes.
- **Behaviour on a blocked day:** the run is red, the `pipeline-failure` issue
  mentions both maintainers, and the next successful run closes it. Recovery is
  `gh workflow run daily-build.yml` (or "Re-run all jobs"), ideally the same day.
- **Local runs:** `scripts/run_local.sh` uses `set -e`, so an empty fetch on a
  rate-limited home connection now stops it before the export. The message says to
  run `python scripts/export_for_astro.py` directly to preview existing data.
- **False alarms:** a real day on which nine queries return no results at all has not
  happened in the database's history; if it does, the issue opens once and the next
  run closes it.
- **Rollback:** revert the merge commit.
