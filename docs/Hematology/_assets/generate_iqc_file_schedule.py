#!/usr/bin/env python3
"""Mindray BC-5380 IQC file / lot schedule, 15-day vial intervals.

01 Nov 2025 – 24 Nov 2026. Landscape A4, NDC/DI/7.3.7 header.
"""
from __future__ import annotations

import calendar
import importlib.util
import shutil
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Mindray BC-5380 IQC File and Lot Schedule 01Nov2025-24Nov2026.pdf"
HEMAT_NEW = ROOT / "Hemat-new"
BRAND = Path("/Users/jas/Work/NABL 2026/app/public/brand")
LJ_GEN = Path(
    "/Users/jas/Work/NABL 2026/docs/instrument-readings/Mindray BC 5380/_assets/generate_lj_qc.py"
)
PAGE = landscape(A4)

START = date(2025, 11, 1)
END = date(2026, 11, 24)

_spec = importlib.util.spec_from_file_location("ljqc", LJ_GEN)
lj = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(lj)

_ARIAL = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
_ARIAL_BD = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
if _ARIAL.exists():
    pdfmetrics.registerFont(TTFont("CalSans", str(_ARIAL)))
    FONT = "CalSans"
else:
    FONT = "Helvetica"
if _ARIAL_BD.exists():
    pdfmetrics.registerFont(TTFont("CalSans-Bold", str(_ARIAL_BD)))
    FONT_BOLD = "CalSans-Bold"
else:
    FONT_BOLD = "Helvetica-Bold"

LINE = Color(0.2, 0.2, 0.2)
HEADER_FILL = Color(0.18, 0.18, 0.18)
ZEBRA = Color(0.96, 0.96, 0.96)
GROUP_FILL = Color(0.92, 0.92, 0.92)


def fmt_day(d: date) -> str:
    return d.strftime("%d-%m-%Y")


def fmt_span(a: date, b: date) -> str:
    if a == b:
        return fmt_day(a)
    return f"{fmt_day(a)}  –  {fmt_day(b)}"


def interval_key(d: date):
    if lj.overlap_handover(d):
        return ("day", d, d)
    if d >= lj.BC2611_OPEN:
        open_day = lj.BC2611_OPEN
        block = min((d - open_day).days // 15, 3)
        a = open_day + timedelta(days=block * 15)
        b = min(open_day + timedelta(days=(block + 1) * 15 - 1), lj.END, END)
        return ("block", a, b)
    if d >= lj.BC2609_OPEN:
        open_day = lj.BC2609_OPEN
        block = min((d - open_day).days // 15, 3)
        a = open_day + timedelta(days=block * 15)
        b = min(open_day + timedelta(days=(block + 1) * 15 - 1), date(2026, 11, 10))
        return ("block", a, b)
    a = date(d.year, d.month, 1 if d.day <= 15 else 16)
    last_d = (
        15
        if d.day <= 15
        else calendar.monthrange(d.year, d.month)[1]
    )
    b = date(d.year, d.month, last_d)
    return ("cal", a, b)


def build_rows() -> list[dict]:
    groups: list[dict] = []
    index: dict[tuple, dict] = {}
    d = START
    while d <= END:
        if d in lj.HOLIDAYS:
            d += timedelta(days=1)
            continue
        kind, a, b = interval_key(d)
        key = (kind, a, b)
        rec = index.get(key)
        if rec is None:
            rec = {
                "kind": kind,
                "a": a,
                "b": b,
                "days": [],
                "runs": defaultdict(list),
            }
            index[key] = rec
            groups.append(rec)
        rec["days"].append(d)
        for base, _exp, lid in lj.runs_for_day(d):
            fno = lj.file_no_for(base, lid)
            lot = base + lj.LEVELS[lid]["suffix"]
            rec["runs"][(lid, lj.LEVELS[lid]["name"], fno, lot)].append(d)
        d += timedelta(days=1)

    rows: list[dict] = []
    for rec in groups:
        days = rec["days"]
        span = fmt_span(days[0], days[-1])
        items = sorted(rec["runs"].items(), key=lambda x: x[0][0])
        for i, ((lid, level, fno, lot), run_days) in enumerate(items):
            rows.append(
                {
                    "span": span if i == 0 else "",
                    "ndays": str(len(days)) if i == 0 else "",
                    "level": level,
                    "fno": str(fno),
                    "lot": lot,
                    "runs": str(len(run_days)),
                    "group": rec["a"].toordinal(),
                }
            )
    return rows


def draw_footer(c: canvas.Canvas, left: float, right: float, page: int, n_pages: int) -> None:
    fy, fh = 14, 64
    logo = BRAND / "ndc-logo.png"
    qm = BRAND / "sign-quality-manager.png"
    ld = BRAND / "sign-lab-director.png"
    footer_right = right - 56
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.rect(left, fy, footer_right - left, fh, stroke=1, fill=0)
    c.line(left, fy + 46, footer_right, fy + 46)
    c.line(left, fy + 32, footer_right, fy + 32)
    c.line(left, fy + 18, footer_right, fy + 18)
    mid = left + (footer_right - left) * 0.58
    c.line(mid, fy + 32, mid, fy + fh)
    c.setFillColor(black)
    c.setFont(FONT_BOLD, 10)
    c.drawString(left + 8, fy + 52, "NOBLE DIAGNOSTIC CENTRE")
    c.setFont(FONT, 8)
    c.drawString(mid + 6, fy + 52, "Doc No. NDC / DI / 7.3.7")
    c.drawString(left + 8, fy + 37, "Documented Information – Ensuring the validity of results")
    c.drawString(mid + 6, fy + 37, f"Page {page} of {n_pages}")
    meta_w = (mid - left) / 4
    metas = [
        "Issue No. IV",
        "Issue Date: 01 04 2024",
        "Rev No. 00",
        "Revision Date: --",
    ]
    for i, m in enumerate(metas):
        x = left + i * meta_w
        if i:
            c.line(x, fy + 18, x, fy + 32)
        c.setFont(FONT, 7)
        c.drawString(x + 4, fy + 22, m)
    if qm.exists():
        c.drawImage(str(qm), left + 10, fy + 5, width=46, height=12, mask="auto", preserveAspectRatio=True)
    if ld.exists():
        c.drawImage(str(ld), left + 160, fy + 5, width=52, height=12, mask="auto", preserveAspectRatio=True)
    c.setFont(FONT, 6.5)
    c.drawString(left + 8, fy + 2, "Prepared By Quality Manager")
    c.drawString(left + 158, fy + 2, "Approved By Lab Director")
    c.rect(mid, fy, footer_right - mid, 18, stroke=1, fill=0)
    c.setFont(FONT_BOLD, 8)
    c.drawCentredString((mid + footer_right) / 2, fy + 5, "CONTROLLED COPY")
    if logo.exists():
        c.drawImage(str(logo), right - 52, fy + 8, width=48, height=48, mask="auto", preserveAspectRatio=True)


def draw_pages(rows: list[dict], dest: Path) -> None:
    w, h = PAGE
    left, right = 22, w - 22
    top = h - 18
    footer_top = 14 + 64 + 18
    cols = [
        ("Interval", 0.32),
        ("Working days", 0.12),
        ("Control level", 0.16),
        ("File No.", 0.12),
        ("Lot No.", 0.16),
        ("Runs", 0.12),
    ]
    table_w = right - left
    xs = [left]
    for _lab, frac in cols:
        xs.append(xs[-1] + frac * table_w)
    xs[-1] = right

    header_h, row_h = 18, 12.8
    usable = top - 66 - footer_top
    rows_per_page = int((usable - header_h) // row_h)
    n_pages = max(1, (len(rows) + rows_per_page - 1) // rows_per_page)

    dest.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(dest), pagesize=PAGE)
    c.setTitle("Mindray BC-5380 IQC File and Lot Schedule")
    c.setAuthor("Noble Diagnostic Centre")

    for p in range(n_pages):
        chunk = rows[p * rows_per_page : (p + 1) * rows_per_page]
        c.setFillColor(black)
        c.setFont(FONT_BOLD, 13)
        c.drawCentredString(w / 2, top - 14, "NOBLE DIAGNOSTIC CENTRE")
        c.setFont(FONT, 8)
        c.drawCentredString(
            w / 2,
            top - 28,
            "WZ-409C, Janak Park, Hari Nagar, New Delhi – 110064",
        )
        c.setFont(FONT_BOLD, 11)
        c.drawCentredString(
            w / 2,
            top - 46,
            "Mindray BC-5380  —  IQC File No. and Lot Schedule",
        )
        c.setFont(FONT, 8)
        c.drawCentredString(
            w / 2,
            top - 60,
            "Haematology  ·  15-day vial intervals  ·  01-11-2025 to 24-11-2026  ·  Equipment BC-5380",
        )

        table_top = top - 66
        y = table_top
        c.setFillColor(HEADER_FILL)
        c.rect(left, y - header_h, table_w, header_h, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont(FONT_BOLD, 8)
        headers = [lab for lab, _ in cols]
        for i, lab in enumerate(headers):
            c.drawCentredString((xs[i] + xs[i + 1]) / 2, y - 12, lab)
        y -= header_h

        prev_group = None
        zebra = False
        c.setStrokeColor(LINE)
        c.setLineWidth(0.4)
        for row in chunk:
            if row["group"] != prev_group:
                zebra = not zebra
                prev_group = row["group"]
            c.setFillColor(ZEBRA if zebra else white)
            c.rect(left, y - row_h, table_w, row_h, stroke=0, fill=1)
            c.setFillColor(black)
            c.setFont(FONT, 8)
            vals = [
                row["span"],
                row["ndays"],
                row["level"],
                row["fno"],
                row["lot"],
                row["runs"],
            ]
            for i, val in enumerate(vals):
                c.drawCentredString((xs[i] + xs[i + 1]) / 2, y - 9.0, val)
            y -= row_h

        body_bottom = y
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        c.rect(left, body_bottom, table_w, table_top - body_bottom, stroke=1, fill=0)
        c.line(left, table_top - header_h, right, table_top - header_h)
        for x in xs[1:-1]:
            c.line(x, body_bottom, x, table_top)

        c.setFont(FONT, 7)
        c.setFillColor(black)
        note_y = 14 + 64 + 5
        c.drawString(
            left,
            note_y,
            "Two levels each working day. Holidays with no IQC: 26-01-2026, 04-03-2026, 15-08-2026. File 69 (BC2611BH, High) not opened in this period.",
        )
        draw_footer(c, left, right, p + 1, n_pages)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        c.rect(left, 14, table_w, top - 14, stroke=1, fill=0)
        c.showPage()

    c.save()


def main() -> None:
    rows = build_rows()
    draw_pages(rows, OUT)
    print(f"wrote {OUT}")
    print(f"rows={len(rows)}")
    HEMAT_NEW.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT, HEMAT_NEW / OUT.name)
    print(f"copied {HEMAT_NEW / OUT.name}")
    for r in rows:
        if r["span"]:
            print(f"  {r['span']}  days={r['ndays']}")


if __name__ == "__main__":
    main()
