"""HTTP API: GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

JOBS = load(str(Path(__file__).parent / "data" / "jobs.json"))  # read once at startup

app = FastAPI(title="Job feed")

@app.get("/jobs")
def list_jobs(
    city: Optional[str] = Query(None, max_length=50, description="e.g. Pune. Case-insensitive; 'bangalore' finds Bengaluru."),
    q: Optional[str] = Query(None, max_length=100, description="Text the job title must contain."),
    fresher_only: bool = Query(True, description="Set false to include experienced roles."),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)

@app.get("/health")
def health():
    return {"status": "ok", "jobs_loaded": len(JOBS)}
