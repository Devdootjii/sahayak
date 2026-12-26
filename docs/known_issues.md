# Known issues — Sahayak

## 0. RESOLVED (26 Dec 2026): 401 was a one-character typo in the org ID

Sarvam support found it: the org ID was `...1ccf23e0ef69` in our requests but the real org ID is
`01a08fbe-b460-77a6-9ffa-1ccf23e0e169` (…e169, not …ef69). No org exists with the wrong id, so the key
check returned 401 "Authentication failed.". The key, workspace ID and agent ID were all correct.
With the corrected org ID the session URL endpoint returns 200 with `{url, reference_id}`.

**Fix:** `.env` -> `SAHAYAK_ORG_ID=01a08fbe-b460-77a6-9ffa-1ccf23e0e169`, restart the backend.


## 1. Samvaad API key returns 401 "Authentication failed" on app-runtime (25 Dec 2026)

**Status:** open — reported to Sarvam.

**What we did**
- Created a key on the Voice Agents (Samvaad) dashboard: Settings -> API Key, inside the
  workspace `01a08fbe-b465-737b-89b2-4bc187830f35` of org `01a08fbe-b460-77a6-9ffa-1ccf23e0e169`.
- The key shows status **Active** in the dashboard (name: Sahayak, prefix `sk_samvaad_lpjxc8eu`).
- Called the session URL endpoint the web SDK / widget uses:

```
GET https://apps.sarvam.ai/api/app-runtime/orgs/01a08fbe-b460-77a6-9ffa-1ccf23e0e169/workspaces/01a08fbe-b465-737b-89b2-4bc187830f35/apps/Conversatio-5264f4a0-aa83/url?interaction_type=call
X-API-Key: <the samvaad key>
```

**Response:** `401 Unauthorized`

```json
{"error":{"message":"(401) Unauthorized","type":"unauthorized","code":401,"data":{"details":"Authentication failed."}}}
```

**Checks already done**
- Same org / workspace IDs copied from the dashboard; they match the dashboard settings page.
- Same error with the query removed, with `interaction_type=chat`, and with a bogus app id —
  so the key is rejected before the app id is looked up.
- A normal Indus API key (`sk_...`) returns `401 Invalid API key format` on this endpoint,
  so the `sk_samvaad_...` key is the right type.
- The same `sk_samvaad_...` key also gets `401 Authentication failed` on
  `/api/app-authoring/v1/orgs/{org}/workspaces/{ws}/deployments` and `/secrets`.
- The regular Indus key works fine on `https://api.sarvam.ai/v2/models` (200 OK).

**Workaround in use**
- Test the agent from the Samvaad dashboard's **Test agent** button (no API key needed).
- The eval script (`evals/run_eval.py`) uses the Indus key (`api-subscription-key`) and works.

**To reproduce / verify after fix**
```powershell
curl.exe -s -H "X-API-Key: sk_samvaad_<key>" "https://apps.sarvam.ai/api/app-runtime/orgs/01a08fbe-b460-77a6-9ffa-1ccf23e0e169/workspaces/01a08fbe-b465-737b-89b2-4bc187830f35/apps/Conversatio-5264f4a0-aa83/url?interaction_type=call"
# expect: {"url":"wss://...","reference_id":"..."}
```
