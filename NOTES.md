# Notes (Backend track)

- **What broke:** `min_years` took the *last* number (`"0-2 yrs"` became 2), so 59 fresher posts were dropped. `normalize_city` looked up aliases case-sensitively (`"Delhi"`, `"Gurgaon"` and `"Navi Mumbai"` never mapped). `dedupe` was case-sensitive and ignored URLs (25 `?utm_source=feed` copies stayed in). Also `pytest -q` from the README could not import `jobfeed`, so I added `pytest.ini` (`pythonpath = .`).
- **What I changed:** `min_years` now takes the smallest number. City aliases are matched in lower case. `dedupe` keys on the URL with tracking params stripped. Result: 3/3 tests pass, the feed goes from 132 to 206 posts and from 10 to 7 cities.
- **Dedupe choice:** the docstring said company + title + city, but in the data that merges 44 groups of *different* posts (different URLs, dates and experience). URL catches exactly the 25 real copies. Company + title + city is kept only as a fallback when a post has no URL.
- **Added:** `search()` in `feed.py` (normalised city, case-insensitive title match, newest first) and `GET /jobs?city=&q=&fresher_only=` in `app.py` (FastAPI). Plus 9 tests in `tests/test_search.py`.
- **Extra (beyond the one track asked):** a mobile-first page at `/` (`static/index.html`, no framework) with a city filter and search box. It calls `/jobs`, so the frontend and API ship as one app.
- **Threw away:** sorting inside `fresher_feed` (kept its old behaviour; sorting lives in `search`). Guessing level from titles: some "Senior Software Engineer" posts say "Fresher", and I trust the `experience` field as the brief says.
- **Not done / limits:** no pagination; data is loaded once at startup from the JSON file; deployment: _see README / submission_.
- **AI use:** built with Claude Code; prompts are pasted in the submission form.
