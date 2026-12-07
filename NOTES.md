# Notes
- **Broke 1:** `normalize_city` looked up aliases without lowercasing, so "Bangalore"/"BANGALORE" skipped the alias. Now looks up `c.lower()`.
- **Broke 2:** `min_years` took the last number (`nums[-1]`), so "0-2 yrs" read as 2 and "1-3 years" as 3. Now takes the smallest number.
- **Broke 3:** `dedupe` compared raw strings, so "DATA ANALYST"/"pune" and "bangalore"/"Bengaluru" counted as different posts. The key is now lowercased, stripped and uses the cleaned city. The url is not in the key, so `?utm_source=` can't matter.
- **Judgement call (no test asks for it):** freshers are now filtered *before* deduping. Otherwise a senior post with the same company/title/city, earlier in the file, hid 12 fresher posts. One-line revert in `_clean`.
- **Added:** `search()` in `jobfeed/feed.py` (city is alias/case-insensitive, `role_contains` is a case-insensitive title match, newest first); FastAPI `GET /jobs?city=&q=&fresher_only=` in `app.py`; root `conftest.py` so plain `pytest -q` can import; 8 new tests. The 3 original tests are untouched.
- **Threw away:** pagination, a database and caching (not asked; 325 rows). Also considered keeping the *newest* duplicate, but kept the existing "first one wins".
- **Limits:** not deployed yet. "Delhi" posts show as "New Delhi" (existing alias). Tested only on the 325-row file, and I have not seen your hidden tests.
