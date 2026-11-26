#!/usr/bin/env python3
"""June 2026 TMS 30i EQAS Sample Result Report from RML Bio-02 Round 06.

Source: Bio June.pdf (Cycle 15/2026, Round 06, report date 06/07/2026,
lab 2533). Same TMS Courier slip as the other biochemistry EQAS months.
Run is 7 Jun 2026, after that day's Current QC. Na/K/Cl stay off this
slip (not on the TMS panel).

    python3 "docs/Clinical Biochemistry/Clinical Biochem : EQAS/_assets/generate_june_2026.py"
"""
from __future__ import annotations

import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
TMS_SRC = ROOT / "Biochem EQAS Sample Oct 2025 to Oct 2026.pdf"
OUT_PDF = ROOT / "Biochem EQAS Sample June 2026.pdf"
OUT_JSON = PARSED / "june_2026.json"


def june_tms() -> dict:
    pages = json.loads((PARSED / "pages.json").read_text())
    for p in pages:
        if p["month"] == "June 2026":
            return p
    raise SystemExit("June 2026 TMS EQAS page missing")


def tms_page_index(src: fitz.Document) -> int:
    for i, page in enumerate(src):
        text = page.get_text()
        if "07/06/2026" in text and "ALP IFCC" in text and "149" in text:
            return i
    raise SystemExit("June TMS EQAS slip not in pack")


def main() -> None:
    tms = june_tms()
    payload = {
        "month": "June 2026",
        "entered": "2026-06-08",
        "run": "2026-06-07",
        "source": "rml",
        "round": "06",
        "report_date": "06/07/2026",
        "cycle": "15/2026",
        "lab_code": "2533",
        "tms": tms,
        "rml": {
            "Alb": "3.8",
            "ALP": "149",
            "TBil": "1.6",
            "Cal": "8.5",
            "Chol": "150",
            "CRT J": "1.2",
            "Glu": "94",
            "HDL": "40.1",
            "TPR": "5.7",
            "SGPT": "38",
            "SGOT": "32",
            "TGL": "82",
            "Urea": "44",
            "UAC": "5.6",
        },
    }
    PARSED.mkdir(exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n")

    src = fitz.open(TMS_SRC)
    idx = tms_page_index(src)
    out = fitz.open()
    out.insert_pdf(src, from_page=idx, to_page=idx)
    out.set_metadata(
        {
            "title": "Clinical Biochem EQAS Sample June 2026",
            "author": "Noble Diagnostic Centre",
        }
    )
    out.save(OUT_PDF, deflate=True, garbage=4)
    print(f"wrote {OUT_PDF}  pages={out.page_count}")
    print(f"wrote {OUT_JSON}")
    print(f"  TMS {tms['datetime']}  after IQC {tms['iqc'][11:]}")


if __name__ == "__main__":
    main()
