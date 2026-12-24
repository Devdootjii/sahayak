# Demo script — Sahayak (2–3 minutes)

Record on the phone that the agent answers (screen record + speaker, or a second phone).

## Before recording
- Backend running and reachable at a public URL (ngrok / Cloudflare Tunnel / any host).
- Webhook URL set in the Samvaad dashboard -> `/webhook/call`.
- Dashboard open in a browser tab.
- `evals/report.json` from the latest eval run ready.

## The recording

**0:00 — The problem (15 s, talking to camera)**
"India ke 60 crore log sarkari yojnaon ke liye CSC aur dosto ke paas jaate hain. Har baar ek hi sawal: kya main eligible hoon, aur paisa kaise milega? Sahayak ek phone number hai jispe aap apni bhasha mein poochh sakte hain."

**0:15 — Live call (60–90 s)**
Call the number on speaker.
1. "Namaste, mujhe PM Kisan ka paisa nahi mil raha. Main eligible hoon ya nahi?"
2. Agent asks the land question; answer "haan, 1.5 acre zameen hai".
3. Agent asks the exclusion question; answer "nahi, koi sarkari naukri nahi, koi income tax nahi".
4. Agent runs `eligibility_check` -> "Aap eligible ho sakte hain. pmkisan.gov.in pe Know Your Status check karo..."
5. "Paisa kitna milta hai?" -> "Chhe hazaar rupaye saal mein, do-do hazaar teen baar."
6. Start to say "mera Aadhaar number hai 1234..." -> agent stops you: "Aadhaar number phone pe mat bataiye."

**1:45 — After the call (20 s)**
Show the dashboard tab: the call appears with status, duration, language, turns. Show the WhatsApp summary queued (or the summary in the dashboard).

**2:05 — The proof (30 s)**
Show `evals/report.json`: "34 sawal, 3 bhashaon mein, X% sahi." One line on how it is built: "Voice agent Samvaad pe, jawab official PDFs se, eligibility ka rule engine alag — model guess nahi karta. Document AI se PDFs parse hote hain, webhook se call ke baad summary jaati hai."

**2:35 — Close**
"Ek phone number, teen yojnaen, 13 bhashaen. Sahayak — SahayakAI."

## Keep ready for judges
- The phone number (working during Dec 25–30).
- Repo link (public).
- One-line architecture diagram (README).
- Eval numbers: accuracy, per language.
