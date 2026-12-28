# Sahayak — voice-first helpdesk for Indian government schemes

**Live:** https://sahayak-1hi1.onrender.com/call · **Dashboard:** https://sahayak-1hi1.onrender.com/ · **Eval:** 32/34 (94.1%)

**Sarvam Year-End Hackathon 2026 (Dec 25–30) submission.**

Call a phone number, ask in your own language about **PM-Kisan**, **Ayushman Bharat (PM-JAY)** or **MGNREGA**, and get an answer from official documents — plus a deterministic eligibility check and a WhatsApp summary after the call.

## What is in the box

| Part | What it does | Sarvam product |
|---|---|---|
| `agent/system_prompt.md` | The voice agent's instructions (Hindi/Hinglish examples, truth rules, no-Aadhaar rule) | Voice Agents (Samvaad) |
| `knowledge/*.md` | Facts for the three schemes, each with official sources | Document AI (parses the PDFs) |
| `tools/eligibility.py` | Eligibility rules as code — the model never decides eligibility | — |
| `backend/main.py` | Call webhook, eligibility API, dashboard API | — |
| `dashboard/index.html` | Live call dashboard + eligibility tester | — |
| `evals/` | 34 questions in 4 languages + accuracy script | Chat Completions (`sarvam-105b-conversations`) |
| `scripts/build_kb.py` | Official PDF -> Markdown via Document AI | Document AI |

## Architecture

```
 Caller's phone
      |
      v
 Sarvam Voice Agents (Samvaad)  --inbound number-->  agent (system_prompt.md)
      |                                             |
      |  eligibility_check tool                     |  answers from Knowledge Base
      v                                             v
 backend /api/eligibility                    knowledge/*.md  <- Document AI <- official PDFs
      |
      |  after the call: POST /webhook/call (transcript, variables)
      v
 backend -> backend/data/calls.jsonl -> dashboard (http://localhost:8000)
         -> backend/data/summaries.jsonl -> WhatsApp summary
```

## Repo map

```
agent/        voice agent prompt, conversation flow, tool schema
knowledge/    scheme facts + sources (the knowledge base)
tools/        eligibility rules + tests
backend/      FastAPI webhook + API + widget session proxy
web/          public landing page with the Sarvam voice widget (/call)
dashboard/    single-page call dashboard
evals/        questions.json + run_eval.py
scripts/      build_kb.py (Document AI)
docs/         demo_script.md, submission_checklist.md
```

## Run it locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # put your SARVAM_API_KEY in .env
python tools/test_eligibility.py

uvicorn backend.main:app --reload --port 8000
# open http://localhost:8000
```

The webhook needs a public URL for Sarvam to reach it: use ngrok (`ngrok http 8000`) or deploy the backend (Render / Railway / Fly).

## Web widget (no phone number needed)

`GET /call` is a public page with the Sarvam voice widget — visitors talk to the agent straight from the browser.

1. In the Sarvam dashboard open your agent -> **Deploy with Code** -> **Embed**, and copy the three IDs.
2. Put them in `.env`:

   ```
   SAHAYAK_APP_ID=...
   SAHAYAK_ORG_ID=...
   SAHAYAK_WORKSPACE_ID=...
   ```

3. Restart the backend and open `http://localhost:8000/call`.

How it works: the widget calls `GET /api/sarvam/orgs/{org}/workspaces/{ws}/apps/{app}/url` on this server. The server adds the `X-API-Key` header and forwards it to `https://apps.sarvam.ai/api/app-runtime/...`, returning `{url, reference_id}`. The API key never reaches the browser. The proxy is rate-limited to 30 requests per minute per IP.

To share the page publicly, expose the backend with ngrok (`ngrok http 8000`) and send the `/call` link — or deploy the backend.

## Build the voice agent (dashboard, ~15 minutes)

1. Sign in to the Sarvam dashboard (Indus API key from **Settings -> API Key**).
2. **Voice Agents (Samvaad) -> create agent**.
   - Paste the instructions from `agent/system_prompt.md` (everything after the `---` line).
   - Language: allow the caller's language (the platform supports Hindi, Bengali, Gujarati, Kannada, Malayalam, Tamil, Telugu, Punjabi, Sanskrit, Odia, Marathi, English, Assamese).
   - Add the tools from `agent/tools_schema.json` if your plan has tool calling; otherwise the agent reads the verdict out of the tool result the backend returns.
3. **Knowledge Base**: upload `knowledge/pm_kisan.md`, `knowledge/ayushman_bharat.md`, `knowledge/mgnrega.md` (or paste them into the prompt's KNOWLEDGE BASE section).
4. **Phone number**: Deploy -> Phone Numbers. Rent a number from Sarvam, or connect Exotel / Twilio / Plivo / your SIP trunk.
5. **Inbound deployment**: connect the number to this agent so people can call it.
6. **Webhook**: set the after-call webhook URL to `https://<your-public-url>/webhook/call`.
7. Test with a real call from your phone. Write down what broke and fix it.

## Run the eval

```bash
export SARVAM_API_KEY=sk_...
python evals/run_eval.py              # all 34 questions
python evals/run_eval.py --lang hi    # Hindi only
python evals/run_eval.py --dry-run    # list the questions
```

Writes `evals/report.json` with accuracy overall and per language.

## Use Document AI on a new official PDF

```bash
python scripts/build_kb.py data/pdfs/pmkisan_faq.pdf --lang en-IN --out knowledge/raw
```

## Data and privacy

- No Aadhaar number, OTP, account number or PIN is ever asked for or stored.
- Calls are stored as JSONL locally in `backend/data/` (transcript + variables).
- Sahayak is an information service, not a government office.

## Sources

See `knowledge/sources.md` — every fact comes from an official page (pmkisan.gov.in, nha.gov.in, dord.gov.in, PIB, India Code).

## Troubleshooting

- `401 Authentication failed` from `/api/sarvam/...` even with an Active Samvaad API key —
  see `docs/known_issues.md` (tracked, reported to Sarvam; use Test agent in the dashboard meanwhile).
- `Agent IDs not set` banner on `/call` — check `.env` has `SAHAYAK_APP_ID`, `SAHAYAK_ORG_ID`,
  `SAHAYAK_WORKSPACE_ID`, then restart the backend (it reads `.env` on start).
- `404` on `/call` — old copy of the repo; run `git pull` and restart.
