# job-feed-starter (Beep hiring task, backend track)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `app.py` serves it as a search API. The task is in `ISSUE.md`; what broke and what changed is in `NOTES.md`.

## Run it

```bash
pip install -r requirements.txt
pytest -q                     # 11 tests: the 3 original + 8 for search and the API
uvicorn app:app --reload      # then open http://localhost:8000/docs
```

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
