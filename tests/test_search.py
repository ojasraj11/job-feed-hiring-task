from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import load, search, fresher_feed, dedupe, is_fresher

JOBS = load()


def job(id, title="Data Analyst", city="Pune", exp="Fresher", date="2026-11-01", company="Acme"):
    return {"id": id, "title": title, "company": company, "city": city,
            "experience": exp, "posted_on": date, "url": f"https://x/{id}"}


def test_search_is_newest_first():
    out = search(JOBS)
    dates = [j["posted_on"] for j in out]
    assert dates == sorted(dates, reverse=True)


def test_search_city_uses_aliases_and_ignores_case():
    out = search(JOBS, city="bangalore")
    assert out and all(j["city"] == "Bengaluru" for j in out)
    assert search(JOBS, city="PUNE") == search(JOBS, city="Pune")


def test_search_role_contains_is_case_insensitive():
    out = search(JOBS, role_contains="ANALYST")
    assert out and all("analyst" in j["title"].lower() for j in out)


def test_fresher_only_default_and_off():
    assert all(is_fresher(j) for j in search(JOBS))
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_search_does_not_mutate_input():
    data = [job("J1", city="bangalore")]
    search(data)
    assert data[0]["city"] == "bangalore"


def test_fresher_kept_when_duplicate_disagrees_on_experience():
    senior_copy = job("J1", exp="3-5 years")
    fresher_copy = job("J2", exp="Fresher")
    assert [j["id"] for j in fresher_feed([senior_copy, fresher_copy])] == ["J2"]


def test_dedupe_treats_city_aliases_as_same_city():
    assert len(dedupe([job("J1", city="bangalore"), job("J2", city="Bengaluru")])) == 1


def test_empty_filters_mean_no_filter():
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)


def test_api_jobs_endpoint():
    c = TestClient(app)
    r = c.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
