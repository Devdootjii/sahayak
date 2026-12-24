"""Turn an official scheme PDF into clean Markdown text for the Knowledge Base.

Uses Sarvam Document AI (parse job), so scanned PDFs work too.

    export SARVAM_API_KEY=sk_...
    python scripts/build_kb.py data/pdfs/pmkisan_faq.pdf --lang en-IN --out knowledge/raw

Writes <out>/<pdf-stem>.md with a page marker before each page.
"""
from __future__ import annotations

import argparse
import io
import os
import sys
import time
import uuid
from pathlib import Path

import requests

BASE = "https://api.sarvam.ai/doc-ai/v1"
TERMINAL = {"completed", "partially_completed", "failed", "cancelled", "rejected"}


def headers() -> dict:
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("SARVAM_API_KEY is not set. Get a free key on Indus (dashboard -> API keys).")
    return {"api-subscription-key": key}


def submit(pdf: Path, lang: str) -> str:
    data = pdf.read_bytes()
    resp = requests.post(
        f"{BASE}/job/parse",
        headers={**headers(), "Idempotency-Key": str(uuid.uuid4())},
        files={"file": (pdf.name, data, "application/pdf")},
        data={"language": lang, "output_format": "md"},
        timeout=300,
    )
    if resp.status_code not in (200, 201, 202):
        sys.exit(f"Document AI error {resp.status_code}: {resp.text[:300]}")
    return resp.json()["job_id"]


def wait(job_id: str, timeout: int = 280) -> dict:
    deadline = time.time() + timeout
    while True:
        st = requests.get(f"{BASE}/job/{job_id}/status", headers=headers(), timeout=60).json()
        if str(st.get("status", "")).lower() in TERMINAL:
            return st
        if time.time() > deadline:
            sys.exit(f"Job {job_id} is still running. Re-run this command to continue.")
        time.sleep(3)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", help="path to the official PDF")
    ap.add_argument("--lang", default="en-IN", help="document language, e.g. en-IN, hi-IN")
    ap.add_argument("--out", default="knowledge/raw", help="output directory")
    args = ap.parse_args()

    pdf = Path(args.pdf)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    job_id = submit(pdf, args.lang)
    print(f"job {job_id} submitted for {pdf.name}")
    status = wait(job_id)
    print(f"status: {status.get('status')}")

    results = requests.get(f"{BASE}/job/{job_id}/results", headers=headers(), timeout=60).json()
    url = requests.get(f"{BASE}/job/{job_id}/download-url", headers=headers(), timeout=60).json()["url"]
    zip_bytes = requests.get(url, timeout=300).content

    import zipfile

    zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    md_names = [n for n in zf.namelist() if n.lower().endswith(".md")]
    if not md_names:
        sys.exit("No markdown output in the job result. Check the job on the Document AI dashboard.")

    text = zf.read(md_names[0]).decode("utf-8", errors="replace")
    out_path = out_dir / (pdf.stem + ".md")
    out_path.write_text(text, encoding="utf-8")
    print(f"wrote {out_path} ({len(text)} chars, {len(results.get('pages', [])) if isinstance(results, dict) else '?'} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
