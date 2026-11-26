#!/usr/bin/env python3
"""Maglumi X3 Calibration Result Report for November 2026.

One full run on the 28-day cycle after 19 Oct 2026 (16 Nov). Lots stay on
that run. Kit numbers are new. Calibrator means stay inside the band already
seen on each current lot.

    python3 "docs/Immunoassay/Test Calibration/_assets/generate_nov_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Test Calibration Nov 2026.pdf"
SRC = Path(__file__).resolve().parent / "generate_calibration.py"

spec = importlib.util.spec_from_file_location("maglumi_cal", SRC)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def main() -> None:
    pages = json.loads((PARSED / "nov_2026.json").read_text())
    c = canvas.Canvas(str(OUT_PDF), pagesize=A4)
    c.setTitle("Immunoassay Test Calibration Nov 2026")
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        mod.draw_calibration(c, p)
        c.showPage()
    c.save()
    print(f"wrote {OUT_PDF}")
    print(f"pages={len(pages)}")
    for p in pages:
        print(f"  {p['datetime']}  n={len(p['rows'])}  {p['file']}")


if __name__ == "__main__":
    main()
