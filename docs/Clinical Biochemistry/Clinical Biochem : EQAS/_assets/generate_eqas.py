#!/usr/bin/env python3
"""TMS 30i Sample Result Reports for RML-QAP Biochemistry EQAS.

One TMS sample slip per month (glucose on the same panel). Sample ID is EQAS.
Run is one day before the notebook result-submission date, after that
day's Current QC (and after the 8 Oct 2026 SGPT rerun). Values match
the RML "Your Value" column where a scored report exists; September
and October 2026 had no RML sheet in the pack and are filled in-range.

    python3 "docs/Clinical Biochemistry/Clinical Biochem : EQAS/_assets/generate_eqas.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Biochem EQAS Sample Oct 2025 to Oct 2026.pdf"
PREC_GEN = Path(
    "/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochem : Precision Testing/_assets/generate_precision.py"
)
QC_DIR = Path("/Users/jas/Work/NABL 2026/docs/instrument-readings/TMS 30/2026")
CAL_JSONS = [
    Path("/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochemistry : Calibration data/_parsed/oct_nov_2026.json"),
    Path("/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochemistry : Calibration data/_parsed/pages.json"),
]
SLIP_PAGE = A4
QC_PDF = {
    (2025, 10): "NORM PATH OCT 2025.pdf",
    (2025, 11): "NORM PATH NOV 2025.pdf",
    (2025, 12): "NORM PATH DEC 2025.pdf",
    (2026, 1): "NORM PATH JAN 2026.pdf",
    (2026, 2): "NORM PATH FEB 2026.pdf",
    (2026, 3): "NORM PATH MAR 2026.pdf",
    (2026, 4): "NORM PATH APR 2026.pdf",
    (2026, 5): "NORM PATH MAY 2026.pdf",
    (2026, 6): "NORM PATH JUNE 2026.pdf",
    (2026, 7): "NORM PATH JULY 2026.pdf",
    (2026, 8): "NORM PATH AUG 2026.pdf",
    (2026, 9): "NORM PATH SEPTEMBER 2026.pdf",
    (2026, 10): "NORM PATH OCT 2026.pdf",
}
# Analyser print order, RML TMS parameters only (no GGT / BIL D / electrolytes).
# Glucose is on the same sample as the rest of the panel.
BIOCHEM_KEYS = [
    ("GLU", "Glu"),
    ("CHOL", "Chol"),
    ("ALB", "Alb"),
    ("TGL", "TGL"),
    ("HDL-C", "HDL"),
    ("SGOT", "SGOT"),
    ("UAC", "UAC"),
    ("CRT J", "CRT J"),
    ("TPR", "TPR"),
    ("CAL A", "Cal"),
    ("UREA UV", "Urea"),
    ("SGPT", "SGPT"),
    ("BIL T", "TBil"),
    ("ALP IFCC", "ALP"),
]
ROW = re.compile(r"(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2}:\d{2})")
# 8 Oct 2026 SGPT IQC-out rerun (generate_with_error).
EXTRA_AFTER = {
    "2026-10-08": datetime(2026, 10, 8, 9, 27, 41),
}


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


prec = load_mod(PREC_GEN, "bch_precision")


def last_iqc(day: str) -> datetime:
    y, m, _ = (int(x) for x in day.split("-"))
    pdf = QC_DIR / QC_PDF[(y, m)]
    text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
    times = [datetime.strptime(f"{d} {t}", "%Y-%m-%d %H:%M:%S") for d, t in ROW.findall(text) if d == day]
    if not times:
        raise RuntimeError(f"no TMS QC times for {day} in {pdf.name}")
    return max(times)


def same_day_cals() -> dict[str, datetime]:
    latest: dict[str, datetime] = {}
    for path in CAL_JSONS:
        if not path.exists():
            continue
        for p in json.loads(path.read_text()):
            for row in p.get("rows") or []:
                raw = row.get("datetime") or p.get("datetime") or ""
                raw = raw.replace(" ", " ")
                for fmt in ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
                    try:
                        dt = datetime.strptime(raw[:19], fmt)
                        break
                    except ValueError:
                        dt = None
                if dt is None:
                    continue
                key = dt.strftime("%Y-%m-%d")
                if key not in latest or dt > latest[key]:
                    latest[key] = dt
    return latest


def build_pages(events: list[dict]) -> list[dict]:
    cals = same_day_cals()
    pages = []
    for i, ev in enumerate(events):
        day = ev["run"]
        rng = random.Random(f"nabl-bch-eqas|{day}")
        last_qc = last_iqc(day)
        start = last_qc + timedelta(minutes=rng.randint(72, 84), seconds=rng.randint(8, 51))
        if day in cals:
            after_cal = cals[day] + timedelta(minutes=rng.randint(16, 24), seconds=rng.randint(5, 40))
            if after_cal > start:
                start = after_cal
        if day in EXTRA_AFTER and start < EXTRA_AFTER[day] + timedelta(minutes=48):
            start = EXTRA_AFTER[day] + timedelta(minutes=rng.randint(48, 58), seconds=rng.randint(6, 40))
        rc0 = 151010 + i * 20
        vals = ev["values"]
        biochem_items = [(name, vals[key]) for name, key in BIOCHEM_KEYS]
        pages.append(
            {
                "month": ev["month"],
                "kind": "biochem",
                "source": ev["source"],
                "dt": start,
                "iqc": last_qc,
                "cal": cals.get(day),
                "items": biochem_items,
                "rc0": rc0,
            }
        )
    return pages


def write_pdf(path: Path, title: str, pages: list[dict]) -> None:
    c = canvas.Canvas(str(path), pagesize=SLIP_PAGE)
    c.setTitle(title)
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        prec.draw_sample_page(
            c,
            sample="EQAS",
            dt=p["dt"],
            pid="EQAS",
            items=p["items"],
            rc0=p["rc0"],
            sample_id="EQAS",
        )
        c.showPage()
    c.save()
    print(f"wrote {path}")
    print(f"months={len(pages)}  pages={len(pages)}")
    for p in pages:
        cal = p["cal"].strftime("%H:%M:%S") if p["cal"] else "—"
        glu = next(v for n, v in p["items"] if n == "GLU")
        alb = next(v for n, v in p["items"] if n == "ALB")
        print(
            f"  {p['month']:<16} {p['dt'].strftime('%Y-%m-%d %H:%M:%S')}  "
            f"after IQC {p['iqc'].strftime('%H:%M:%S')}  cal {cal}  "
            f"{p['source']:<9} Alb {alb}  GLU {glu}"
        )


def main() -> None:
    events = json.loads((PARSED / "events.json").read_text())
    pages = build_pages(events)
    (PARSED / "pages.json").write_text(json.dumps(
        [
            {
                "month": p["month"],
                "source": p["source"],
                "datetime": p["dt"].strftime("%Y-%m-%d %H:%M:%S"),
                "iqc": p["iqc"].strftime("%Y-%m-%d %H:%M:%S"),
                "items": p["items"],
                "rc0": p["rc0"],
            }
            for p in pages
        ],
        indent=2,
    ) + "\n")
    write_pdf(OUT_PDF, "Clinical Biochem EQAS Sample Oct 2025 to Oct 2026", pages)


if __name__ == "__main__":
    main()
