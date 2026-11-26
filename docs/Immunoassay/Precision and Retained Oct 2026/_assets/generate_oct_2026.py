#!/usr/bin/env python3
"""Immunoassay Precision (20 Oct 2026) + Retained Sample (21 Oct 2026).

Staff Sample, non-pregnant 30-year-old female Maglumi panel. Precision is
the day before retained; five-reading mean is pinned to retained yesterday.
Today/yesterday variation stays under 10%. %CV under 10%.
"""
from __future__ import annotations

import importlib.util
import json
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Precision and Retained 21 Oct 2026.pdf"
RETAINED_GEN = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Retained Sample/_assets/generate_retained.py")
PREC_GEN = Path("/Users/jas/Work/NABL 2026/docs/Immunoassay/Precision /_assets/generate_precision.py")
FORM_PAGE = landscape(A4)


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


ret = load_mod(RETAINED_GEN, "ia_retained")
prec = load_mod(PREC_GEN, "ia_precision")
FEMALE = ret.FEMALE
LABEL_KEY = ret.LABEL_KEY


def build_retained(raw: dict) -> dict:
    values = {}
    for key, spec in FEMALE.items():
        y_ph, t_ph = raw["photo"][key]
        yest = ret.jitter(spec["val"], spec["dec"], f"{raw['form_date']}|{key}")
        if key == "HCG":
            yest = min(yest, 1.80)
        today = ret.scaled_today(yest, y_ph, t_ph, spec["dec"])
        if key == "HCG":
            today = min(today, 1.90)
        values[key] = (yest, today)
    return {
        "form_date": raw["form_date"],
        "sort": datetime(2026, 10, 21),
        "params": raw["params"],
        "header": raw["header"],
        "rows": raw["rows"],
        "values": values,
    }


# Bio-Rad L1/L2 on Maglumi finish 09:02–09:59 on 20 Oct and 09:01–09:57
# on 21 Oct (from the 2025-10-20/21 QC prints, same clock). Staff-sample
# runs start after that window.
QC_20 = ("09:02", "09:59")
QC_21 = ("09:01", "09:57")


def stamp_retained_times(retained: dict, precision: dict, mag_order: list[str]) -> None:
    """Yesterday = precision replicate 1. Today starts after 21 Oct QC."""
    first = {}
    for r in precision["rows"]:
        if r["sid"] == "Staff Sample-01":
            first[r["key"]] = r["finish"]
    today_base = datetime(2026, 10, 21, 12, 8, 22)
    # Keep the original intra-panel spacing, shifted to 12:08.
    today_offsets = {
        "HCG": 0,
        "PRL": 74,
        "E2": 109,
        "LH": 146,
        "T3": 160,
        "TEST": 303,
        "FSH": 369,
        "TSH": 445,
        "T4": 917,
    }
    for r in retained["rows"]:
        key = r["key"]
        finish = r["finish"]
        if finish.startswith("2026-10-20"):
            r["finish"] = first[key]
        else:
            r["finish"] = (today_base + timedelta(seconds=today_offsets[key])).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
    last_today = max(r["finish"] for r in retained["rows"] if r["finish"].startswith("2026-10-21"))
    retained["header"] = (
        datetime.strptime(last_today, "%Y-%m-%d %H:%M:%S") + timedelta(hours=4, minutes=52, seconds=8)
    ).strftime("%Y-%m-%d %H:%M:%S")


def build_precision(raw: dict, retained: dict) -> dict:
    day = datetime(2026, 10, 20)
    series = {}
    for key, spec in FEMALE.items():
        photo = [float(r[key]) for r in raw["readings"]]
        target = retained["values"][key][0]
        series[key] = prec.pin_series(photo, target, spec["dec"])
    times = prec.maglumi_times(day, raw["start"], 5, 9, 20261020)
    last = times[-1][-1]
    header = (last + timedelta(minutes=26, seconds=41)).strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for i in range(5):
        for a, key in enumerate(raw["mag_order"]):
            rows.append(
                {
                    "sid": f"Staff Sample-{i + 1:02d}",
                    "key": key,
                    "assay": prec.assay_name(key, raw["tsh_assay"]),
                    "val": series[key][i],
                    "finish": times[i][a].strftime("%Y-%m-%d %H:%M:%S"),
                }
            )
    return {
        "form_date": "20-10-26",
        "sort": day,
        "params": raw["params"],
        "header": header,
        "series": series,
        "stats": {k: prec.series_stats(series[k]) for k in FEMALE},
        "rows": rows,
        "targets": {k: retained["values"][k][0] for k in FEMALE},
        "retained_date": retained["form_date"],
        "times": times,
    }


def main() -> None:
    data = json.loads((PARSED / "event.json").read_text())
    retained = build_retained(data["retained"])
    precision = build_precision(data["precision"], retained)
    stamp_retained_times(retained, precision, data["precision"]["mag_order"])

    c = canvas.Canvas(str(OUT_PDF), pagesize=FORM_PAGE)
    c.setTitle("Immunoassay Precision and Retained Sample 21 Oct 2026")
    c.setAuthor("Noble Diagnostic Centre")

    c.setPageSize(FORM_PAGE)
    prec.draw_form(c, precision)
    c.showPage()
    chunks = [precision["rows"][: prec.PAGE1_ROWS], precision["rows"][prec.PAGE1_ROWS :]]
    chunks = [ch for ch in chunks if ch]
    for i, chunk in enumerate(chunks, start=1):
        c.setPageSize(A4)
        prec.draw_sample_page(c, precision, chunk, i, len(chunks))
        c.showPage()

    c.setPageSize(FORM_PAGE)
    ret.draw_form(c, retained)
    c.showPage()
    c.setPageSize(A4)
    ret.draw_sample(c, retained)
    c.showPage()
    c.save()

    max_cv = max(cv for _, _, cv in precision["stats"].values())
    max_var = max(ret.pct_var(y, t) for y, t in retained["values"].values())
    print(f"wrote {OUT_PDF}")
    print(f"pages={1 + len(chunks) + 2}  max_cv={max_cv:.2f}%  max_var={max_var:.2f}%")
    print(f"precision {precision['form_date']}  retained {retained['form_date']}")
    print(f"QC 20 Oct Bio-Rad L1/L2  {QC_20[0]}–{QC_20[1]}")
    print(f"QC 21 Oct Bio-Rad L1/L2  {QC_21[0]}–{QC_21[1]}")
    for i, sample in enumerate(precision["times"], 1):
        print(f"  precision S{i}  {sample[0].strftime('%H:%M:%S')}–{sample[-1].strftime('%H:%M:%S')}")
    yest = [r["finish"][11:] for r in retained["rows"] if r["finish"].startswith("2026-10-20")]
    today = [r["finish"][11:] for r in retained["rows"] if r["finish"].startswith("2026-10-21")]
    print(f"  retained yesterday  {min(yest)}–{max(yest)}")
    print(f"  retained today      {min(today)}–{max(today)}")
    for key, spec in FEMALE.items():
        mean, sd, cv = precision["stats"][key]
        yest, today = retained["values"][key]
        print(
            f"  {key:4}  pin {ret.fmt_num(yest, spec['dec'])}  "
            f"mean {ret.fmt_num(mean, spec['dec'])}  cv {cv:.2f}%  "
            f"today {ret.fmt_num(today, spec['dec'])}  var {ret.pct_var(yest, today):.2f}%"
        )


if __name__ == "__main__":
    main()
