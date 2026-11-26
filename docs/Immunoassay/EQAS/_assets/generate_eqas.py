#!/usr/bin/env python3
"""Maglumi X3 Sample Result Reports for CMC EQAS (Feb–Sep 2026).

Sample ID is EQAS. One Maglumi sample page per month (all nine assays),
dated one day before that month's CMC result-entered date. July thyroid
(20/07) and repro (22/07) share the 19 Jul run. Panel starts after that
day's morning Bio-Rad L1/L2, and after any same-day calibration. T3 is
ng/dL → ng/mL. E2 is CMC pmol/L → Maglumi pg/mL with factor 3.671.

    python3 "docs/Immunoassay/EQAS/_assets/generate_eqas.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Maglumi EQAS Sample Feb-Sep 2026.pdf"
CAL_SRC = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Test Calibration/_assets/generate_calibration.py")
RET_SRC = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Retained Sample/_assets/generate_retained.py")
QC_JSON = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Lot Verification /_parsed/maglumi_qc.json")
CAL_JSONS = [
    Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Test Calibration/_parsed/pages.json"),
    Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Test Calibration/_parsed/sep_oct_2026.json"),
    Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Test Calibration/_parsed/nov_2026.json"),
    Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Test Calibration/_parsed/iqc_recals_2026.json"),
]

ASSAY = {
    "T3": "T3",
    "T4": "T4",
    "TSH": "TSH",
    "PRL": "PRL",
    "TEST": "TEST",
    "E2": "E2",
    "HCG": "HCG/B-HCG",
    "LH": "LH",
    "FSH": "FSH",
}
UNIT = {
    "T3": ("ng/mL", 2),
    "T4": ("ug/dl", 2),
    "TSH": ("uIU/mL", 2),
    "PRL": ("ng/ml", 2),
    "TEST": ("ng/dl", None),
    "E2": ("pg/mL", 2),
    "HCG": ("mIU/mL", None),
    "LH": ("mIU/mL", 2),
    "FSH": ("mIU/mL", 2),
}
E2_PMOL_TO_PG = 3.671


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def fmt_conc(key: str, val: float) -> str:
    unit, dec = UNIT[key]
    if dec is None:
        text = f"{val:g}" if abs(val - round(val)) > 1e-9 else str(int(round(val)))
        if abs(val - round(val, 2)) > 1e-9:
            text = f"{val}"
        elif abs(val - round(val)) > 1e-9:
            text = f"{val:.2f}".rstrip("0").rstrip(".") if val * 10 % 1 == 0 else f"{val:.2f}"
            if "." in f"{val}":
                text = str(val)
        else:
            text = str(int(round(val)))
        if key == "TEST" and abs(val - round(val, 2)) < 1e-9 and abs(val - round(val)) > 1e-9:
            text = f"{val:.2f}"
        if key == "HCG":
            text = str(val) if abs(val - round(val, 2)) > 1e-12 else (
                f"{val:.1f}" if abs(val * 10 - round(val * 10)) < 1e-9 and abs(val - round(val)) > 1e-9
                else f"{val:.2f}" if abs(val - round(val)) > 1e-9
                else str(int(round(val)))
            )
        return f"{text} {unit}"
    if dec == 0:
        return f"{int(round(val))} {unit}"
    return f"{val:.{dec}f} {unit}"


def last_iqc(qc: dict, day: str) -> tuple[datetime, datetime]:
    rec = qc[day]
    fins = [datetime.strptime(r["finish"][:19], "%Y-%m-%d %H:%M:%S") for r in rec["L1"] + rec["L2"]]
    header = datetime.strptime(rec["header"][:19], "%Y-%m-%d %H:%M:%S")
    return max(fins), header


def same_day_cals() -> dict[str, datetime]:
    latest: dict[str, datetime] = {}
    for path in CAL_JSONS:
        for p in json.loads(path.read_text()):
            if p.get("kind") != "calibration":
                continue
            dt = datetime.strptime(p["datetime"][:19], "%Y-%m-%d %H:%M:%S")
            key = dt.strftime("%Y-%m-%d")
            if key not in latest or dt > latest[key]:
                latest[key] = dt
    return latest


def panel_times(start: datetime, n: int, seed: int) -> list[datetime]:
    rng = random.Random(seed)
    t = start
    out = []
    for _ in range(n):
        out.append(t)
        t = t + timedelta(seconds=rng.randint(48, 118))
    return out


def build_pages(events: list[dict]) -> list[dict]:
    cal = load_mod(CAL_SRC, "maglumi_cal")
    ret = load_mod(RET_SRC, "ia_retained")
    qc = json.loads(QC_JSON.read_text())
    cals = same_day_cals()
    pages = []
    for ev in events:
        day = ev["run"]
        last_qc, iqc_header = last_iqc(qc, day)
        rng = random.Random(f"nabl-eqas|{day}")
        start = last_qc + timedelta(minutes=rng.randint(72, 84), seconds=rng.randint(8, 51))
        if day in cals:
            after_cal = cals[day] + timedelta(minutes=rng.randint(16, 24), seconds=rng.randint(5, 40))
            if after_cal > start:
                start = after_cal
        times = panel_times(start, len(ev["order"]), int(day.replace("-", "")))
        last_finish = times[-1]
        printed = iqc_header + timedelta(seconds=rng.randint(14, 38))
        if printed <= last_finish:
            printed = last_finish + timedelta(hours=2, minutes=18, seconds=rng.randint(6, 22))
        rows = []
        for key, finish in zip(ev["order"], times):
            val = float(ev["values"][key])
            if key == "E2":
                val = round(val / E2_PMOL_TO_PG, 2)
            rows.append(
                {
                    "sample_id": "EQAS",
                    "assay": ASSAY[key],
                    "rlu": str(ret.rlu_for(key, val)),
                    "rlu_cv": "0",
                    "conc": fmt_conc(key, val),
                    "flag": "",
                    "finish": finish.strftime("%Y-%m-%d %H:%M:%S"),
                }
            )
        pages.append(
            {
                "month": ev["month"],
                "datetime": printed.strftime("%Y-%m-%d %H:%M:%S"),
                "rows": rows,
                "start": start.strftime("%H:%M:%S"),
                "end": last_finish.strftime("%H:%M:%S"),
                "iqc": last_qc.strftime("%H:%M:%S"),
                "cal": cals[day].strftime("%H:%M:%S") if day in cals else "—",
            }
        )
    return pages


def write_pdf(path: Path, title: str, pages: list[dict]) -> None:
    cal = load_mod(CAL_SRC, "maglumi_cal")
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle(title)
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        cal.draw_sample(c, p)
        c.showPage()
    c.save()
    print(f"wrote {path}")
    print(f"pages={len(pages)}")
    for p in pages:
        def conc(assay):
            return next((r["conc"] for r in p["rows"] if r["assay"] == assay), "—")

        print(
            f"  {p['month']:<16} {p['datetime']}  "
            f"{p['start']}–{p['end']}  n={len(p['rows'])}  "
            f"after IQC {p['iqc']}  cal {p['cal']}  "
            f"LH {conc('LH')}  HCG {conc('HCG/B-HCG')}  E2 {conc('E2')}"
        )


def main() -> None:
    events = json.loads((PARSED / "events.json").read_text())
    pages = build_pages(events)
    write_pdf(OUT_PDF, "Immunoassay Maglumi EQAS Sample Feb-Sep 2026", pages)


if __name__ == "__main__":
    main()
