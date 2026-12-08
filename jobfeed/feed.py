"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# Query params that only track where a click came from; they don't change which post a URL points to.
TRACKING_PARAMS = {"fbclid", "gclid", "ref", "source"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim and collapse inner whitespace
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """URL without tracking params (utm_*, gclid, ...), fragment or trailing slash; host lower-cased."""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not (k.lower().startswith("utm_") or k.lower() in TRACKING_PARAMS)]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"),
                       urlencode(sorted(query)), ""))

def _dedupe_key(job):
    # The URL identifies a post. Different posts can share company + title + city
    # (44 such groups in data/jobs.json), so that is only a fallback when there is no URL.
    if job.get("url"):
        return canonical_url(job["url"])
    return (job["company"].strip().lower(), job["title"].strip().lower(), normalize_city(job["city"]))

def dedupe(jobs):
    """Remove the same post listed twice (same URL once tracking params are stripped). Keeps the first."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, de-duplicated posts, newest first.

    city: matched after normalising, so "pune", "Bangalore" and "Gurgaon" all work.
    role_contains: case-insensitive substring of the title.
    Empty or blank filters are ignored. Returns new dicts; the input is not changed.
    """
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        results = [j for j in results if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        results = [j for j in results if needle in j["title"].lower()]
    # posted_on is ISO YYYY-MM-DD, so string order is date order. Stable sort keeps file order for ties.
    return sorted(results, key=lambda j: j["posted_on"], reverse=True)
