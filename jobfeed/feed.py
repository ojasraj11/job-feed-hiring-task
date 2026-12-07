"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# Resolve relative to the repo, not the current working directory,
# so the API works no matter where the server is started from.
DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    c = (city or "").strip()
    # Look up the alias in lowercase so "Bangalore", "bangalore", "BANGALORE" all match.
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs" -> 0, not 2. The lowest number is what a post accepts.
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _clean_text(s):
    return " ".join((s or "").lower().split())


def _clean_url(url):
    """Drop tracking params (utm_*, ref, fbclid...) but keep real query params."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    keep = [(k, v) for k, v in parse_qsl(parts.query)
            if not (k.lower().startswith("utm_") or k.lower() in {"ref", "fbclid", "gclid"})]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), urlencode(keep), ""))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, or same URL).

    Comparison ignores case/extra spaces, treats city aliases as the same city
    ("bangalore" == "Bengaluru"), and ignores tracking params on URLs.
    The first copy wins, so input order decides which copy is kept.
    """
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (_clean_text(j.get("company")), _clean_text(j.get("title")), normalize_city(j.get("city")).lower())
        u = _clean_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out


def fresher_feed(jobs):
    # Filter BEFORE dedupe: 40 duplicate groups in the data disagree on experience
    # (one copy "3-5 years", another "Fresher"). Deduping first let a non-fresher
    # copy win and silently dropped the fresher post.
    freshers = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(freshers)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the feed by city and role text, newest first.

    - city: matched after normalising, so "bangalore" finds "Bengaluru". "Remote" is its own city.
    - role_contains: case-insensitive substring of the title.
    - fresher_only: if False, still dedupe and normalise cities, just skip the experience filter.
    Never mutates the input list.
    """
    base = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city and city.strip():
        want = normalize_city(city).lower()
        base = [j for j in base if j["city"].lower() == want]

    if role_contains and role_contains.strip():
        q = _clean_text(role_contains)
        base = [j for j in base if q in _clean_text(j.get("title"))]

    # Newest first; id breaks ties so the order is stable across runs.
    base.sort(key=lambda j: j.get("id", ""))
    base.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return base
