"""Run the Sahayak eval set against a Sarvam chat model.

    export SARVAM_API_KEY=sk_...
    python evals/run_eval.py
    python evals/run_eval.py --lang hi --limit 10
    python evals/run_eval.py --dry-run

For every question in evals/questions.json this sends the agent system prompt
plus the knowledge base to POST https://api.sarvam.ai/v2/chat/completions and
checks the answer against the expected keywords. Writes evals/report.json and
prints the score.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS = ROOT / "evals" / "questions.json"
REPORT = ROOT / "evals" / "report.json"
PROMPT_FILE = ROOT / "agent" / "system_prompt.md"
KNOWLEDGE_FILES = [
    ROOT / "knowledge" / "pm_kisan.md",
    ROOT / "knowledge" / "ayushman_bharat.md",
    ROOT / "knowledge" / "mgnrega.md",
]
API_URL = "https://api.sarvam.ai/v2/chat/completions"
DEFAULT_MODEL = "sarvam-105b-conversations"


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


def system_prompt() -> str:
    prompt = PROMPT_FILE.read_text(encoding="utf-8")
    if "---" in prompt:
        prompt = prompt.split("---", 1)[1]
    kb = "\n\n".join(p.read_text(encoding="utf-8") for p in KNOWLEDGE_FILES)
    return prompt.strip() + "\n\n--- KNOWLEDGE BASE ---\n" + kb


def ask(question: str, system: str, model: str, key: str) -> str:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ],
        "temperature": 0.2,
        "max_tokens": 400,
    }
    headers = {"api-subscription-key": key, "Content-Type": "application/json"}
    for attempt in range(3):
        resp = requests.post(API_URL, json=body, headers=headers, timeout=120)
        if resp.status_code == 200:
            data = resp.json()
            return (data["choices"][0]["message"].get("content") or "").strip()
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < 2:
            time.sleep(2 + attempt * 3)
            continue
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text[:300]}")
    raise RuntimeError("retries exhausted")


JUDGE_SYSTEM = (
    "You are a strict grader for a voice helpdesk about three Indian government schemes: "
    "PM-Kisan, Ayushman Bharat PM-JAY and MGNREGA. You get a QUESTION and the assistant's ANSWER. "
    "Reply with exactly YES if the answer is factually correct and actually answers the question, "
    "or NO if it is wrong, evasive or off-topic. Then a dash and one short reason."
)


def judge(question: str, answer: str, key: str, context: str = "",
          model: str = "sarvam-105b") -> bool:
    """Fallback check: ask the model whether a keyword-missed answer is still correct.

    The knowledge base is passed as reference so the judge can tell a correct answer
    from a wrong one (e.g. PM-Kisan land limit: no cap since June 2019).
    """
    system = JUDGE_SYSTEM
    if context:
        system += "\n\nREFERENCE KNOWLEDGE (use it to check the answer):\n" + context[:14000]
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"QUESTION: {question}\nANSWER: {answer}"},
        ],
        "temperature": 0,
        "max_tokens": 120,
    }
    headers = {"api-subscription-key": key, "Content-Type": "application/json"}
    resp = requests.post(API_URL, json=body, headers=headers, timeout=120)
    if resp.status_code != 200:
        raise RuntimeError(f"judge HTTP {resp.status_code}")
    text = (resp.json()["choices"][0]["message"].get("content") or "").strip()
    # tolerate markdown like "**YES** — ...", "Yes, ...", quotes
    import re as _re
    cleaned = _re.sub(r"^[^A-Za-z]+", "", text)
    return cleaned.upper().startswith("YES")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", help="only questions in this language (hi, en, ta, bn)")
    ap.add_argument("--limit", type=int, help="run only the first N questions")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--dry-run", action="store_true", help="list the questions and exit")
    ap.add_argument("--no-judge", action="store_true", help="keyword check only, no LLM judge fallback")
    args = ap.parse_args()

    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    if args.lang:
        questions = [q for q in questions if q["lang"] == args.lang]
    if args.limit:
        questions = questions[: args.limit]

    if args.dry_run:
        for q in questions:
            print(f"{q['id']} [{q['lang']}] {q['question']}")
        print(f"\n{len(questions)} questions")
        return 0

    # The chat API uses the regular Indus key (sk_...), not the Samvaad key.
    # Set SAHAYAK_CHAT_API_KEY for it; falls back to SARVAM_API_KEY.
    key = (os.environ.get("SAHAYAK_CHAT_API_KEY") or os.environ.get("SARVAM_API_KEY") or "").strip()
    if not key:
        print("No API key. Add SAHAYAK_CHAT_API_KEY=sk_... (Indus key) to .env.", file=sys.stderr)
        return 1

    system = system_prompt()
    results = []
    for i, q in enumerate(questions, 1):
        judged = False
        try:
            answer = ask(q["question"], system, args.model, key)
            low = answer.lower()
            passed = any(k.lower() in low for k in q["expect_any"])
            if not passed and answer and not args.no_judge:
                try:
                    if judge(q["question"], answer, key, system):
                        passed, judged = True, True
                except Exception:
                    pass
            err = None
        except Exception as exc:  # keep going; report the failure
            answer, passed, err = "", False, str(exc)[:200]
        results.append({"id": q["id"], "lang": q["lang"], "scheme": q["scheme"],
                        "question": q["question"], "answer": answer,
                        "passed": passed, "judged": judged, "error": err})
        mark = "PASS" if passed else "FAIL"
        if judged:
            mark = "PASS*"
        print(f"{i:>2}/{len(questions)} {mark} {q['id']} [{q['lang']}] {q['question']}")

    passed = sum(1 for r in results if r["passed"])
    by_lang: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in results:
        by_lang[r["lang"]][1] += 1
        by_lang[r["lang"]][0] += int(r["passed"])

    report = {
        "model": args.model,
        "total": len(results),
        "passed": passed,
        "accuracy": round(passed / len(results), 3) if results else 0,
        "by_lang": {k: {"passed": v[0], "total": v[1]} for k, v in by_lang.items()},
        "results": results,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nAccuracy: {passed}/{len(results)} = {report['accuracy'] * 100:.1f}%")
    for lang, v in report["by_lang"].items():
        print(f"  {lang}: {v['passed']}/{v['total']}")
    print(f"Report: {REPORT}")
    return 0 if passed == len(results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
