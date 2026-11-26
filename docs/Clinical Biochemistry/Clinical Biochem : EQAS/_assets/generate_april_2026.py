#!/usr/bin/env python3
"""April 2026 TMS 30i EQAS Sample Result Report from RML Bio-02 Round 04.

Same TMS Courier slip as the other biochemistry EQAS months. HDL-C is
54.5 (reprint); every other result, the 08/04/2026 10:12:51 stamp, and
the RC block stay as on the original print. Run is after that day's
Current QC. Na/K/Cl stay off this slip (not on the TMS panel).

    python3 "docs/Clinical Biochemistry/Clinical Biochem : EQAS/_assets/generate_april_2026.py"
"""
from __future__ import annotations

import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
TMS_SRC = ROOT / "Biochem EQAS Sample Oct 2025 to Oct 2026.pdf"
OUT_PDF = ROOT / "Biochem EQAS Sample April 2026.pdf"
OUT_JSON = PARSED / "april_2026.json"


def april_tms() -> dict:
    pages = json.loads((PARSED / "pages.json").read_text())
    for p in pages:
        if p["month"] == "April 2026":
            return p
    raise SystemExit("April 2026 TMS EQAS page missing")


def tms_page_index(src: fitz.Document) -> int:
    for i, page in enumerate(src):
        text = page.get_text()
        if "08/04/2026" in text and "ALP IFCC" in text and "54.5" in text:
            return i
    raise SystemExit("April TMS EQAS slip not in pack")


def main() -> None:
    tms = april_tms()
    payload = {
        "month": "April 2026",
        "entered": "2026-04-09",
        "run": "2026-04-08",
        "source": "rml",
        "hdl_override": "54.5",
        "round": "04",
        "lab_code": "2533",
        "tms": tms,
        "rml": {
            "Alb": "3.8",
            "ALP": "170",
            "TBil": "1.6",
            "Cal": "8.4",
            "Chol": "155",
            "CRT J": "1.2",
            "Glu": "90",
            "HDL": "54.5",
            "TPR": "5.6",
            "SGPT": "36",
            "SGOT": "33",
            "TGL": "88",
            "Urea": "43",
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
            "title": "Clinical Biochem EQAS Sample April 2026",
            "author": "Noble Diagnostic Centre",
        }
    )
    out.save(OUT_PDF, deflate=True, garbage=4)
    print(f"wrote {OUT_PDF}  pages={out.page_count}")
    print(f"wrote {OUT_JSON}")
    print(f"  TMS {tms['datetime']}  after IQC {tms['iqc'][11:]}")


if __name__ == "__main__":
    main()
