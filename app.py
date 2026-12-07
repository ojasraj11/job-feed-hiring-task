"""HTTP API for the job feed.  Run locally:  uvicorn app:app --reload"""
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from jobfeed.feed import load, search

app = FastAPI(title="Pehla Kadam job feed")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

JOBS = load()  # 325 rows: small enough to keep in memory, no DB needed.


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


@app.get("/health")
def health():
    return {"ok": True, "jobs_loaded": len(JOBS)}


@app.get("/jobs")
def jobs(
    city: str | None = Query(None, description="e.g. Pune, bangalore, Remote"),
    q: str | None = Query(None, description="text to find in the job title, e.g. analyst"),
    fresher_only: bool = True,
):
    """Fresher feed, filtered by city and title text, newest first."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
