# Tasks

## 1. Decoding

- [ ] 1.1 `article_fetching.decode_url()` returns `None` when a `news.google.com` URL cannot be decoded (exception, `success` false, or no `decoded_url`) and logs a warning with the reason in each case
- [ ] 1.2 `fetch_articles_from_feed()` drops results whose URL is `None` and reports how many it dropped, so the caller can count decode failures without changing the shape of the article dicts
- [ ] 1.3 Tests in `scripts/test_pipeline.py`: decoder raises, decoder returns `{'success': False}`, decoder succeeds, non-Google URL passes through; no test may call the network

## 2. Exit status and summary

- [ ] 2.1 Add a pure function in `fetch_articles.py` that maps the run's counts to an exit code: 2 when stored and duplicates are both 0, otherwise 0
- [ ] 2.2 Track results found, stored, duplicates, decode failures and extraction failures separately and print all five in the summary
- [ ] 2.3 On an empty run log one error line with the counts and a hint (`python scripts/export_for_astro.py` previews existing data; re-run later), print it as `::error::` when `GITHUB_ACTIONS` is `true`, and exit 2
- [ ] 2.4 Tests: the two logged cases reproduce as exit 2 (2026-11-25: 0 results; 2026-12-19: 80 results, 80 decode failures), and exit 0 for 2026-12-18's counts (55 stored, 35 failed), for an all-duplicates run and for one stored article
- [ ] 2.5 Check that `smoke_test.py` and `dependency-check.yml` do not rely on `fetch_articles.py` exiting 0 on an empty run

## 3. Documentation

- [ ] 3.1 `CLAUDE.md`: replace "gnews returns direct article URLs" with what happens (Google News URLs, decoded by `googlenewsdecoder`, skipped when undecodable); add the empty-run rule and exit code 2 under Key Conventions
- [ ] 3.2 `README.md` (line 61 and the troubleshooting section) and `docs/architecture-deep-dive.md`: the same, plus how to recover a blocked day
- [ ] 3.3 `scripts/README.md`: exit codes, if it lists them

## 4. Verify

- [ ] 4.1 `python -m pytest scripts/test_pipeline.py scripts/test_compare_dist.py -q` passes
- [ ] 4.2 Local run of `python scripts/fetch_articles.py` on a working connection exits 0 and prints the five counts
- [ ] 4.3 After merge, the next daily run is green and its summary shows the five counts
- [ ] 4.4 The first time a run is empty, confirm the run is red, the `pipeline-failure` issue opens with the run link, and a manual re-run closes it; then archive this change
