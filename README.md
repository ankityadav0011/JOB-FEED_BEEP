# job-feed-starter

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and exposes `search()`.

## Run
```bash
pip install -r requirements.txt
pytest -q                         # 11 tests
uvicorn app:app --reload          # http://127.0.0.1:8000/docs
```

## API
`GET /jobs?city=Pune&q=analyst&fresher_only=true` returns a JSON list, newest first.
- `city`: case-insensitive; aliases work (`bangalore` finds Bengaluru).
- `q`: text the job title must contain.
- `fresher_only`: default `true`. `422` on invalid values or a `q` over 100 characters.

`GET /health` returns `{"status":"ok","jobs_loaded":325}`.

## Deploy (Render)
Build command `pip install -r requirements.txt`, start command `uvicorn app:app --host 0.0.0.0 --port $PORT`.

See `NOTES.md` for what broke and what changed.

https://job-feed-beep.onrender.com/health should show {"status":"ok","jobs_loaded":325}.
https://job-feed-beep.onrender.com/jobs?city=Pune&q=analyst should show one Data Analyst post in Pune.
https://job-feed-beep.onrender.com/docs should open the API page
