<div align="center">
  <img src="docs/banner.svg" alt="Sahayak — voice helpdesk for Indian government schemes" width="100%">
</div>

<br>

<p align="center">
  <a href="https://sahayak-1hi1.onrender.com/call"><img alt="Call Sahayak — live" src="https://img.shields.io/badge/CALL_SAHAYAK-LIVE-FE703B?style=for-the-badge&labelColor=0b0a08"></a>
  <a href="https://sahayak-1hi1.onrender.com/"><img alt="Open the dashboard" src="https://img.shields.io/badge/DASHBOARD-OPEN-FE703B?style=for-the-badge&labelColor=0b0a08"></a>
  <a href="#quick-start"><img alt="Quick start" src="https://img.shields.io/badge/QUICK_START-RUN_LOCALLY-FE703B?style=for-the-badge&labelColor=0b0a08"></a>
</p>

<p align="center">
  <img alt="Sarvam Year-End Hackathon 2026" src="https://img.shields.io/badge/Sarvam_Year--End_Hackathon-2026-FE703B?style=flat-square&labelColor=0b0a08">
  <img alt="Voice Agents — Samvaad" src="https://img.shields.io/badge/Voice_Agents-Samvaad-FE703B?style=flat-square&labelColor=0b0a08">
  <img alt="Eval — 34 questions, 4 languages" src="https://img.shields.io/badge/eval-34_questions_·_4_languages-FE703B?style=flat-square&labelColor=0b0a08">
  <img alt="Python 3.12, FastAPI" src="https://img.shields.io/badge/Python_3.12-FastAPI-FE703B?style=flat-square&labelColor=0b0a08">
</p>

<p align="center"><b>Sahayak is a voice-first helpdesk for Indian government schemes.</b><br>
Call or open a page, ask in your own language about <b>PM-Kisan</b>, <b>Ayushman Bharat PM-JAY</b> or <b>VB-G RAM G (Gramin)</b>,
and get an answer grounded in official documents — plus a deterministic eligibility check and a live call dashboard.</p>

---

## What it does

- **Talk, don't type** — open the call page, press the phone button and speak in Hindi, English or any Indian language. The agent listens, thinks and replies in the same language.
- **Answers from official documents** — every fact comes from a knowledge base built from official sources (pmkisan.gov.in, nha.gov.in, dord.gov.in, PIB, India Code). No invented amounts or dates.
- **Eligibility as code, not a guess** — the agent collects a few answers and calls a deterministic rules engine (`tools/eligibility.py`). The model never decides eligibility.
- **Safety built in** — the agent never asks for an Aadhaar number, OTP, account number or PIN, and tells callers to stop if they start reading them out.
- **Live call dashboard** — every call (web or phone webhook) lands on the dashboard: status, duration, language, scheme, transcript.
- **Measured, not claimed** — a 34-question eval set in 4 languages, with keyword checks and an LLM-judge fallback.

---

## Screenshots

<div align="center">
  <img src="docs/screenshots/call.gif" alt="Sahayak call page — press the phone button and the conversation starts" width="88%">
  <br><sub><b>Call page</b> — /call · press the phone button, speak, watch the transcript appear</sub>
</div>

<div align="center">
  <img src="docs/screenshots/line.gif" width="100%" alt="">
</div>

<table>
<tr>
<td width="55%"><img src="docs/screenshots/dashboard.gif" alt="Sahayak dashboard — KPI cards count up, scheme bars grow"><br><sub><b>Dashboard</b> — / · KPI cards count up, bars grow</sub></td>
<td width="45%"><img src="docs/screenshots/eligibility.gif" alt="Eligibility check — toggle, press check, verdict appears"><br><sub><b>Eligibility check</b> — same rules the voice agent calls</sub></td>
</tr>
</table>

---

## Architecture

<div align="center">
  <img src="docs/screenshots/flow.gif" alt="Sahayak architecture — request and result flow" width="100%">
</div>

```
Caller (phone / browser)
   └─► /call page ──► /api/sarvam/ proxy ──► Sarvam Voice Agents (Samvaad)
                                               │  ASR → LLM → TTS
                                               ├─► knowledge/*.md  (KB query)
                                               └─► tools/eligibility.py  (POST /api/eligibility)
Call ends
   └─► POST /webhook/call  (or POST /api/log-web-call for browser calls)
          └─► backend/data/calls.jsonl ──► Dashboard (/)
```

- The browser SDK talks to **our own proxy** (`/api/sarvam/`), which adds the `X-API-Key` server-side — the key never reaches the browser.
- The proxy is rate-limited (30 requests/min per IP).
- The knowledge base is attached in the Samvaad dashboard; the agent calls the KB query tool automatically on factual questions.

---

## Evaluation

34 questions across Hindi, English, Tamil and Bengali — `evals/questions.json`, run with `evals/run_eval.py`.

| Language | Passed | Total |
|---|---:|---:|
| Hindi | 30 | 30 |
| English | 2 | 2 |
| Tamil | 1 | 1 |
| Bengali | 1 | 1 |
| **Total** | **34** | **34 (100%)** |

*Latest committed run is in `evals/report.json`. Each answer is checked by keywords; if the keyword check misses (the agent speaks numbers in words — "chhe hazaar"), an LLM judge compares the answer against the knowledge base.*

```bash
python evals/run_eval.py            # all 34 questions
python evals/run_eval.py --lang hi  # Hindi only
python evals/run_eval.py --dry-run  # list the questions
```

---

## Tech stack

| Layer | What we used |
|---|---|
| Voice agent | Sarvam Voice Agents (Samvaad) — system prompt, greeting, language switching, voice |
| Chat model (eval + judge) | Sarvam Chat Completions — `sarvam-105b-conversations`, `sarvam-105b` |
| Document AI | Sarvam Document AI — `scripts/build_kb.py` turns official PDFs into Markdown |
| Backend | Python 3.12, FastAPI, uvicorn |
| Web call page | Sarvam browser SDK (`@sarvam/voice-agents-sdk`) + `/api/sarvam/` proxy |
| Dashboard | Single-page HTML/CSS/JS — no framework, no build step |
| Hosting | Render (free web service) |

---

## Repo map

```
agent/        voice agent system prompt, conversation flow, tool schema
knowledge/    scheme facts + sources (the knowledge base)
tools/        eligibility rules + tests
backend/      FastAPI webhook + API + session proxy
web/          call page (/call) with the Sarvam browser SDK
dashboard/    single-page call dashboard (/)
evals/        questions.json + run_eval.py + report.json
scripts/      build_kb.py (Document AI)
docs/         banner, architecture, screenshots, demo script, deploy guide, checklist
```

---

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # fill in your keys and agent IDs
python tools/test_eligibility.py

uvicorn backend.main:app --reload --port 8000
# call page  → http://localhost:8000/call
# dashboard  → http://localhost:8000/
```

`.env` needs:

```
SARVAM_API_KEY=sk_samvaad_...      # Voice Agents (Samvaad) key
SAHAYAK_ORG_ID=...
SAHAYAK_WORKSPACE_ID=...
SAHAYAK_APP_ID=...                 # the agent (app) id
SAHAYAK_CHAT_API_KEY=sk_...        # Indus key — only for the eval
```

Deployment steps: [`docs/deploy.md`](docs/deploy.md) · Demo script: [`docs/demo_script.md`](docs/demo_script.md)

---

## Sources

Every fact in `knowledge/*.md` comes from an official page — full list in [`knowledge/sources.md`](knowledge/sources.md).
Key sources: [pmkisan.gov.in](https://www.pmkisan.gov.in/) · [nha.gov.in](https://nha.gov.in/) · [dord.gov.in](https://www.dord.gov.in/) · [PIB](https://www.pib.gov.in/) · [India Code](https://www.indiacode.nic.in/).

---

## Disclaimer

Sahayak is an information service, not a government office. Answers are drawn from official sources; final eligibility is decided by the State/UT government, the National Health Authority or the Gram Panchayat. No Aadhaar number, OTP, account number or PIN is ever asked for or stored.

<p align="center"><sub>Sahayak · Sarvam Year-End Hackathon · Dec 25–30, 2026</sub></p>
