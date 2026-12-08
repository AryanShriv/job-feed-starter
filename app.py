"""HTTP API for the job feed, plus a small page at /. Run locally: uvicorn app:app --reload"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

ROOT = Path(__file__).parent
JOBS = load(ROOT / "data" / "jobs.json")  # 325 posts: small enough to load once at startup

app = FastAPI(title="Job feed")


@app.get("/", include_in_schema=False)
def page():
    """Mobile-first page that shows the fresher feed using /jobs."""
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Fresher jobs, newest first. Filter by city and/or a role keyword (q)."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
