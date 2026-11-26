#!/usr/bin/env python3
"""BC2607/2609/2611 new-lot QC + L-J readings 11 Sep 2026–10 Jan 2027.

Refreshes November 2026–January 2027 monthly L-J QC Run and QCDart LJ
chart files, and copies them into docs/Hematology/.
"""
from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
HEM = ROOT.parent
MINDRAY = HEM.parent / "instrument-readings" / "Mindray BC 5380"
ASSETS_QC = MINDRAY / "_assets"
OUT_MONTHLY = MINDRAY / "2026"
PARSED = ROOT / "_parsed"
LOT_QC_PDF = ROOT / "New Lot QC BC2607-BC2611 2026.pdf"
COMBINED_PDF = ROOT / "BC2607-BC2611 New Lot QC and L-J 11Sep2026-10Jan2027.pdf"

_spec = importlib.util.spec_from_file_location("lotqc", Path(__file__).with_name("generate_lot_qc.py"))
lotqc = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
sys.modules["lotqc"] = lotqc
_spec.loader.exec_module(lotqc)

MONTH_PDFS = [
    "L-J QC Run - SEPTEMBER 2026.pdf",
    "L-J QC Run - OCTOBER 2026.pdf",
    "L-J QC Run - NOVEMBER 2026.pdf",
    "L-J QC Run - DECEMBER 2026.pdf",
    "L-J QC Run - JANUARY 2027.pdf",
    "QCDart LJ Chart Report - SEPTEMBER 2026.pdf",
    "QCDart LJ Chart Report - OCTOBER 2026.pdf",
    "QCDart LJ Chart Report - NOVEMBER 2026.pdf",
    "QCDart LJ Chart Report - DECEMBER 2026.pdf",
    "QCDart LJ Chart Report - JANUARY 2027.pdf",
]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def copy_monthly() -> None:
    names = [*MONTH_PDFS, LOT_QC_PDF.name, COMBINED_PDF.name]
    for name in names:
        src = OUT_MONTHLY / name if name.startswith(("L-J", "QCDart")) else ROOT / name
        if not src.exists():
            continue
        shutil.copy2(src, HEM / name)
        print(f"  copied {name}")


def sep_from_page(sep_pdf: Path) -> int:
    """0-based first page of 11 Sep 2026 in the September L-J QC Run PDF."""
    text = subprocess.check_output(["pdftotext", "-layout", str(sep_pdf), "-"], text=True)
    pages = text.split("\f")
    for i, page in enumerate(pages):
        if "09-11-2026" in page or "11-09-2026" in page:
            return i
    raise RuntimeError("September L-J PDF has no 11 Sep 2026 page")


def combine(lot_qc: Path, dest: Path) -> None:
    sep = OUT_MONTHLY / "L-J QC Run - SEPTEMBER 2026.pdf"
    rest = [
        OUT_MONTHLY / "L-J QC Run - OCTOBER 2026.pdf",
        OUT_MONTHLY / "L-J QC Run - NOVEMBER 2026.pdf",
        OUT_MONTHLY / "L-J QC Run - DECEMBER 2026.pdf",
        OUT_MONTHLY / "L-J QC Run - JANUARY 2027.pdf",
    ]
    charts = [
        OUT_MONTHLY / "QCDart LJ Chart Report - SEPTEMBER 2026.pdf",
        OUT_MONTHLY / "QCDart LJ Chart Report - OCTOBER 2026.pdf",
        OUT_MONTHLY / "QCDart LJ Chart Report - NOVEMBER 2026.pdf",
        OUT_MONTHLY / "QCDart LJ Chart Report - DECEMBER 2026.pdf",
        OUT_MONTHLY / "QCDart LJ Chart Report - JANUARY 2027.pdf",
    ]
    start = sep_from_page(sep)
    out = fitz.open()
    with fitz.open(lot_qc) as doc:
        out.insert_pdf(doc)
    with fitz.open(sep) as doc:
        out.insert_pdf(doc, from_page=start)
    for pdf in rest + charts:
        with fitz.open(pdf) as doc:
            out.insert_pdf(doc)
    dest.parent.mkdir(parents=True, exist_ok=True)
    out.save(str(dest))
    pages = out.page_count
    out.close()
    print(f"wrote {dest} ({pages} pages, Sep L-J from page index {start})")


def main() -> None:
    months = ["2026-11", "2026-12", "2027-01"]
    print("=== L-J QC Run Nov 2026–Jan 2027 ===")
    lj = _load("generate_lj_qc", ASSETS_QC / "generate_lj_qc.py")
    assert lj.lot_for(date(2026, 11, 10))[0] == "BC2609"
    assert lj.lot_for(date(2026, 11, 11))[0] == "BC2611"
    assert lj.lot_for(date(2027, 1, 10))[0] == "BC2611"
    assert lj.END == date(2027, 1, 10)
    assert lj.file_no_for("BC2611", "L1") == 67
    assert [(b, lv) for b, _e, lv in lj.runs_for_day(date(2026, 11, 9))] == [
        ("BC2609", "L1"),
        ("BC2611", "L1"),
    ]
    assert [(b, lv) for b, _e, lv in lj.runs_for_day(date(2026, 11, 10))] == [
        ("BC2609", "L2"),
        ("BC2611", "L2"),
    ]
    lj.main(months)

    print("\n=== QCDart LJ charts Nov 2026–Jan 2027 ===")
    charts = _load("generate_lj_charts", ASSETS_QC / "generate_lj_charts.py")
    sys.argv = [str(ASSETS_QC / "generate_lj_charts.py"), *months]
    charts.main()

    print("\n=== New Lot QC BC2607 + BC2609 + BC2611 ===")
    events_path = PARSED / "events_bc2607_bc2609.json"
    events = lotqc.build_events(
        __import__("json").loads(events_path.read_text()),
        shift=False,
        newest_first=False,
    )
    max_var = lotqc.write_lot_qc_pdf(events, LOT_QC_PDF)
    print(f"wrote {LOT_QC_PDF} events={len(events)} max_var={max_var:.2f}%")
    for e in events:
        print(f"  {e['form_date']}  {e['level']:6}  {e['old_lot']} → {e['new_lot']}")

    print("\n=== Combined pack ===")
    combine(LOT_QC_PDF, COMBINED_PDF)
    copy_monthly()
    shutil.copy2(COMBINED_PDF, OUT_MONTHLY / COMBINED_PDF.name)
    shutil.copy2(LOT_QC_PDF, OUT_MONTHLY / LOT_QC_PDF.name)
    print("done")


if __name__ == "__main__":
    main()
