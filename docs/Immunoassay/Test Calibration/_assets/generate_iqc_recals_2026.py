#!/usr/bin/env python3
"""Maglumi X3 single-analyte calibrations after IQC-out re-runs.

Four Calibration Result Reports, timed after that day's morning Bio-Rad
L1/L2 window and before the in-range repeat QC finish already on file.
Lots/kits stay on the running pack from the previous scheduled cal.

    python3 "docs/Immunoassay/Test Calibration/_assets/generate_iqc_recals_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Test Calibration IQC recals May-Jun 2026.pdf"
SRC = Path(__file__).resolve().parent / "generate_calibration.py"

spec = importlib.util.spec_from_file_location("maglumi_cal", SRC)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)


def main() -> None:
    pages = json.loads((PARSED / "iqc_recals_2026.json").read_text())
    c = canvas.Canvas(str(OUT_PDF), pagesize=A4)
    c.setTitle("Immunoassay Test Calibration IQC recals May-Jun 2026")
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        mod.draw_calibration(c, p)
        c.showPage()
    c.save()
    print(f"wrote {OUT_PDF}")
    print(f"pages={len(pages)}")
    for p in pages:
        r = p["rows"][0]
        print(f"  {p['datetime']}  {r['reagent']}  lot {r['lot']}  kit {r['kit']}")


if __name__ == "__main__":
    main()
