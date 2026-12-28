"""Deterministic eligibility rules for Sahayak's three schemes.

The voice agent collects a few answers and calls check(scheme, profile).
The rules live here (not in the model), and come from the official documents
in knowledge/*.md — update both together.

Verdicts
    likely_eligible       the rules point to a yes
    likely_not_eligible   a rule rules the caller out
    need_more_info        not enough answers yet, or the caller must check a list

Run from the command line:
    python tools/eligibility.py pm_kisan '{"land_holder": true}'
"""
from __future__ import annotations

import json
import sys
from typing import Any

SCHEMES = ("pm_kisan", "ayushman_bharat", "mgnrega")

PM_KISAN_EXCLUSIONS = {
    "constitutional_post": "Former or present holder of a constitutional post",
    "minister_or_mp_mla": "Former or present Minister / MP / MLA / MLC / Mayor / District Panchayat Chairperson",
    "govt_employee": "Serving or retired Central/State government officer or employee (except MTS / Class IV / Group D)",
    "pensioner_10k_plus": "Retired pensioner whose monthly pension is Rs 10,000 or more (except MTS / Class IV / Group D)",
    "income_tax_payer": "Paid income tax in the last assessment year",
    "professional": "Registered professional (doctor, engineer, lawyer, chartered accountant, architect)",
    "nri": "Non-resident Indian (for new beneficiaries)",
}


def _result(scheme: str, verdict: str, reasons: list[str], next_step: str,
            missing: list[str] | None = None) -> dict[str, Any]:
    return {
        "scheme": scheme,
        "verdict": verdict,
        "reasons": reasons,
        "next_step": next_step,
        "missing": missing or [],
    }


def check_pm_kisan(p: dict) -> dict:
    if "land_holder" not in p:
        return _result(
            "pm_kisan", "need_more_info", [],
            "Ask whether the family's name is in the land records.",
            ["land_holder"],
        )

    if p.get("institutional_land_holder"):
        return _result(
            "pm_kisan", "likely_not_eligible",
            ["Institutional land holders are excluded."],
            "Institutional land holders cannot get PM-Kisan.",
        )

    if not p.get("land_holder"):
        return _result(
            "pm_kisan", "likely_not_eligible",
            ["PM-Kisan is for landholding farmer families whose names are in the land records."],
            "If the family does have land, check the land record entry at the Patwari / Tehsil "
            "or on pmkisan.gov.in.",
        )

    category = p.get("excluded_category") or "none"
    if category != "none":
        reason = PM_KISAN_EXCLUSIONS.get(category, f"Exclusion category: {category}")
        return _result(
            "pm_kisan", "likely_not_eligible", [reason],
            "Families in an exclusion category are not eligible for PM-Kisan.",
        )

    return _result(
        "pm_kisan", "likely_eligible",
        ["Landholding farmer family, and no exclusion category reported."],
        "Check status or apply at pmkisan.gov.in (Know Your Status) or at a CSC / Patwari office. "
        "Keep Aadhaar, an Aadhaar-seeded bank account and the land record ready. "
        "Final eligibility is decided by the State/UT government.",
    )


def check_ayushman_bharat(p: dict) -> dict:
    age = p.get("age")
    if age is None:
        return _result(
            "ayushman_bharat", "need_more_info", [],
            "Ask the caller's age.", ["age"],
        )

    if age >= 70:
        return _result(
            "ayushman_bharat", "likely_eligible",
            ["All senior citizens aged 70 and above are eligible, regardless of income "
             "(Ayushman Vay Vandana)."],
            "Enrol at beneficiary.nha.gov.in, the Ayushman App, an empanelled hospital or a CSC. "
            "Aadhaar e-KYC is required and Aadhaar is the only document needed. If the family "
            "already has PM-JAY cover, the 70+ member gets an extra top-up of up to Rs 5 lakh a year.",
        )

    if p.get("secc_list") is True:
        return _result(
            "ayushman_bharat", "likely_eligible",
            ["The family is on the PM-JAY beneficiary list (SECC 2011)."],
            "Check the name at beneficiary.nha.gov.in and get the Ayushman card made at an "
            "empanelled hospital or a CSC.",
        )

    if p.get("secc_list") is False:
        return _result(
            "ayushman_bharat", "likely_not_eligible",
            ["Below 70, and the family is not on the PM-JAY beneficiary list."],
            "Below age 70, only families identified under SECC 2011 (bottom 40%) are covered. "
            "The list can be checked at beneficiary.nha.gov.in.",
        )

    return _result(
        "ayushman_bharat", "need_more_info",
        ["Below 70. Eligibility depends on whether the family is on the PM-JAY beneficiary list."],
        "Check the family name at beneficiary.nha.gov.in.",
        ["secc_list"],
    )


def check_mgnrega(p: dict) -> dict:
    missing = [k for k in ("rural_resident", "age", "willing_unskilled_work") if k not in p]
    if missing:
        return _result(
            "mgnrega", "need_more_info", [],
            "Ask whether they live in a rural area, their age, and whether they want "
            "unskilled manual work.",
            missing,
        )

    if not p.get("rural_resident"):
        return _result(
            "mgnrega", "likely_not_eligible",
            ["VB-G RAM G (Gramin) is for rural households."],
            "Urban households are not covered.",
        )
    if p["age"] < 18:
        return _result(
            "mgnrega", "likely_not_eligible",
            ["Only adult members (18 years or older) can register."],
            "Apply once the person turns 18.",
        )
    if not p.get("willing_unskilled_work"):
        return _result(
            "mgnrega", "likely_not_eligible",
            ["VB-G RAM G work is unskilled manual work."],
            "The scheme covers unskilled manual work only.",
        )

    if p.get("has_job_card"):
        return _result(
            "mgnrega", "likely_eligible",
            ["Adult member of a rural household, and already has a Gramin Rozgar Guarantee Card "
             "(or an e-KYC MGNREGA job card)."],
            "Demand work at the Gram Panchayat (oral, written or online). Employment must be "
            "given within 15 days. VB-G RAM G guarantees 125 days of work a year.",
        )
    return _result(
        "mgnrega", "likely_eligible",
        ["Adult member of a rural household, willing to do unskilled manual work."],
        "Register at the Gram Panchayat for a Gramin Rozgar Guarantee Card (an old e-KYC "
        "MGNREGA job card stays valid until the new card is issued). VB-G RAM G guarantees "
        "125 days of work a year.",
    )


def check(scheme: str, profile: dict) -> dict:
    """Dispatch to the right scheme's rules."""
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme {scheme!r}; expected one of {SCHEMES}")
    if scheme == "pm_kisan":
        return check_pm_kisan(profile)
    if scheme == "ayushman_bharat":
        return check_ayushman_bharat(profile)
    return check_mgnrega(profile)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    scheme = sys.argv[1]
    profile = json.loads(sys.argv[2])
    print(json.dumps(check(scheme, profile), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
