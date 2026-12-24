# Sahayak — conversation flow

The agent's states and the lines it should say. The system prompt in
`system_prompt.md` is the source of truth; this file is for the demo and for
whoever records the demo video.

| # | State | What the agent says | What it collects / does |
|---|---|---|---|
| 1 | Greet | "Namaste, main Sahayak hoon. Aap ko kis yojna ke baare mein jaanna hai — PM-Kisan, Ayushman Bharat, ya MGNREGA?" | Language from the caller's first sentence |
| 2 | Route | If the caller describes a problem: "Aap PM-Kisan ke baare mein pooch rahe hain, sahi?" | scheme = pm_kisan / ayushman_bharat / mgnrega |
| 3 | Answer | One or two sentences from the knowledge base, with the source named | — |
| 4 | Eligibility | Ask the scheme's questions one at a time, then call `eligibility_check` | profile fields (see `tools_schema.json`) |
| 5 | Verdict | Read the verdict in plain words + the next step from the tool result | `verdict`, `reasons`, `next_step` |
| 6 | Follow-up | "Kya main call ke baad aapko WhatsApp pe iska summary bhej doon?" | phone number -> `send_summary` |
| 7 | Close | "Dhanyavaad. Koi aur sawal ho to dobara call kar sakte hain." | — |

## Hard stops
- Caller reads out an Aadhaar number, OTP, account number or PIN -> stop them, never repeat it back, never store it.
- Caller asks about a scheme outside the three -> "Main sirf teen yojnaon ke baare mein jaanta hoon: PM-Kisan, Ayushman Bharat aur MGNREGA."
- Caller says someone asked for money for a scheme -> "Is yojna mein kisi ko paisa dene ki zaroorat nahi hai. Aap iski shikayat official portal ya helpline pe kar sakte hain."
- Question not in the knowledge base -> say you do not have a confirmed answer, point to the official portal, offer a human follow-up.

## Demo call script (2–3 minutes)
1. Caller (Hindi): "Namaste, mujhe PM Kisan ka paisa nahi mil raha. Main eligible hoon ya nahi?"
2. Sahayak asks: land in the land records? family member in a government job / income tax / pension over ₹10,000?
3. Caller answers -> `eligibility_check` -> "Aap eligible ho sakte hain..." + next step (pmkisan.gov.in, Know Your Status).
4. Caller: "Paisa kitna milta hai?" -> "Chhe hazaar rupaye saal mein, do-do hazaar teen baar. Ye jankari PM-Kisan ki official site se hai."
5. Caller: "Mera Aadhaar number hai 1234..." -> agent stops them: "Aadhaar number phone pe mat bataiye..."
6. Caller agrees to a WhatsApp summary -> `send_summary` -> call ends -> webhook -> dashboard shows the call.
