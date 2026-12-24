# Submission checklist — Sahayak

Scoring: leaderboard 10% (progress, Sarvam products used, build streak, posts, product feedback) + judges 90%.

## One-time setup (before Dec 25 kickoff)
- [ ] Join the Sarvam Discord (hackathon channel) — updates, teammates, help
- [ ] Create a free API key on Indus — needed for every Sarvam API call
- [ ] Copy the API key into `.env` as `SARVAM_API_KEY` (never commit `.env`)
- [ ] Share your builder ID card on X quoting the kickoff post, tagging @SarvamAI and @SarvamForDevs
- [ ] Create a **public** GitHub repo and push this folder (`sahayak`)
- [ ] Make the first commit today so the streak starts

## Every day, Dec 25–30
- [ ] Commit to the public repo (small, real commits)
- [ ] One social post: what you built, a screenshot or clip, tag @SarvamAI + @SarvamForDevs, add #SarvamYearEndHackathon
- [ ] Submit the leaderboard update form with your registered email
- [ ] Add the post with the "Add a social post" form

## Before Dec 30 submissions close
- [ ] Voice agent live on a phone number (inbound deployment)
- [ ] Knowledge base uploaded (pm_kisan, ayushman_bharat, mgnrega)
- [ ] Backend deployed with a public webhook URL
- [ ] Eval run done, `evals/report.json` in the repo
- [ ] Demo video recorded (docs/demo_script.md)
- [ ] README complete: what it does, architecture, how to run, sources
- [ ] Final submission on Discord (details come on Discord before Dec 30)

## Sarvam products used (for the "products used" points)
- Voice Agents (Samvaad) — the phone agent
- Chat Completions — sarvam-105b-conversations in the eval + fallback answers
- Document AI — parsing official scheme PDFs into the knowledge base
- (optional, if you add it) Bulbul TTS for the WhatsApp voice summary / Saaras for transcripts
