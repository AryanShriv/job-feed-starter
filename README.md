# job-feed-starter (Beep hiring task, backend track)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `app.py` serves it as a search API and a small page. The task is in `ISSUE.md`; what broke and what changed is in `NOTES.md`.

**Live:** [page](https://job-feed-starter-kappa-five.vercel.app/) ·
[API](https://job-feed-starter-kappa-five.vercel.app/jobs?city=Pune&q=analyst) ·
[API docs](https://job-feed-starter-kappa-five.vercel.app/docs) (one FastAPI app on Vercel)

## Run it

```bash
pip install -r requirements-dev.txt   # app + test deps; requirements.txt is runtime only (used by Vercel)
pytest -q                     # 12 tests: the 3 original + 9 for search, the API and the page
uvicorn app:app --reload
```

- http://localhost:8000/ is a mobile-first page with a city filter and search box (`static/index.html`).
- http://localhost:8000/docs has interactive API docs.

## API

`GET /jobs` returns a JSON list of jobs, newest first.

| Param | Default | Meaning |
|---|---|---|
| `city` | all | City, normalised: `pune`, `Bangalore`, `Gurgaon` all work |
| `q` | all | Case-insensitive text in the job title |
| `fresher_only` | `true` | `false` includes experienced roles too |

```bash
curl "http://localhost:8000/jobs?city=Pune&q=analyst"
```

```json
[{"id": "J156", "title": "Data Analyst", "company": "Acme Labs", "city": "Pune",
  "experience": "0-2 yrs", "posted_on": "2026-11-13", "url": "https://jobs.example.com/156"}]
```

In Python: `search(load(), city="Pune", role_contains="analyst")` from `jobfeed.feed`.
