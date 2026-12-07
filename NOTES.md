# NOTES
**What broke:** `min_years` took the highest number ("0-2 yrs" -> 2). `normalize_city` matched aliases case-sensitively. `dedupe` compared raw strings, so case, city aliases and `?utm_` URLs slipped through.
**Hidden bug the tests missed:** `fresher_feed` ran dedupe *before* the fresher filter. 40 duplicate groups disagree on experience, so a "3-5 years" copy could knock out the "Fresher" copy. Filtering first brings back 12 fresher posts (164 -> 176).
**Changed:** fixed the three functions. Dedupe now treats aliases as one city and strips tracking params. `load()` path is relative to the repo, not the cwd. Added `search()` (newest first, `id` breaks ties, never mutates input), a FastAPI `GET /jobs`, and 9 tests in `tests/test_search.py`. `tests/test_feed.py` is untouched.
**Judgment calls:** "Remote" is its own city, so `city=Pune` excludes it. I kept the given aliases, but "Navi Mumbai" -> "Mumbai" is a product decision (it's a separate city) and is worth a second look.
**Data I flagged but did not touch:** 16 of 24 "Senior Software Engineer" posts are tagged Fresher/Internship. Probably bad data, but dropping them silently would hide it, so they stay in the feed.
**Threw away:** pandas and a database (325 rows fit in memory), a fuzzy title match (substring is predictable and testable), and picking the "newest" copy when deduping (first copy wins, so behaviour matches the original).
**Could not do / limits:** no pagination, and `q` matches the title only, not the company. The free Render tier sleeps, so the first request takes ~30s.
