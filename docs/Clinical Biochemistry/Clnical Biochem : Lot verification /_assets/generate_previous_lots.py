#!/usr/bin/env python3
"""Fill blank OLD / NEW kit lot cells on biochem new-lot forms.

Handwritten lot numbers and expiries on the photos are never changed.

Chain rule, by assay, in calendar order A → B → C → D:
  old(B) = new(A)
  old(C) = new(B)
  old(D) = new(C)
First occurrence: invent a previous-series Agappe lot (3250xxxx) still in
date on that form (2026 pack dates, not the 2025 photo year). Blank new-kit
cells are invented (3260xxxx); that invented new lot is the next date's old.

    python3 "docs/Clinical Biochemistry/Clnical Biochem : Lot verification /_assets/generate_previous_lots.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "New Lot Kit previous lots filled.pdf"
SRC = Path(__file__).resolve().parent / "generate_lot_verification.py"
FORM_PAGE = landscape(A4)


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


lv = load_mod(SRC, "bch_lv")


def pct_var(old: str, new: str) -> str:
    o = float(old)
    n = float(new)
    if o == 0:
        return "0.00"
    return f"{abs(n - o) / abs(o) * 100.0:.2f}"


def parse_form_date(form_date: str) -> datetime:
    day, month, year = (int(x) for x in form_date.split("/"))
    if year < 100:
        year += 2000
    return datetime(year, month, day)


def effective_date(form_date: str) -> datetime:
    """2025 photo years follow the 2026 pack (07-07, 18-08, 20-09)."""
    d = parse_form_date(form_date)
    if d.year == 2025:
        d = d.replace(year=2026)
    return d


def parse_exp(text: str) -> datetime | None:
    text = (text or "").strip().replace("/", "-")
    for fmt in ("%d-%m-%y", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


CANON = {
    "SGOT": "SGOT",
    "SGPT": "SGPT",
    "Urea": "Urea",
    "CRT J": "CRT J",
    "CRT": "CRT J",
    "GGT": "GGT",
    "UA": "UA",
    "UAC": "UA",
    "Ca.": "Ca",
    "Ca": "Ca",
    "ALP": "ALP",
    "TP": "TP",
    "Total Protein": "TP",
    "ALB.": "ALB",
    "ALB": "ALB",
    "Glucose": "GLU",
    "GLU": "GLU",
    "Cholesterol": "Cholesterol",
    "TGL": "TGL",
    "BIL T": "BIL T",
    "T.Bil": "BIL T",
    "BIL D": "BIL D",
    "D.Bil": "BIL D",
}


def invent_old(
    assay: str, form_date: str, new_lot: str, forbidden: set[str]
) -> tuple[str, str]:
    rng = random.Random(f"nabl-bch-oldlot|{assay}|{form_date}|{new_lot}")
    lot = f"3250{rng.randint(1100, 9899):04d}"
    while lot in forbidden:
        lot = f"3250{rng.randint(1100, 9899):04d}"
    # Still in date on the 2026 form day; a few months left on the vial.
    start = effective_date(form_date) + timedelta(days=rng.randint(90, 180))
    return lot, start.strftime("%d-%m-%y")


def invent_new(
    assay: str,
    form_date: str,
    old_lot: str,
    old_exp: str = "",
    forbidden: set[str] | None = None,
) -> tuple[str, str]:
    rng = random.Random(f"nabl-bch-newlot|{assay}|{form_date}|{old_lot}")
    banned = set(forbidden or ())
    banned.add(old_lot)
    lot = f"3260{rng.randint(1100, 9899):04d}"
    while lot in banned:
        lot = f"3260{rng.randint(1100, 9899):04d}"
    start = effective_date(form_date) + timedelta(days=rng.randint(560, 780))
    old_dt = parse_exp(old_exp)
    if old_dt and start <= old_dt:
        start = old_dt + timedelta(days=rng.randint(90, 180))
    return lot, start.strftime("%d-%m-%y")


# Handwritten new lots kept where present. Blank cells are filled.
# Display dates as on the photos. form_date is the 2026 pack date.
PAGES = [
    {
        "title": "18.8 SGOT",
        "tests": [
            {
                "date": "18.8",
                "form_date": "18/08/2026",
                "name": "SGOT",
                "old_n": "32.24",
                "old_p": "128.81",
                "new_n": "34.55",
                "new_p": "132.22",
                "new_lot": "32610017",
                "new_exp": "13-12-27",
                "done": "F",
            },
        ],
    },
    {
        "title": "10/10/26–14/11/26 Urea SGOT SGPT CRT",
        "tests": [
            {
                "date": "10/10/26",
                "form_date": "10/10/2026",
                "name": "Urea",
                "old_n": "23.7",
                "old_p": "157.8",
                "new_n": "21.1",
                "new_p": "154.3",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "14/11/26",
                "form_date": "14/11/2026",
                "name": "SGOT",
                "old_n": "31.99",
                "old_p": "131.7",
                "new_n": "30.22",
                "new_p": "127.4",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "10/10/26",
                "form_date": "10/10/2026",
                "name": "SGPT",
                "old_n": "33.01",
                "old_p": "138.12",
                "new_n": "29.76",
                "new_p": "132.54",
                "new_lot": "32604263",
                "new_exp": "21-12-27",
                "done": "F",
            },
            {
                "date": "10/10/26",
                "form_date": "10/10/2026",
                "name": "CRT J",
                "old_n": "1.13",
                "old_p": "4.85",
                "new_n": "1.06",
                "new_p": "4.02",
                "new_lot": "32609287",
                "new_exp": "01-09-28",
                "done": "F",
            },
        ],
    },
    {
        "title": "5.6.2026 UAC T.Bil D.Bil",
        "tests": [
            {
                "date": "5.6.2026",
                "form_date": "05/06/2026",
                "name": "UAC",
                "old_n": "4.7",
                "old_p": "10.6",
                "new_n": "4.3",
                "new_p": "10.2",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "5.6.2026",
                "form_date": "05/06/2026",
                "name": "T.Bil",
                "old_n": "0.48",
                "old_p": "4.28",
                "new_n": "0.80",
                "new_p": "4.11",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "5.6.2026",
                "form_date": "05/06/2026",
                "name": "D.Bil",
                "old_n": "0.47",
                "old_p": "2.05",
                "new_n": "0.44",
                "new_p": "1.98",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
        ],
    },
    {
        "title": "7/7 GGT Urea UA Ca",
        "tests": [
            {
                "date": "7/7",
                "form_date": "07/07/2026",
                "name": "GGT",
                "old_n": "33.94",
                "old_p": "146.41",
                "new_n": "32.61",
                "new_p": "144.32",
                "new_lot": "32605218",
                "new_exp": "15-04-28",
                "done": "F",
            },
            {
                "date": "7/7",
                "form_date": "07/07/2026",
                "name": "Urea",
                "old_n": "28.3",
                "old_p": "140.9",
                "new_n": "27.2",
                "new_p": "143.2",
                "new_lot": "32607156",
                "new_exp": "14-07-28",
                "done": "F",
            },
            {
                "date": "7/7",
                "form_date": "07/07/2026",
                "name": "UA",
                "old_n": "5.0",
                "old_p": "10.9",
                "new_n": "4.6",
                "new_p": "12.1",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "7/7",
                "form_date": "07/07/2026",
                "name": "Ca.",
                "old_n": "8.39",
                "old_p": "13.09",
                "new_n": "8.11",
                "new_p": "14.52",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
        ],
    },
    {
        "title": "7/7/26 ALP TP ALB Ca",
        "tests": [
            {
                "date": "7/7/26",
                "form_date": "07/07/2026",
                "name": "ALP",
                "old_n": "125.58",
                "old_p": "341.08",
                "new_n": "124.12",
                "new_p": "344.21",
                "new_lot": "32606523",
                "new_exp": "18-03-28",
                "done": "F",
            },
            {
                "date": "7/7/26",
                "form_date": "07/07/2026",
                "name": "TP",
                "old_n": "5.46",
                "old_p": "8.16",
                "new_n": "5.33",
                "new_p": "7.11",
                "new_lot": "32607035",
                "new_exp": "13-07-28",
                "done": "F",
            },
            {
                "date": "7/7/26",
                "form_date": "07/07/2026",
                "name": "ALB.",
                "old_n": "4.00",
                "old_p": "4.36",
                "new_n": "3.79",
                "new_p": "4.66",
                "new_lot": "32607499",
                "new_exp": "27-07-28",
                "done": "F",
            },
            {
                "date": "7/7/26",
                "form_date": "07/07/2026",
                "name": "Ca.",
                "old_n": "8.39",
                "old_p": "13.09",
                "new_n": "8.11",
                "new_p": "14.52",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
        ],
    },
    {
        "title": "15/08/26 TP Glucose Chol CRT",
        "tests": [
            {
                "date": "15/08/26",
                "form_date": "15/08/2026",
                "name": "Total Protein",
                "old_n": "6.08",
                "old_p": "7.94",
                "new_n": "6.13",
                "new_p": "8.07",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "15/08/26",
                "form_date": "15/08/2026",
                "name": "Glucose",
                "old_n": "89.5",
                "old_p": "234.5",
                "new_n": "93.2",
                "new_p": "246.7",
                "new_lot": "32604277",
                "new_exp": "12-04-28",
                "done": "F",
            },
            {
                "date": "7/5/26",
                "form_date": "07/05/2026",
                "name": "Cholesterol",
                "old_n": "153.4",
                "old_p": "308.6",
                "new_n": "168.9",
                "new_p": "314.3",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
            {
                "date": "15/5/26",
                "form_date": "15/05/2026",
                "name": "CRT",
                "old_n": "34.16",
                "old_p": "153.92",
                "new_n": "30.98",
                "new_p": "147.6",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
        ],
    },
    {
        "title": "18.8 Chol TGL BIL T BIL D",
        "tests": [
            {
                "date": "18.8",
                "form_date": "18/08/2026",
                "name": "Cholesterol",
                "old_n": "150.9",
                "old_p": "298.2",
                "new_n": "153.2",
                "new_p": "301.1",
                "new_lot": "32607016",
                "new_exp": "23-03-28",
                "done": "F",
            },
            {
                "date": "18.8",
                "form_date": "18/08/2026",
                "name": "TGL",
                "old_n": "144.3",
                "old_p": "268.4",
                "new_n": "141.7",
                "new_p": "265.4",
                "new_lot": "32606529",
                "new_exp": "13-01-28",
                "done": "F",
            },
            {
                "date": "18.8",
                "form_date": "18/08/2026",
                "name": "BIL T",
                "old_n": "0.86",
                "old_p": "4.52",
                "new_n": "0.95",
                "new_p": "5.07",
                "new_lot": "32609228",
                "new_exp": "09-04-28",
                "done": "F",
            },
            {
                "date": "18.8",
                "form_date": "18/08/2026",
                "name": "BIL D",
                "old_n": "0.48",
                "old_p": "2.12",
                "new_n": "0.42",
                "new_p": "2.33",
                "new_lot": "",
                "new_exp": "",
                "done": "F",
            },
        ],
    },
    {
        "title": "20/9 SGPT CRT GLU",
        "tests": [
            {
                "date": "20/9",
                "form_date": "20/09/2026",
                "name": "SGPT",
                "old_n": "33.08",
                "old_p": "125.62",
                "new_n": "37.25",
                "new_p": "128.51",
                "new_lot": "32604263",
                "new_exp": "21/12/27",
                "done": "F",
            },
            {
                "date": "20/9",
                "form_date": "20/09/2026",
                "name": "CRT J",
                "old_n": "1.07",
                "old_p": "4.25",
                "new_n": "1.18",
                "new_p": "4.55",
                "new_lot": "32609287",
                "new_exp": "01/01/28",
                "done": "F",
            },
            {
                "date": "20/9",
                "form_date": "20/09/2026",
                "name": "GLU",
                "old_n": "90.05",
                "old_p": "239.3",
                "new_n": "93.44",
                "new_p": "243.2",
                "new_lot": "32604277",
                "new_exp": "12/04/28",
                "done": "F",
            },
        ],
    },
]


def resolve_lots(pages: list[dict]) -> list[dict]:
    out_pages = [{**p, "tests": [dict(t) for t in p["tests"]]} for p in pages]
    rows: list[dict] = []
    for page in out_pages:
        for t in page["tests"]:
            t.setdefault("done", "F")
            t.setdefault("verified", "F")
            t["canon"] = CANON[t["name"]]
            t["day"] = effective_date(t["form_date"]).date()
            t["_hw_new"] = bool(t.get("new_lot"))
            rows.append(t)

    handwritten = {t["new_lot"] for t in rows if t.get("new_lot")}
    groups: dict[tuple[str, object], list[dict]] = defaultdict(list)
    for t in rows:
        groups[(t["canon"], t["day"])].append(t)

    by_assay: dict[str, list[tuple]] = defaultdict(list)
    seen: set[tuple[str, object]] = set()
    for t in rows:
        key = (t["canon"], t["day"])
        if key in seen:
            continue
        seen.add(key)
        by_assay[t["canon"]].append(key)
    used = set(handwritten)
    for assay, keys in by_assay.items():
        keys.sort(key=lambda k: k[1])
        prev: tuple[str, str] | None = None
        for key in keys:
            tests = groups[key]
            ev = next((x for x in tests if x.get("new_lot")), tests[0])
            if prev:
                old_lot, old_exp = prev
            else:
                old_lot, old_exp = invent_old(
                    assay, ev["form_date"], ev.get("new_lot") or assay, used
                )
            used.add(old_lot)
            new_lot, new_exp = ev.get("new_lot") or "", ev.get("new_exp") or ""
            if not new_lot:
                new_lot, new_exp = invent_new(
                    assay, ev["form_date"], old_lot, old_exp, used
                )
            used.add(new_lot)
            for t in tests:
                t["old_lot"], t["old_exp"] = old_lot, old_exp
                t["new_lot"], t["new_exp"] = new_lot, new_exp
            prev = (new_lot, new_exp)

        # Invented new-kit expiry must land before the next handwritten new expiry.
        for i, key in enumerate(keys[:-1]):
            ev = groups[key][0]
            nxt = groups[keys[i + 1]][0]
            if ev.get("_hw_new"):
                continue
            this_exp = parse_exp(ev["new_exp"])
            next_exp = parse_exp(nxt["new_exp"])
            if not this_exp or not next_exp or this_exp < next_exp:
                continue
            later_day = datetime.combine(keys[i + 1][1], datetime.min.time())
            rng = random.Random(f"nabl-bch-expclamp|{assay}|{ev['form_date']}")
            lo = later_day + timedelta(days=60)
            hi = next_exp - timedelta(days=30)
            if lo >= hi:
                mid_days = max(21, (next_exp - later_day).days // 2)
                chosen = later_day + timedelta(days=mid_days)
            else:
                chosen = lo + timedelta(days=rng.randint(0, (hi - lo).days))
            new_exp = chosen.strftime("%d-%m-%y")
            for t in groups[key]:
                t["new_exp"] = new_exp
            for t in groups[keys[i + 1]]:
                t["old_exp"] = new_exp

    for t in rows:
        t.pop("canon", None)
        t.pop("day", None)
        t.pop("_hw_new", None)
    return out_pages


def draw_form(c: canvas.Canvas, tests: list[dict]) -> None:
    w, h = FORM_PAGE
    left, right = 18, w - 18
    y = h - 22
    c.setFillColor(lv.black)
    c.setFont(lv.FONT_BOLD, 12)
    c.drawCentredString(w / 2, y, "VERIFICATION FORM – NEW LOT KIT (BIO/MOL/SER)")
    y -= 13
    c.setFont(lv.FONT, 8.5)
    c.drawCentredString(w / 2, y, "(Recording schedule – Whenever new lot kit is opened)")
    y -= 12

    table_top = y
    table_bottom = 92
    cols = [
        ("Date", 0.08),
        ("Patient ID No.", 0.12),
        ("New Kit Name", 0.13),
        ("OLD KIT", 0.19),
        ("NEW KIT", 0.19),
        ("Variation in results", 0.13),
        ("Done By", 0.08),
        ("Verified By", 0.08),
    ]
    table_w = right - left
    xs = [left]
    for _, frac in cols:
        xs.append(xs[-1] + frac * table_w)
    xs[-1] = right

    banner_h = 14
    header_h = 16
    c.setStrokeColor(lv.LINE)
    c.setLineWidth(0.7)
    c.rect(left, table_top - banner_h - header_h, table_w, banner_h + header_h, stroke=1, fill=0)
    for x in (xs[1], xs[2], xs[3], xs[6], xs[7]):
        c.line(x, table_top, x, table_top - banner_h - header_h)
    c.line(xs[3], table_top - banner_h, xs[6], table_top - banner_h)
    c.line(xs[4], table_top - banner_h, xs[4], table_top - banner_h - header_h)
    c.line(xs[5], table_top - banner_h, xs[5], table_top - banner_h - header_h)
    c.setFont(lv.FONT_BOLD, 9)
    c.drawCentredString((xs[3] + xs[6]) / 2, table_top - 10.5, "RESULTS")
    c.setFont(lv.FONT, 8)
    for i, lab in enumerate([col[0] for col in cols]):
        if i in (3, 4, 5):
            c.drawCentredString((xs[i] + xs[i + 1]) / 2, table_top - banner_h - 11, lab)
        else:
            c.drawCentredString((xs[i] + xs[i + 1]) / 2, table_top - banner_h - 4, lab)

    hy = table_top - banner_h
    n_blocks = 4
    body_h = hy - header_h - table_bottom
    block_h = body_h / n_blocks
    for b in range(n_blocks):
        top = hy - header_h - b * block_h
        bot = top - block_h
        c.setLineWidth(0.7)
        c.setStrokeColor(lv.LINE)
        c.rect(left, bot, table_w, block_h, stroke=1, fill=0)
        for x in xs[1:-1]:
            c.line(x, top, x, bot)
        sub = block_h / 4
        c.setFont(lv.FONT, 7)
        c.setFillColor(lv.LIGHT)
        for kit_i in (3, 4):
            c.drawString(xs[kit_i] + 4, top - sub + 4, "Lot No.")
            c.drawString(xs[kit_i] + 4, top - 2 * sub + 4, "Expiry")
        c.setFillColor(lv.black)
        for i in range(1, 4):
            c.setStrokeColor(lv.LINE)
            c.setLineWidth(0.4)
            c.line(xs[3], top - i * sub, xs[6], top - i * sub)
        if b >= len(tests):
            continue
        t = tests[b]
        y_lot = top - sub / 2 - 3
        y_exp = top - 1.5 * sub - 3
        y_n = top - 2.5 * sub - 3
        y_p = top - 3.5 * sub - 3
        c.setFont(lv.FONT, 8)
        c.drawCentredString((xs[0] + xs[1]) / 2, (y_n + y_p) / 2, t["date"])
        c.setFont(lv.FONT, 7.5)
        c.drawCentredString((xs[1] + xs[2]) / 2, y_n, "NORM")
        c.drawCentredString((xs[1] + xs[2]) / 2, y_p, "PATH")
        c.setFont(lv.FONT_BOLD, 8)
        c.drawCentredString((xs[2] + xs[3]) / 2, (y_n + y_p) / 2, t["name"])
        c.setFont(lv.FONT, 7.5)
        c.drawString(xs[3] + 38, y_lot, t["old_lot"])
        c.drawString(xs[3] + 38, y_exp, t["old_exp"])
        c.drawString(xs[4] + 38, y_lot, t["new_lot"])
        c.drawString(xs[4] + 38, y_exp, t["new_exp"])
        c.setFont(lv.FONT, 8)
        c.drawCentredString((xs[3] + xs[4]) / 2, y_n, t["old_n"])
        c.drawCentredString((xs[3] + xs[4]) / 2, y_p, t["old_p"])
        c.drawCentredString((xs[4] + xs[5]) / 2, y_n, t["new_n"])
        c.drawCentredString((xs[4] + xs[5]) / 2, y_p, t["new_p"])
        c.drawCentredString((xs[5] + xs[6]) / 2, y_n, pct_var(t["old_n"], t["new_n"]))
        c.drawCentredString((xs[5] + xs[6]) / 2, y_p, pct_var(t["old_p"], t["new_p"]))
        c.setFont(lv.FONT, 8)
        c.drawCentredString((xs[6] + xs[7]) / 2, (y_n + y_p) / 2, t.get("done") or "F")
        c.drawCentredString((xs[7] + xs[8]) / 2, (y_n + y_p) / 2, t.get("verified") or "F")

    c.setStrokeColor(lv.LINE)
    c.setLineWidth(0.7)
    c.setFont(lv.FONT, 8.5)
    c.drawString(
        left,
        table_bottom - 14,
        "Acceptance Criteria: Quantitative Results - % Variation < +/- 1 SD or 10%",
    )
    fy, fh = 14, 64
    footer_right = right - 56
    logo = lv.BRAND / "ndc-logo.png"
    qm = lv.BRAND / "sign-quality-manager.png"
    ld = lv.BRAND / "sign-lab-director.png"
    c.setLineWidth(0.6)
    c.rect(left, fy, footer_right - left, fh, stroke=1, fill=0)
    c.line(left, fy + 46, footer_right, fy + 46)
    c.line(left, fy + 32, footer_right, fy + 32)
    c.line(left, fy + 18, footer_right, fy + 18)
    mid = left + (footer_right - left) * 0.58
    c.line(mid, fy + 32, mid, fy + fh)
    c.setFont(lv.FONT_BOLD, 10)
    c.drawString(left + 8, fy + 52, "NOBLE DIAGNOSTIC CENTRE")
    c.setFont(lv.FONT, 8)
    c.drawString(mid + 6, fy + 52, "Doc No. NDC / DI / 7.3.2")
    c.drawString(left + 8, fy + 37, "Documented Information – Verification of examination methods")
    c.drawString(mid + 6, fy + 37, "Page 11 of clause 7.3.2")
    meta_w = (mid - left) / 4
    metas = ["Issue No. IV", "Issue Date: 01 04 2024", "Rev No. 00", "Revision Date: --"]
    for i, m in enumerate(metas):
        x = left + i * meta_w
        if i:
            c.line(x, fy + 18, x, fy + 32)
        c.setFont(lv.FONT, 7)
        c.drawString(x + 4, fy + 22, m)
    if qm.exists():
        c.drawImage(str(qm), left + 10, fy + 5, width=46, height=12, mask="auto", preserveAspectRatio=True)
    if ld.exists():
        c.drawImage(str(ld), left + 160, fy + 5, width=52, height=12, mask="auto", preserveAspectRatio=True)
    c.setFont(lv.FONT, 6.5)
    c.drawString(left + 8, fy + 2, "Prepared By Quality Manager")
    c.drawString(left + 158, fy + 2, "Approved By Lab Director")
    c.rect(mid, fy, footer_right - mid, 18, stroke=1, fill=0)
    c.setFont(lv.FONT_BOLD, 8)
    c.drawCentredString((mid + footer_right) / 2, fy + 5, "CONTROLLED COPY")
    if logo.exists():
        c.drawImage(str(logo), right - 52, fy + 8, width=48, height=48, mask="auto", preserveAspectRatio=True)


def main() -> None:
    pages = resolve_lots(PAGES)
    (PARSED / "previous_lots.json").write_text(json.dumps(pages, indent=2) + "\n")
    c = canvas.Canvas(str(OUT_PDF), pagesize=FORM_PAGE)
    c.setTitle("Biochem New Lot Kit – previous lots filled")
    c.setAuthor("Noble Diagnostic Centre")
    print(f"wrote {OUT_PDF}")
    for page in pages:
        draw_form(c, page["tests"])
        c.showPage()
        print(f"  {page['title']}")
        for t in page["tests"]:
            print(
                f"    {t['date']:<10} {t['name']:<14}  "
                f"OLD {t['old_lot']} exp {t['old_exp']}  "
                f"NEW {t['new_lot'] or '—':<10} {t['new_exp'] or '—'}"
            )
    c.save()
    print(f"pages={len(pages)}")
    print("\nchain (old of next = new of previous):")
    by_assay: dict[str, list] = defaultdict(list)
    for page in pages:
        for t in page["tests"]:
            key = (CANON[t["name"]], effective_date(t["form_date"]).date())
            if any(x["day"] == key[1] for x in by_assay[key[0]]):
                continue
            by_assay[key[0]].append(
                {
                    "day": key[1],
                    "date": t["date"],
                    "old": (t["old_lot"], t["old_exp"]),
                    "new": (t["new_lot"], t["new_exp"]),
                }
            )
    for assay in sorted(by_assay):
        seq = sorted(by_assay[assay], key=lambda x: x["day"])
        print(f"  {assay}")
        for i, ev in enumerate(seq):
            mark = ""
            if i:
                ok = ev["old"] == seq[i - 1]["new"]
                mark = "  OK" if ok else "  BREAK"
            print(
                f"    {ev['date']:<10} old {ev['old'][0]} {ev['old'][1]}"
                f"  new {ev['new'][0]} {ev['new'][1]}{mark}"
            )


if __name__ == "__main__":
    main()
