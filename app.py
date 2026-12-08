"""HTTP API for the job feed. Run locally: uvicorn app:app --reload"""
from pathlib import Path

from fastapi import FastAPI

from jobfeed.feed import load, search

DATA = Path(__file__).parent / "data" / "jobs.json"
JOBS = load(DATA)  # 325 posts: small enough to load once at startup

app = FastAPI(title="Job feed")


@app.get("/")
def root():
    return {"endpoints": ["/jobs?city=Pune&q=analyst", "/docs"]}


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Fresher jobs, newest first. Filter by city and/or a role keyword (q)."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
