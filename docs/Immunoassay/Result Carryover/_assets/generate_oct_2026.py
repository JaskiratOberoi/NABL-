#!/usr/bin/env python3
"""Maglumi X3 Result Carryover for 20 Oct 2026.

Day after the 19 Oct full calibration. After that day's Bio-Rad L1/L2
(ended 09:59) and after precision Staff Sample-01 (11:18–11:29); finishes
before Staff Sample-02 (12:48). L1/H1 are the Maglumi QC values.
% Carryover stays under 5%.

    python3 "docs/Immunoassay/Result Carryover/_assets/generate_oct_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Result Carryover 20 Oct 2026.pdf"
SRC = Path(__file__).resolve().parent / "generate_carryover.py"
QC_PATH = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Lot Verification /_parsed/maglumi_qc.json")
FORM_PAGE = landscape(A4)

# 20 Oct 2026 precision windows — do not overlap.
PRECISION = [
    (datetime(2026, 10, 20, 11, 18, 24), datetime(2026, 10, 20, 11, 29, 8)),
    (datetime(2026, 10, 20, 12, 48, 56), datetime(2026, 10, 20, 12, 58, 20)),
    (datetime(2026, 10, 20, 14, 1, 6), datetime(2026, 10, 20, 14, 11, 53)),
    (datetime(2026, 10, 20, 15, 24, 11), datetime(2026, 10, 20, 15, 35, 13)),
    (datetime(2026, 10, 20, 16, 42, 16), datetime(2026, 10, 20, 16, 51, 8)),
]


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def overlaps(a0: datetime, a1: datetime, b0: datetime, b1: datetime) -> bool:
    return a0 < b1 and b0 < a1


def main() -> None:
    co = load_mod(SRC, "ia_carryover")
    raw = json.loads((PARSED / "oct_2026.json").read_text())
    qc = json.loads(QC_PATH.read_text())
    event = co.prepare(raw, qc)

    last_qc = max(
        datetime.strptime(r["finish"][:19], "%Y-%m-%d %H:%M:%S")
        for r in qc[event["day"]]["L1"] + qc[event["day"]]["L2"]
    )
    first = min(datetime.strptime(r["finish"][:19], "%Y-%m-%d %H:%M:%S") for r in event["rows"])
    last = max(datetime.strptime(r["finish"][:19], "%Y-%m-%d %H:%M:%S") for r in event["rows"])
    if first < last_qc:
        raise RuntimeError(f"carryover {first} overlaps IQC ending {last_qc}")
    gap_min = (first - last_qc).total_seconds() / 60.0
    if gap_min < 60:
        raise RuntimeError(f"carryover starts {gap_min:.0f} min after IQC, need ≥60")
    for p0, p1 in PRECISION:
        if overlaps(first, last, p0, p1):
            raise RuntimeError(f"carryover {first}-{last} overlaps precision {p0}-{p1}")

    c = canvas.Canvas(str(OUT_PDF), pagesize=FORM_PAGE)
    c.setTitle("Immunoassay Result Carryover 20 Oct 2026")
    c.setAuthor("Noble Diagnostic Centre")
    c.setPageSize(FORM_PAGE)
    co.draw_form(c, event)
    c.showPage()
    chunks = [event["rows"][: co.PAGE1_ROWS], event["rows"][co.PAGE1_ROWS :]]
    chunks = [ch for ch in chunks if ch]
    for i, chunk in enumerate(chunks, start=1):
        c.setPageSize(A4)
        co.draw_sample_page(c, event, chunk, i, len(chunks))
        c.showPage()
    c.save()

    max_co = max(spec["carry"] for spec in event["series"].values())
    print(f"wrote {OUT_PDF}")
    print(f"pages={1 + len(chunks)}  form {event['form_date']}  max_carryover={max_co:.2f}%")
    print(
        f"IQC last {last_qc.strftime('%H:%M:%S')}  "
        f"carryover {first.strftime('%H:%M:%S')}–{last.strftime('%H:%M:%S')}  "
        f"gap {gap_min:.0f} min  print {event['header']}"
    )
    for label in event["params"]:
        key = co.LABEL_KEY[label]
        spec = event["series"][key]
        print(
            f"  {label:6} L1 {co.fmt_num(spec['L1']['val'], spec['dec'])}  "
            f"H1 {co.fmt_num(spec['H1']['val'], spec['dec'])}  "
            f"co {spec['carry']:.2f}%"
        )


if __name__ == "__main__":
    main()
