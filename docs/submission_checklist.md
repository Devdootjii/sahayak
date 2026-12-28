# Submission checklist — Sahayak

Scoring: leaderboard 10% (progress, Sarvam products used, build streak, posts, product feedback) + judges 90%.

Status as of **27 December 2026** (Day 3).

## One-time setup (before Dec 25 kickoff)
- [x] Join the Sarvam Discord (hackathon channel) — updates, teammates, help
- [x] Create a free API key on Indus — needed for every Sarvam API call
- [x] Copy the API key into `.env` as `SARVAM_API_KEY` (never commit `.env`)
- [x] Share your builder ID card on X quoting the kickoff post, tagging @SarvamAI and @SarvamForDevs
- [x] Create a **public** GitHub repo and push this folder (`sahayak`)
- [x] Make the first commit today so the streak starts

## Agent + knowledge base (25–26 Dec)
- [x] Voice agent created on Voice Agents (Samvaad) — system prompt + greeting + voice
- [x] Knowledge base uploaded and attached (pm_kisan, ayushman_bharat, mgnrega)
- [x] Language switching on (Hindi, English + other Indian languages)
- [x] Test agent tested — answers from the knowledge base, safety stops work
- [x] Samvaad API key created (Settings -> API Key); 401 fixed — org ID typo (`…e169`, not `…ef69`)
- [x] `/call` page works end-to-end from the browser ("Begin call" -> talk -> transcript)

## Eval (26 Dec)
- [x] Eval run done — 32/34 = 94.1% (hi 28/30, en 2/2, ta 1/1, bn 1/1); `evals/report.json` in repo
- [x] Fix the failing questions and re-run (keyword fixes + KB CGHS note + language rule)
- [ ] Update README with the final accuracy numbers

## Public link + webhook (26–27 Dec)
- [x] Deployed on Render — https://sahayak-1hi1.onrender.com/call
- [x] Webhook endpoint live: https://sahayak-1hi1.onrender.com/webhook/call (inbound payload handled; web calls logged via /api/log-web-call)
- [ ] (optional) Rent a phone number (₹59/30 days + KYC) and create an inbound deployment; pick the saved webhook in the deployment

## Before Dec 30 submissions close
- [ ] Demo video recorded (docs/demo_script.md)
- [ ] README: live link, eval numbers, architecture, sources
- [ ] Final submission on Discord (details come on Discord before Dec 30)

## Failing eval questions to fix (from the 26 Dec run)
q01, q10, q18, q21, q22, q24, q29, q30, q31, q33, q34
(mostly: PM-Kisan benefit amount, land limit, CGHS choice, VB-G RAM G (Gramin) days / job card / 14-day rule, English + Tamil + Bengali answers)

## Sarvam products used (for the "products used" points)
- Voice Agents (Samvaad) — the voice agent (web call page + Test agent)
- Chat Completions — sarvam-105b-conversations in the eval
- Document AI — parsing official scheme PDFs into the knowledge base (script ready: `scripts/build_kb.py`)
- (optional, if you add it) Bulbul TTS for the WhatsApp voice summary / Saaras for transcripts
