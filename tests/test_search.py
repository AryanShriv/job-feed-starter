from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import search

JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "A", "city": "pune", "experience": "Fresher",
     "posted_on": "2026-11-01", "url": "https://x/1"},
    {"id": "2", "title": "DATA ANALYST", "company": "A", "city": "PUNE", "experience": "Fresher",
     "posted_on": "2026-11-01", "url": "https://x/1?utm_source=feed"},  # duplicate of 1
    {"id": "3", "title": "Backend Engineer", "company": "B", "city": "Bangalore", "experience": "0-2 yrs",
     "posted_on": "2026-11-20", "url": "https://x/3"},
    {"id": "4", "title": "Senior Data Analyst", "company": "C", "city": "Pune", "experience": "5+ years",
     "posted_on": "2026-11-25", "url": "https://x/4"},
    {"id": "5", "title": "Business Analyst", "company": "D", "city": "Gurgaon", "experience": "Internship",
     "posted_on": "2026-11-10", "url": "https://x/5"},
]


def ids(jobs):
    return [j["id"] for j in jobs]


def test_search_defaults_to_fresher_feed_newest_first():
    assert ids(search(JOBS)) == ["3", "5", "1"]


def test_search_city_is_normalised():
    assert ids(search(JOBS, city="Pune")) == ["1"]
    assert ids(search(JOBS, city="bengaluru")) == ids(search(JOBS, city="BANGALORE")) == ["3"]
    assert ids(search(JOBS, city="Gurugram")) == ["5"]


def test_search_role_contains_is_case_insensitive():
    assert ids(search(JOBS, role_contains="ANALYST")) == ["5", "1"]


def test_search_fresher_only_false_includes_experienced():
    assert ids(search(JOBS, city="pune", role_contains="analyst", fresher_only=False)) == ["4", "1"]


def test_search_blank_filters_are_ignored_and_input_untouched():
    assert ids(search(JOBS, city="", role_contains="  ")) == ids(search(JOBS))
    assert JOBS[0]["city"] == "pune"


def test_search_no_match_returns_empty_list():
    assert search(JOBS, city="Atlantis") == []


client = TestClient(app)


def test_jobs_endpoint_filters_and_sorts():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
    dates = [j["posted_on"] for j in body]
    assert dates == sorted(dates, reverse=True)


def test_jobs_endpoint_defaults_to_whole_fresher_feed():
    assert len(client.get("/jobs").json()) == 206


def test_root_serves_the_page():
    r = client.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]
    assert 'id="cities"' in r.text and 'id="q"' in r.text
