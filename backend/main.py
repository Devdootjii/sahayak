"""Sahayak backend: call webhook, eligibility API and a small dashboard.

    uvicorn backend.main:app --reload --port 8000
    open http://localhost:8000

Endpoints
    GET  /                  dashboard
    GET  /health
    POST /webhook/call      Sarvam Voice Agents post-call webhook (set this URL in the dashboard)
    GET  /api/calls         recent calls
    GET  /api/stats         totals for the dashboard
    POST /api/eligibility   {"scheme": "...", "profile": {...}}
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eligibility import check as eligibility_check  # noqa: E402

DATA_DIR = Path(os.environ.get("SAHAYAK_DATA_DIR", ROOT / "backend" / "data"))
CALLS_FILE = DATA_DIR / "calls.jsonl"
SUMMARIES_FILE = DATA_DIR / "summaries.jsonl"
DASHBOARD_FILE = ROOT / "dashboard" / "index.html"

app = FastAPI(title="Sahayak", version="0.1.0")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _append(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out: list[dict] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


@app.get("/health")
def health() -> dict:
    return {"ok": True, "service": "sahayak"}


@app.post("/webhook/call")
async def call_webhook(request: Request) -> JSONResponse:
    """Sarvam Voice Agents sends this after every call attempt.

    Shape follows the instant-outbound webhook payload: attempt_id, status,
    duration, interaction_transcript, final_agent_variables, ...
    """
    payload: dict[str, Any] = await request.json()
    transcript = payload.get("interaction_transcript") or []
    variables = payload.get("final_agent_variables") or {}

    record = {
        "received_at": _now(),
        "attempt_id": payload.get("attempt_id"),
        "interaction_id": payload.get("interaction_id"),
        "app_id": payload.get("app_id"),
        "status": payload.get("status"),
        "duration_s": payload.get("duration"),
        "turns": len(transcript),
        "language": variables.get("language"),
        "scheme": variables.get("scheme"),
        "summary": variables.get("summary"),
        "next_step": variables.get("next_step"),
        "transcript": transcript,
        "variables": variables,
    }
    _append(CALLS_FILE, record)

    # After-call follow-up: if the agent collected a number and a summary,
    # queue it for WhatsApp. Swap the print for your WhatsApp provider call.
    if variables.get("whatsapp") and variables.get("summary"):
        _append(SUMMARIES_FILE, {
            "queued_at": _now(),
            "attempt_id": record["attempt_id"],
            "phone": variables.get("whatsapp"),
            "language": record["language"],
            "text": variables["summary"],
        })

    return JSONResponse({"ok": True, "attempt_id": record["attempt_id"]})


@app.get("/api/calls")
def api_calls(limit: int = 50) -> dict:
    calls = _read(CALLS_FILE)
    return {"total": len(calls), "calls": calls[-limit:][::-1]}


@app.get("/api/stats")
def api_stats() -> dict:
    calls = _read(CALLS_FILE)
    connected = [c for c in calls if c.get("status") == "connected"]
    durations = [c["duration_s"] for c in connected
                 if isinstance(c.get("duration_s"), (int, float))]
    languages = sorted({c.get("language") for c in calls if c.get("language")})
    schemes = sorted({c.get("scheme") for c in calls if c.get("scheme")})
    return {
        "calls": len(calls),
        "connected": len(connected),
        "avg_duration_s": round(sum(durations) / len(durations), 1) if durations else 0,
        "languages": languages,
        "schemes": schemes,
        "summaries_queued": len(_read(SUMMARIES_FILE)),
    }


@app.post("/api/eligibility")
async def api_eligibility(request: Request) -> JSONResponse:
    body = await request.json()
    scheme = body.get("scheme", "")
    profile = body.get("profile") or {}
    try:
        result = eligibility_check(scheme, profile)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return JSONResponse(result)


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse(DASHBOARD_FILE)
