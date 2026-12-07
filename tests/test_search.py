import pytest
from fastapi.testclient import TestClient

from app import JOBS, app
from jobfeed.feed import fresher_feed, is_fresher, search

def job(**kw):
    base = {"id": "J0", "company": "Acme", "title": "Data Analyst", "city": "Pune", "experience": "Fresher",
            "posted_on": "2026-11-01", "url": "https://x/1"}
    return {**base, **kw}

def test_fresher_only_is_the_default():
    jobs = [job(id="a"), job(id="b", title="Backend Engineer", experience="5+ years")]
    assert [j["id"] for j in search(jobs)] == ["a"]
    assert len(search(jobs, fresher_only=False)) == 2

def test_city_filter_ignores_case_and_uses_aliases():
    jobs = [job(id="a", city="bangalore"), job(id="b", city="PUNE", title="Sales Executive")]
    assert [j["id"] for j in search(jobs, city="Bengaluru")] == ["a"]
    assert [j["id"] for j in search(jobs, city="BANGALORE")] == ["a"]
    assert [j["id"] for j in search(jobs, city="pune")] == ["b"]

def test_role_contains_is_case_insensitive_and_blank_is_ignored():
    jobs = [job(id="a", title="DATA ANALYST"), job(id="b", title="Sales Executive")]
    assert [j["id"] for j in search(jobs, role_contains="analyst")] == ["a"]
    assert len(search(jobs, role_contains="   ")) == 2

def test_results_are_newest_first():
    jobs = [job(id="old", title="A", posted_on="2026-11-01"), job(id="new", title="B", posted_on="2026-11-20"),
            job(id="mid", title="C", posted_on="2026-11-10")]
    assert [j["id"] for j in search(jobs)] == ["new", "mid", "old"]

def test_senior_duplicate_does_not_hide_a_fresher_post():
    senior = job(id="senior", experience="3-5 years")
    fresher = job(id="fresher", title="DATA ANALYST", city="pune", experience="0-2 yrs")
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["fresher"]

def test_real_data_feed_is_clean():
    feed = fresher_feed(JOBS)
    assert feed and all(is_fresher(j) for j in feed)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
    assert {j["city"] for j in feed} <= {"Pune", "Hyderabad", "Remote", "New Delhi", "Mumbai", "Gurugram", "Bengaluru"}

client = TestClient(app)

def test_api_filters_and_sorts():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
    dates = [j["posted_on"] for j in body]
    assert dates == sorted(dates, reverse=True)

def test_api_fresher_only_flag_and_validation():
    assert len(client.get("/jobs", params={"fresher_only": "false"}).json()) > len(client.get("/jobs").json())
    assert client.get("/jobs", params={"q": "x" * 101}).status_code == 422
    assert client.get("/jobs", params={"fresher_only": "maybe"}).status_code == 422
