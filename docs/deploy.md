# Deploy Sahayak so the link stays live

Right now the public link is an ngrok tunnel to `localhost:8000` on one laptop.
Close the terminal and the link dies. To make it permanent, deploy the backend
(web page + `/api/sarvam/` proxy + webhook) to a free host.

## Option A — Render (free web service, ~5 minutes)

1. Push the repo to GitHub (already done: https://github.com/Devdootjii/sahayak).
2. Go to https://render.com -> New -> Web Service -> connect GitHub -> pick `sahayak`.
3. Settings:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - Instance type: Free
4. Environment variables (Environment tab) — add these from your `.env`:
   - `SARVAM_API_KEY` = the `sk_samvaad_...` key
   - `SAHAYAK_APP_ID`, `SAHAYAK_ORG_ID`, `SAHAYAK_WORKSPACE_ID`
   - `SAHAYAK_CHAT_API_KEY` = the Indus `sk_...` key (only needed for the eval)
5. Deploy. You get a URL like `https://sahayak-xxxx.onrender.com`.
   - Call page: `https://sahayak-xxxx.onrender.com/call`
   - Dashboard: `https://sahayak-xxxx.onrender.com/`
   - Webhook: `https://sahayak-xxxx.onrender.com/webhook/call`
6. In the Samvaad dashboard -> Settings -> Webhooks, replace the ngrok webhook URL with the Render one.

Notes:
- Render free instances sleep after ~15 minutes of no traffic; the first request
  after sleep takes ~30-60s to wake up. Open `/call` once before a demo/judging.
- The `backend/data/calls.jsonl` file on Render is ephemeral (lost on redeploy).
  That is fine for the hackathon; the dashboard reads whatever calls arrived since start.

## Option B — Hugging Face Spaces (Docker)

1. New Space -> SDK: Docker -> paste this repo.
2. Add a `Dockerfile`:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD uvicorn backend.main:app --host 0.0.0.0 --port 7860
```

3. Space Settings -> Variables and secrets: add `SARVAM_API_KEY`, `SAHAYAK_APP_ID`,
   `SAHAYAK_ORG_ID`, `SAHAYAK_WORKSPACE_ID`.
4. The Space URL is `https://<user>-<space>.hf.space` — `/call` and `/webhook/call` work the same way.

## Option C — keep the laptop on (quickest for the demo)

- Keep the uvicorn terminal and the ngrok terminal open while recording the demo.
- Start uvicorn in the background if you do not want a window open:
  `Start-Process -WindowStyle Hidden -FilePath ".venv\Scripts\uvicorn.exe" -ArgumentList "backend.main:app --host 0.0.0.0 --port 8000"`
- The ngrok URL changes every time ngrok restarts (free plan).
