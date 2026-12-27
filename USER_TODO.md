# Sahayak — tumhe kya karna hai (checklist)

Status: 27 Dec — agent + KB + `/call` page + Render deploy chal rahe hain. Eval 32/34 = 94.1% (hi 28/30, en 2/2, ta 1/1, bn 1/1).

Code, prompt, knowledge base, dashboard aur eval taiyaar hain. Sirf ye kaam tumhe karne hain — har ek mein ~10–20 minute.

## Aaj (24 Dec) — setup
- [ ] **Sarvam Discord** join karo (hackathon channel) — updates aur help wahan milegi.
- [ ] **Indus pe free API key** banao (dashboard -> Settings -> API Key). Key ko `.env` file mein `SARVAM_API_KEY=sk_...` ke roop mein daalo. Kisi ko dikhana nahi, repo mein commit nahi karna.
- [ ] **Public GitHub repo** banao (naam: `sahayak`), is folder ko push karo. Aaj hi pehla commit karo — build streak shuru.
- [ ] **Builder ID card** X pe share karo, kickoff post quote karke, @SarvamAI aur @SarvamForDevs tag karke.

## 25 Dec — agent banao (dashboard)
- [ ] Sarvam dashboard -> **Voice Agents (Samvaad)** -> naya agent banao.
- [ ] `agent/system_prompt.md` mein `---` ke baad ka poora text instructions box mein paste karo.
- [ ] Knowledge Base mein `knowledge/pm_kisan.md`, `knowledge/ayushman_bharat.md`, `knowledge/mgnrega.md` upload karo (ya prompt ke KNOWLEDGE BASE section mein paste karo).
- [ ] Web session pe 5-10 sawal poochh ke test karo (Hindi + Hinglish).
- [ ] `python evals/run_eval.py` chalao (`SARVAM_API_KEY` set hone ke baad) — accuracy aayegi, `evals/report.json` ban jayega.

## 25–26 Dec — browser se call (bina phone number, free)
- [ ] Dashboard -> apne agent -> **Deploy with Code** -> **Embed** -> snippet se teen IDs copy karo.
- [ ] `.env` mein daalo: `SAHAYAK_APP_ID`, `SAHAYAK_ORG_ID`, `SAHAYAK_WORKSPACE_ID`.
- [ ] Backend chalao aur `http://localhost:8000/call` kholo — "Begin call" dabao, mic allow karo, baat karo.
- [ ] Public link ke liye: `ngrok http 8000` chalao aur `https://<ngrok-url>/call` share karo.
- [ ] Dashboard mein after-call webhook URL set karo: `https://<public-url>/webhook/call`.
- [ ] Apne phone se bhi test karo (number ho to): land question, exclusion question, eligibility verdict, Aadhaar wala safety stop.

## (optional) 25–26 Dec — asli phone number
- [ ] Dashboard -> Deploy -> Phone Numbers: Sarvam se number rent karo (₹59/30 din + KYC), ya Exotel/Twilio/Plivo/SIP connect karo.
- [ ] Inbound deployment banao: number ko agent se jodo.

## 26–28 Dec — polish
- [ ] Jo call mein toota wo fix karo (latency, beech mein bolna, galat sunna).
- [ ] Eval ke fail sawal dekho, knowledge file update karo, dobara chalao.
- [ ] Demo video record karo — script `docs/demo_script.md` mein hai.
- [ ] Roz commit + roz X/LinkedIn post (@SarvamAI, @SarvamForDevs, #SarvamYearEndHackathon) + leaderboard update form.
- [ ] README mein apna phone number, repo link aur eval ke numbers daalo.

## 29–30 Dec — final
- [ ] Final submission details Discord pe aayenge — wahan check karo aur submit karo.
- [ ] Submissions 30 Dec 23:59 IST pe band.
- [ ] `docs/submission_checklist.md` ka last check kar lo.

## Rules jo yaad rakho
- Repo public hona chahiye, kam se kam ek Sarvam product use hona chahiye.
- Aadhaar number, OTP, bank account number, PIN kabhi phone pe mat maango — agent ka prompt isko rokta hai.
- Koi bhi amount/date/helpline khud se mat banao — jawab sirf `knowledge/*.md` se aata hai.
