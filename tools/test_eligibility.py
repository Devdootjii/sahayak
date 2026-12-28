"""Tests for the eligibility rules. Run: python tools/test_eligibility.py"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.eligibility import check, SCHEMES  # noqa: E402


def run() -> None:
    # PM-Kisan
    r = check("pm_kisan", {"land_holder": True, "excluded_category": "none"})
    assert r["verdict"] == "likely_eligible", r

    r = check("pm_kisan", {"land_holder": False})
    assert r["verdict"] == "likely_not_eligible", r

    r = check("pm_kisan", {"land_holder": True, "excluded_category": "income_tax_payer"})
    assert r["verdict"] == "likely_not_eligible" and "income tax" in r["reasons"][0].lower(), r

    r = check("pm_kisan", {"land_holder": True, "institutional_land_holder": True})
    assert r["verdict"] == "likely_not_eligible", r

    r = check("pm_kisan", {})
    assert r["verdict"] == "need_more_info" and "land_holder" in r["missing"], r

    # Ayushman Bharat
    r = check("ayushman_bharat", {"age": 72})
    assert r["verdict"] == "likely_eligible", r

    r = check("ayushman_bharat", {"age": 45, "secc_list": True})
    assert r["verdict"] == "likely_eligible", r

    r = check("ayushman_bharat", {"age": 45, "secc_list": False})
    assert r["verdict"] == "likely_not_eligible", r

    r = check("ayushman_bharat", {"age": 45})
    assert r["verdict"] == "need_more_info" and "secc_list" in r["missing"], r

    r = check("ayushman_bharat", {})
    assert r["verdict"] == "need_more_info" and "age" in r["missing"], r

    # MGNREGA
    r = check("mgnrega", {"rural_resident": True, "age": 30, "willing_unskilled_work": True,
                          "has_job_card": False})
    assert r["verdict"] == "likely_eligible" and "guarantee card" in r["next_step"].lower(), r

    r = check("mgnrega", {"rural_resident": True, "age": 16, "willing_unskilled_work": True})
    assert r["verdict"] == "likely_not_eligible", r

    r = check("mgnrega", {"rural_resident": False, "age": 30, "willing_unskilled_work": True})
    assert r["verdict"] == "likely_not_eligible", r

    r = check("mgnrega", {"rural_resident": True, "age": 30})
    assert r["verdict"] == "need_more_info" and "willing_unskilled_work" in r["missing"], r

    # Unknown scheme
    try:
        check("pm_awas", {})
    except ValueError:
        pass
    else:
        raise AssertionError("unknown scheme should raise ValueError")

    assert len(SCHEMES) == 3
    print("All eligibility tests passed.")


if __name__ == "__main__":
    run()
