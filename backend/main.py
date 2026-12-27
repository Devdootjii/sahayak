"""Sahayak backend: call webhook, eligibility API and a small dashboard.

    uvicorn backend.main:app --reload --port 8000
    open http://localhost:8000

Endpoints
    GET  /                  dashboard
    GET  /call              public landing page with the Sarvam web widget (no phone number needed)
    GET  /api/sarvam/*      server-side proxy for the widget session (adds the API key)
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
import time
from collections import defaultdict
from uuid import uuid4
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_dotenv() -> None:
    """Read KEY=VALUE lines from .env into os.environ (existing env vars win)."""
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv()

from tools.eligibility import check as eligibility_check  # noqa: E402

DATA_DIR = Path(os.environ.get("SAHAYAK_DATA_DIR", ROOT / "backend" / "data"))
CALLS_FILE = DATA_DIR / "calls.jsonl"
SUMMARIES_FILE = DATA_DIR / "summaries.jsonl"
DASHBOARD_FILE = ROOT / "dashboard" / "index.html"
WIDGET_PAGE = ROOT / "web" / "index.html"
APP_RUNTIME = "https://apps.sarvam.ai/api/app-runtime"

app = FastAPI(title="Sahayak", version="0.1.0")

# Simple in-memory rate limit for the public session proxy (per client IP).
_PROXY_HITS: dict[str, list[float]] = defaultdict(list)
_PROXY_LIMIT = 30  # requests per minute per IP


def _rate_ok(ip: str) -> bool:
    now = time.time()
    hits = [t for t in _PROXY_HITS[ip] if now - t < 60]
    if len(hits) >= _PROXY_LIMIT:
        _PROXY_HITS[ip] = hits
        return False
    hits.append(now)
    _PROXY_HITS[ip] = hits
    return True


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


def _norm_transcript(turns: list) -> list[dict]:
    """Normalise transcript turns from the different Sarvam payload shapes.

    Outbound: {"role": ..., "content"/"text": ...}
    Inbound:  {"role": "agent"|"user", "en_text": ..., "indic_text": ...}
    """
    out: list[dict] = []
    for t in turns or []:
        if not isinstance(t, dict):
            continue
        role = str(t.get("role") or t.get("type") or "").lower()
        text = (t.get("content") or t.get("text") or t.get("indic_text")
                or t.get("en_text") or t.get("transcript") or "")
        out.append({"role": role, "content": text})
    return out


@app.post("/webhook/call")
async def call_webhook(request: Request) -> JSONResponse:
    """Sarvam Voice Agents sends this after every call attempt.

    Handles both shapes:
    - instant-outbound: attempt_id, status, duration, interaction_transcript, final_agent_variables
    - inbound deployment: interaction_id, deployment_id, duration, interaction_transcript
      (turns have en_text / indic_text), final_agent_variables / output_agent_variables
    """
    payload: dict[str, Any] = await request.json()
    transcript = _norm_transcript(
        payload.get("interaction_transcript") or payload.get("transcript") or []
    )
    variables = (payload.get("final_agent_variables")
                 or payload.get("output_agent_variables") or {})
    status = payload.get("status") or payload.get("connectivity_status")
    if not status:
        status = "connected" if transcript else (payload.get("completion_status") or "unknown")

    record = {
        "received_at": _now(),
        "attempt_id": payload.get("attempt_id") or payload.get("interaction_id"),
        "interaction_id": payload.get("interaction_id"),
        "app_id": payload.get("app_id"),
        "status": status,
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


@app.post("/api/log-web-call")
async def log_web_call(request: Request) -> JSONResponse:
    """The /call page posts its transcript here when a browser call ends.

    Browser SDK sessions are not an inbound deployment, so no deployment webhook
    fires for them. This keeps the dashboard in sync for web calls too.
    """
    body: dict[str, Any] = await request.json()
    transcript = _norm_transcript(body.get("transcript") or [])
    record = {
        "received_at": _now(),
        "attempt_id": "web-" + uuid4().hex[:8],
        "interaction_id": None,
        "app_id": None,
        "status": "connected" if transcript else "no_answer",
        "duration_s": body.get("duration_s"),
        "turns": len(transcript),
        "language": body.get("language"),
        "scheme": body.get("scheme"),
        "summary": None,
        "next_step": None,
        "transcript": transcript,
        "variables": {"source": "web"},
    }
    _append(CALLS_FILE, record)
    return JSONResponse({"ok": True, "attempt_id": record["attempt_id"]})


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


@app.get("/call")
def call_page() -> HTMLResponse:
    """Public page with the Sarvam voice widget (widget needs a backend proxy for the key)."""
    html = WIDGET_PAGE.read_text(encoding="utf-8")
    app_id = os.environ.get("SAHAYAK_APP_ID", "").strip()
    org_id = os.environ.get("SAHAYAK_ORG_ID", "").strip()
    workspace_id = os.environ.get("SAHAYAK_WORKSPACE_ID", "").strip()
    configured = bool(app_id and org_id and workspace_id)
    html = (html.replace("__APP_ID__", app_id)
                .replace("__ORG_ID__", org_id)
                .replace("__WORKSPACE_ID__", workspace_id))
    if configured:
        html = html.replace("<!--CONFIG_WARNING-->", "")
    else:
        html = html.replace(
            "<!--CONFIG_WARNING-->",
            '<div class="warn">Agent IDs not set. Add SAHAYAK_APP_ID, SAHAYAK_ORG_ID and '
            'SAHAYAK_WORKSPACE_ID to your .env (Sarvam dashboard -> Deploy with Code -> Embed).</div>',
        )
    return HTMLResponse(html)


@app.get("/api/sarvam/{path:path}")
def sarvam_proxy(path: str, request: Request) -> Response:
    """Forward the widget's session request to Sarvam with the API key added server-side.

    The widget calls GET {session-endpoint}orgs/{org}/workspaces/{ws}/apps/{app}/url
    and expects {url, reference_id} back. The key never reaches the browser.
    """
    client_ip = request.client.host if request.client else "unknown"
    if not _rate_ok(client_ip):
        return JSONResponse({"error": "rate limit: try again in a minute"}, status_code=429)

    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        return JSONResponse({"error": "SARVAM_API_KEY is not set on the server"}, status_code=500)

    url = f"{APP_RUNTIME}/{path}"
    if request.url.query:
        url += "?" + request.url.query
    upstream = requests.get(url, headers={"X-API-Key": key}, timeout=60)
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type", "application/json"),
    )


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse(DASHBOARD_FILE)
