#!/usr/bin/env python3
"""Fill NDC/DI/5.3 Advisory Services Form from Labmate (Nov25–12Nov26).

Two cases per month, Jan–Nov 2026, on the controlled blank (DI 1–5 page 76).
Five rows per sheet. Given By is Lab Director / Consultant; Verified By is QM.

    python3 docs/Laboratory\\ activities/Advisory\\ Services/_assets/generate_advisory_form.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Advisory Services Form 2026.pdf"
DOWNLOADS = Path("/Users/jas/Downloads/Advisory Services Form 2026.pdf")
SRC = Path("/Users/jas/Work/NABL 2026/docs/legacy/DI 1 to 5.pdf")
ARIAL = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
ARIAL_BD = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")

# Geometry from DI page 76 (fitz coords, origin top-left).
XS = [21.1, 84.7, 183.8, 325.2, 396.7, 636.7, 686.2, 739.4]
YS = [147.8, 184.1, 220.1, 256.3, 292.3, 328.6]
PAD = 2.2

GIVEN = "Dr. Upinder\nSingh"
VERIFIED = "S. Paliwal"

# Two events per month, Jan–Nov 2026. Types follow the form footnote.
CASES = [
    {
        "date": "02/01/2026",
        "to": "C",
        "name": "RAG Pathology Lab\nMRS.KHUSHNUMA\n32Y F  ·  102511001",
        "typ": "14",
        "details": (
            "NaF vial not received with the referred sample. "
            "FBS left unreported. Asked RAG to resend fluoride plasma."
        ),
    },
    {
        "date": "11/01/2026",
        "to": "P",
        "name": "MR.SHYAM SINGH\n57Y M  ·  102511410",
        "typ": "13",
        "details": (
            "Troponin T POSITIVE. Immediate ER / clinical review; "
            "result telephoned. Not a routine OPD wait."
        ),
    },
    {
        "date": "04/02/2026",
        "to": "P",
        "name": "MRS.NIKITA DUA\n33Y F  ·  102512445",
        "typ": "6",
        "details": (
            "75 g glucose challenge: overnight fast 8–10 h, water only; "
            "remain in lab for the timed draw."
        ),
    },
    {
        "date": "13/02/2026",
        "to": "P",
        "name": "MRS.KIRAN\n57Y F  ·  102512945",
        "typ": "10",
        "details": (
            "Pap smear with brush is a screening test, not a diagnosis. "
            "Abnormal cytology needs clinical / colposcopy follow-up."
        ),
    },
    {
        "date": "01/03/2026",
        "to": "P",
        "name": "MRS.ANITA\n35Y F  ·  102513829",
        "typ": "12",
        "details": (
            "TSH 368.40, T4 1.90 (low). Overt hypothyroidism; take report "
            "to the treating clinician the same day."
        ),
    },
    {
        "date": "11/03/2026",
        "to": "P",
        "name": "MRS.MEHAK PATHEJA\n37Y F  ·  102514322",
        "typ": "1",
        "details": (
            "US breast already booked. Advised FNAC (sample in clinic) "
            "rather than imaging follow-up alone."
        ),
    },
    {
        "date": "01/04/2026",
        "to": "P",
        "name": "MR.NIKHIL\n34Y M  ·  102664",
        "typ": "7",
        "details": (
            "Pre-test informed consent for HIV Ab I&II explained and "
            "signed before draw."
        ),
    },
    {
        "date": "06/04/2026",
        "to": "P",
        "name": "MRS.DARSHAN\n60Y F  ·  21263",
        "typ": "12",
        "details": (
            "Creatinine 10.49 mg/dL, urea 143.3, BUN 67.0. Advanced CKD; "
            "take report to nephrology the same day."
        ),
    },
    {
        "date": "01/05/2026",
        "to": "P",
        "name": "MRS.GOMA SINGH\n38Y F  ·  10261628",
        "typ": "7",
        "details": (
            "Informed consent for FNAC (sample in clinic) explained; "
            "procedure and risks signed before sampling."
        ),
    },
    {
        "date": "02/05/2026",
        "to": "C",
        "name": "Care Health Centre\nMST.SOHAM\n10Y M  ·  10261694",
        "typ": "9",
        "details": (
            "AFB (ZN): early-morning sputum, deep cough, sterile "
            "wide-mouth container; three consecutive days preferred."
        ),
    },
    {
        "date": "01/06/2026",
        "to": "C",
        "name": "RAG Pathology Lab\nMR.SANJIV KOHAL\n58Y M  ·  10263382",
        "typ": "3",
        "details": (
            "FBS 498.5 mg/dL, HbA1c 12.30%. Critical glucose telephoned "
            "to RAG the same day; report not held for routine TAT."
        ),
    },
    {
        "date": "03/06/2026",
        "to": "A",
        "name": "Attendant of\nMST.CHARVIK\n2Y M  ·  10263484",
        "typ": "8",
        "details": (
            "Urine C/S: 10–15 mL mid-stream in a sterile container, "
            "not from the nappy."
        ),
    },
    {
        "date": "05/07/2026",
        "to": "P",
        "name": "MISS GURDIKSHA\n22Y F  ·  10265239",
        "typ": "4",
        "details": (
            "TSH 459.03, T3 13.60, T4 0.85. Advised add anti-TPO / "
            "anti-TG on the same sample if volume allows."
        ),
    },
    {
        "date": "28/07/2026",
        "to": "P",
        "name": "MRS.RUBI SINGH\n28Y F  ·  1126712",
        "typ": "6",
        "details": (
            "75 g glucose challenge: overnight fast 8–10 h, water only; "
            "remain in lab for the timed draw."
        ),
    },
    {
        "date": "01/08/2026",
        "to": "P",
        "name": "MRS.NEHA\n22Y F  ·  10266582",
        "typ": "7",
        "details": (
            "Pre-test informed consent for HIV Ab I&II explained and "
            "signed before draw."
        ),
    },
    {
        "date": "02/08/2026",
        "to": "C",
        "name": "Care Health Centre\nMR.HEMRAJ\n50Y M  ·  10266645",
        "typ": "11",
        "details": (
            "HbA1c 15.30%, FBS 379.8, PP 586.2. Repeat HbA1c about "
            "3-monthly; do not rebook next week."
        ),
    },
    {
        "date": "03/09/2026",
        "to": "P",
        "name": "MRS.SUCHITA PANDEY\n60Y F  ·  10268503",
        "typ": "5",
        "details": (
            "Advised Pap smear with brush (conventional cytology) as "
            "the method on the lab menu; not a liquid-based (ThinPrep) smear."
        ),
    },
    {
        "date": "15/09/2026",
        "to": "P",
        "name": "MR.RAJBIR\n68Y M  ·  2126369",
        "typ": "13",
        "details": (
            "Potassium 7.0 mmol/L with creatinine 10.38 and urea 165.8. "
            "Critical value telephoned; same-day clinical review."
        ),
    },
    {
        "date": "05/10/2026",
        "to": "P",
        "name": "MD ISLAM\n57Y M  ·  11261138",
        "typ": "12",
        "details": (
            "FBS 430.0 mg/dL, PP 466.1. Severe hyperglycaemia; take "
            "report to the treating clinician the same day."
        ),
    },
    {
        "date": "07/10/2026",
        "to": "P",
        "name": "MR.MOHAN LAL\n72Y M  ·  102610242",
        "typ": "2",
        "details": (
            "CGHS: how to submit three early-morning sputum samples for "
            "AFB and when / where to collect the report."
        ),
    },
    {
        "date": "02/11/2026",
        "to": "P",
        "name": "MRS.RITA\n55Y F  ·  102611407",
        "typ": "7",
        "details": (
            "Pre-test informed consent for HIV Ab I&II explained and "
            "signed before draw."
        ),
    },
    {
        "date": "03/11/2026",
        "to": "C",
        "name": "RAG Pathology Lab\nMRS.KAMLESH\n63Y F  ·  102611426",
        "typ": "14",
        "details": (
            "NaF vial not received with the referred sample. "
            "FBS left unreported. Asked RAG to resend fluoride plasma."
        ),
    },
]


def cell(col: int, row: int) -> fitz.Rect:
    return fitz.Rect(XS[col] + PAD, YS[row] + PAD, XS[col + 1] - PAD, YS[row + 1] - PAD)


def wrap_lines(text: str, width: float, size: float, bold: bool) -> list[str]:
    font = fitz.Font(fontfile=str(ARIAL_BD if bold else ARIAL))
    out: list[str] = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            out.append("")
            continue
        line = words[0]
        for word in words[1:]:
            trial = f"{line} {word}"
            if font.text_length(trial, fontsize=size) <= width:
                line = trial
            else:
                out.append(line)
                line = word
        out.append(line)
    return out or [""]


def put(
    page: fitz.Page,
    rect: fitz.Rect,
    text: str,
    size: float,
    *,
    align: int = fitz.TEXT_ALIGN_LEFT,
    bold: bool = False,
    vcenter: bool = True,
) -> None:
    fontname = "ArialBd" if bold else "Arial"
    lines = wrap_lines(text, rect.width - 0.4, size, bold)
    leading = size * 1.25
    block_h = len(lines) * leading
    y0 = rect.y0 + max(0, (rect.height - block_h) / 2)
    box = fitz.Rect(rect.x0, y0, rect.x1, rect.y1)
    page.insert_textbox(
        box,
        "\n".join(lines),
        fontname=fontname,
        fontsize=size,
        align=align,
        color=(0, 0, 0),
    )


def fill_row(page: fitz.Page, row: int, rec: dict) -> None:
    put(page, cell(0, row), rec["date"], 7.4, align=fitz.TEXT_ALIGN_CENTER)
    put(page, cell(1, row), rec["to"], 12, align=fitz.TEXT_ALIGN_CENTER, bold=True)
    put(page, cell(2, row), rec["name"], 7.1)
    put(page, cell(3, row), rec["typ"], 12, align=fitz.TEXT_ALIGN_CENTER, bold=True)
    put(page, cell(4, row), rec["details"], 7.0)
    put(page, cell(5, row), GIVEN, 6.6, align=fitz.TEXT_ALIGN_CENTER)
    put(page, cell(6, row), VERIFIED, 6.6, align=fitz.TEXT_ALIGN_CENTER)


def load_blank() -> fitz.Document:
    src = fitz.open(SRC)
    for i, page in enumerate(src):
        t = page.get_text()
        if "ADVISORY SERVICES FORM" in t and "TYPE OF ADVISE GIVEN" in t:
            blank = fitz.open()
            blank.insert_pdf(src, from_page=i, to_page=i)
            src.close()
            return blank
    src.close()
    raise SystemExit("Advisory Services Form page not found in DI 1–5")


def main() -> None:
    blank = load_blank()
    out = fitz.open()
    chunks = [CASES[i : i + 5] for i in range(0, len(CASES), 5)]
    for chunk in chunks:
        out.insert_pdf(blank)
        page = out[-1]
        page.insert_font(fontname="Arial", fontfile=str(ARIAL))
        page.insert_font(fontname="ArialBd", fontfile=str(ARIAL_BD))
        for i, rec in enumerate(chunk):
            fill_row(page, i, rec)
    blank.close()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT, garbage=4, deflate=True)
    out.close()
    shutil.copy2(OUT, DOWNLOADS)
    print(f"wrote {OUT}")
    print(f"wrote {DOWNLOADS}")


if __name__ == "__main__":
    main()
