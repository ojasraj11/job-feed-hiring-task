# job-feed (Pehla Kadam hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it over HTTP.

**Live API:** https://job-feed-hiring-task.onrender.com/jobs?city=Pune&q=analyst  (interactive docs at `/docs`)

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q                      # 12 tests
uvicorn app:app --reload       # http://127.0.0.1:8000/jobs?city=Pune&q=analyst
```

`GET /jobs` query params: `city` (aliases ok: `bangalore`, `gurgaon`), `q` (title text), `fresher_only` (default `true`). Returns a JSON list, newest first.

See `NOTES.md` for what broke and what changed.
