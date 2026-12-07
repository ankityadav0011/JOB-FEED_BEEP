"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    # Aliases are keyed in lowercase, so look up the lowercase form ("Bangalore", "BANGALORE", ...).
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs" accepts 0 years and "1-3 years" accepts 1: the smallest number, not the last one.
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _same_post_key(job):
    """Case-, spacing- and alias-insensitive identity of a post: company + title + city."""
    return (job["company"].strip().lower(), job["title"].strip().lower(), normalize_city(job["city"]).lower())

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city). The first one wins.

    The url is not part of the key, so tracking params like ?utm_source=feed cannot create duplicates.
    """
    seen, out = set(), []
    for j in jobs:
        k = _same_post_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean(jobs, fresher_only):
    # Filter freshers BEFORE deduping: otherwise a senior post with the same company/title/city that
    # appears earlier in the file would hide the fresher post (12 such posts in data/jobs.json).
    kept = [j for j in jobs if is_fresher(j)] if fresher_only else jobs
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(kept)]

def fresher_feed(jobs):
    return _clean(jobs, fresher_only=True)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, de-duplicated posts, optionally filtered, newest first.

    city: matches after cleaning, case-insensitively, so "bangalore" finds Bengaluru posts.
    role_contains: case-insensitive substring of the job title. Blank values are ignored.
    fresher_only: keep only posts that accept 0 or 1 years (default True).
    """
    results = _clean(jobs, fresher_only)
    if city and city.strip():
        wanted = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == wanted]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        results = [j for j in results if needle in j["title"].lower()]
    # ISO dates sort correctly as text. sorted() is stable, so equal dates keep file order.
    return sorted(results, key=lambda j: j.get("posted_on", ""), reverse=True)
