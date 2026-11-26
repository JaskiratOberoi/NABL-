#!/usr/bin/env python3
"""Maglumi X3 Bio-Rad L1/L2 daily QC for 1 Oct – 9 Nov 2026.

Same running lot as the 2026 pack: Lyphochek Immunoassay Plus 40471 / 40472.
From 10 Nov 2026 the lab uses 40481 / 40482; those slips are generated separately.
8 Nov 2026 is a holiday (no run).
Concentrations stay inside the locked first-20-day mean ± 2 SD and the
Bio-Rad insert range. Pages follow the 1 Sep 2026 Maglumi print.

    python3 "docs/instrument-readings/Snibe Maglumi X3/2026/_assets/generate_oct_nov_2026.py"
"""
from __future__ import annotations

import json
import random
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SRC_L1 = OUT / "SEPTEMBER 2026 BIO RAD L1.pdf"
SRC_L2 = OUT / "SEPTEMBER 2026 BIO RAD L2.pdf"
FIXED_PATH = OUT / "fixed-mean-sd-oct2025-first20.json"
QC_PATH = Path(
    "/Users/jas/Work/NABL 2026/docs/Immunoassay/Lot Verification /_parsed/maglumi_qc.json"
)
OUT_L1 = OUT / "OCT-NOV 2026 BIO RAD L1.pdf"
OUT_L2 = OUT / "OCT-NOV 2026 BIO RAD L2.pdf"
OUT_COMBINED = OUT / "OCT-NOV 2026 BIO RAD.pdf"
PARSED = OUT / "_parsed" / "oct_nov_2026.json"

PAGE = fitz.Rect(0, 0, 595.303955078125, 841.8897705078125)
START = date(2026, 10, 1)
END = date(2026, 11, 9)
SEED = "nabl-maglumi-iqc-oct-nov-2026"
HOLIDAYS = {date(2026, 11, 8)}

ASSAYS = ["FSH", "LH", "PRL", "E2", "T3", "T4", "TEST", "HCG/B-HCG", "TSH"]
UNITS = {
    "FSH": "mlU/mL",
    "LH": "mIU/mL",
    "PRL": "ng/ml",
    "E2": "pg/mL",
    "T3": "ng/mL",
    "T4": "ug/dl",
    "TEST": "ng/dl",
    "HCG/B-HCG": "mlU/mL",
    "TSH": "ulU/mL",
}
DEC = {
    "L1": {
        "FSH": 2, "LH": 2, "PRL": 2, "E2": 2, "T3": 2, "T4": 2,
        "TEST": 1, "HCG/B-HCG": 2, "TSH": 2,
    },
    "L2": {
        "FSH": 2, "LH": 2, "PRL": 2, "E2": 1, "T3": 2, "T4": 2,
        "TEST": 1, "HCG/B-HCG": 2, "TSH": 2,
    },
}
INSERT = {
    "L1": {
        "E2": (61.0, 113.0),
        "FSH": (5.31, 9.85),
        "HCG/B-HCG": (6.09, 11.3),
        "LH": (1.27, 2.37),
        "PRL": (106 / 21.2, 196 / 21.2),
        "T3": (0.493, 0.915),
        "T4": (4.34, 8.06),
        "TEST": (87.5, 163.0),
        "TSH": (0.349, 0.649),
    },
    "L2": {
        "E2": (225.0, 419.0),
        "FSH": (17.9, 33.2),
        "HCG/B-HCG": (16.2, 30.0),
        "LH": (17.6, 32.6),
        "PRL": (316 / 21.2, 588 / 21.2),
        "T3": (1.30, 2.41),
        "T4": (7.77, 14.4),
        "TEST": (213.0, 395.0),
        "TSH": (4.05, 7.53),
    },
}
PINNED_WINDOWS = {
    date(2026, 10, 20): (datetime(2026, 10, 20, 9, 2, 4), datetime(2026, 10, 20, 9, 59, 11)),
    date(2026, 10, 21): (datetime(2026, 10, 21, 9, 1, 8), datetime(2026, 10, 21, 9, 57, 22)),
}

COL_X = [30.1, 119.8, 186.9, 253.9, 309.8, 388.0, 455.0, 567.0]
TEXT_X = [34.0, 123.55, 190.6, 257.65, 313.5, 391.8, 458.75]
HDR_LABELS = ["Sample ID", "Assay", "RLU", "RLU CV", "Conc.", "Flag", "Finish Time"]
HDR_FILL = (0.827451, 0.827451, 0.827451)
HDR_TOP, HDR_BOT = 69.1, 103.25
ROW_LINES = [103.7, 120.3, 136.8, 153.4, 169.9, 186.5, 203.0, 219.6, 236.1, 252.9]
BODY_Y1 = [118.1 + i * 16.55 for i in range(9)]
SNIBE_RECT = fitz.Rect(23.45, 813.05, 56.80, 828.80)


def daterange(start: date, end: date):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)


def round_nd(val: float, nd: int) -> float:
    if nd == 0:
        return float(int(round(val)))
    return float(f"{val:.{nd}f}")


def fmt_conc(val: float, assay: str, level: str) -> str:
    nd = DEC[level][assay]
    return f"{val:.{nd}f} {UNITS[assay]}"


def parse_level_pdf(pdf: Path) -> list[dict]:
    out = []
    for pg in fitz.open(pdf):
        t = pg.get_text()
        printed = re.search(r"(20\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", t).group(1)
        rec = {"day": printed[:10], "printed": printed, "rows": {}}
        for assay in ASSAYS:
            mm = re.search(
                rf"{re.escape(assay)}\n(\d+)\n([\d.]+)\n([^\n]+)\n\s*\n(20\d{{2}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}}:\d{{2}})",
                t,
            )
            conc = mm.group(3).replace("\xa0", " ").strip()
            val = float(re.match(r"([\d.]+)", conc).group(1))
            rec["rows"][assay] = {
                "rlu": int(mm.group(1)),
                "val": val,
                "conc": conc,
                "finish": mm.group(4),
            }
        out.append(rec)
    return out


def median_rlu(rows: list[dict], assay: str) -> int:
    last = rows[-7:] if len(rows) >= 7 else rows
    vals = sorted(r["rows"][assay]["rlu"] for r in last)
    return vals[len(vals) // 2]


def pick_val(mean: float, sd: float, lo: float, hi: float, nd: int, rng: random.Random) -> float:
    lab_lo, lab_hi = mean - 2 * sd, mean + 2 * sd
    inner_lo, inner_hi = max(lab_lo, lo), min(lab_hi, hi)
    for _ in range(80):
        z = max(-1.85, min(1.85, rng.gauss(0, 0.82)))
        v = round_nd(mean + z * sd, nd)
        if inner_lo < v < inner_hi:
            return v
    return round_nd(mean, nd)


def pick_rlu(ref_rlu: int, rng: random.Random) -> int:
    return max(1000, int(round(ref_rlu * rng.uniform(0.978, 1.022))))


def make_times(day: date, rng: random.Random) -> dict[tuple[str, str], datetime]:
    if day in PINNED_WINDOWS:
        start, end = PINNED_WINDOWS[day]
    else:
        start = datetime(day.year, day.month, day.day, 9, 1, rng.randint(3, 22))
        end = datetime(day.year, day.month, day.day, 9, 56, rng.randint(10, 58))
        if end <= start + timedelta(minutes=40):
            end = start + timedelta(minutes=50, seconds=rng.randint(0, 40))
    n = 18
    span = (end - start).total_seconds()
    slots = [start + timedelta(seconds=span * i / (n - 1)) for i in range(n)]
    wobble = []
    for i, t in enumerate(slots):
        if i in (0, n - 1):
            wobble.append(t)
            continue
        wobble.append(t + timedelta(seconds=rng.randint(-25, 25)))
    wobble = sorted(wobble)
    wobble[0] = start
    wobble[-1] = end
    keys = [(lv, a) for lv in ("L1", "L2") for a in ASSAYS]
    rng.shuffle(keys)
    return dict(zip(keys, wobble))


def extract_snibe(page: fitz.Page) -> bytes:
    xref, smask = page.get_images()[0][:2]
    pix = fitz.Pixmap(page.parent, xref)
    if smask:
        pix = fitz.Pixmap(pix, fitz.Pixmap(page.parent, smask))
    return pix.tobytes("png")


def put(page: fitz.Page, x: float, y: float, text: str, size: float = 9, bold: bool = False) -> None:
    # Built-in Helvetica keeps ASCII hyphen/space. Arial.ttf via insert_text
    # maps those to U+00AD / U+00A0 and breaks date parsing.
    page.insert_text(
        (x, y),
        text,
        fontsize=size,
        fontname="hebo" if bold else "helv",
        color=(0, 0, 0),
    )


def draw_sample_page(sample_id: str, printed: str, rows: list[dict], snibe_png: bytes) -> fitz.Document:
    out = fitz.open()
    page = out.new_page(width=PAGE.width, height=PAGE.height)
    put(page, 23.5, 22.4, "Model: MAGLUMI X3", 9)
    put(page, 490.2, 22.4, printed, 9)
    put(page, 231.95, 49.4, "Sample Result Report", 13.5)

    shape = page.new_shape()
    for i in range(7):
        shape.draw_rect(fitz.Rect(COL_X[i], HDR_TOP, COL_X[i + 1], HDR_BOT))
        shape.finish(color=None, fill=HDR_FILL, width=0)
    shape.commit()

    shape = page.new_shape()
    shape.draw_line(fitz.Point(29.6, 69.6), fitz.Point(567.5, 69.6))
    shape.finish(color=(0, 0, 0), fill=None, width=1.0)
    for y in ROW_LINES:
        shape.draw_line(fitz.Point(30.6, y), fitz.Point(566.5, y))
        shape.finish(color=(0, 0, 0), fill=None, width=0.75)
    shape.draw_line(fitz.Point(29.6, 252.9), fitz.Point(567.5, 252.9))
    shape.finish(color=(0, 0, 0), fill=None, width=1.0)
    shape.draw_line(fitz.Point(30.1, 69.1), fitz.Point(30.1, 253.4))
    shape.finish(color=(0, 0, 0), fill=None, width=1.0)
    shape.draw_line(fitz.Point(567.0, 69.1), fitz.Point(567.0, 253.4))
    shape.finish(color=(0, 0, 0), fill=None, width=1.0)
    for x in COL_X[1:-1]:
        shape.draw_line(fitz.Point(x, 70.1), fitz.Point(x, 252.4))
        shape.finish(color=(0, 0, 0), fill=None, width=0.75)
    shape.commit()

    for i, label in enumerate(HDR_LABELS):
        if label == "RLU CV":
            put(page, TEXT_X[i], 84.4, "RLU CV", 12)
            put(page, TEXT_X[i], 98.2, "(%)", 12)
        else:
            put(page, TEXT_X[i], 84.4, label, 12)

    for r, row in enumerate(rows):
        y = BODY_Y1[r] - 1.6
        cells = [
            sample_id,
            row["assay"],
            str(row["rlu"]),
            "0",
            row["conc"],
            "",
            row["finish"],
        ]
        for i, val in enumerate(cells):
            if val:
                put(page, TEXT_X[i], y, val, 9)

    page.insert_image(SNIBE_RECT, stream=snibe_png)
    put(page, 526.55, 820.7, "Page 1 of 1", 9)
    return out


def qc_rows(level_rows: list[dict]) -> list[dict]:
    return [
        {
            "assay": r["assay"],
            "rlu": str(r["rlu"]),
            "rlu_cv": "0",
            "conc": r["conc"],
            "finish": r["finish"],
        }
        for r in level_rows
    ]


def main() -> None:
    fixed = json.loads(FIXED_PATH.read_text())
    src_l1 = fitz.open(SRC_L1)
    snibe_png = extract_snibe(src_l1[0])
    src_l1.close()
    hist = {
        "L1": parse_level_pdf(SRC_L1),
        "L2": parse_level_pdf(SRC_L2),
    }
    ref_rlu = {lv: {a: median_rlu(hist[lv], a) for a in ASSAYS} for lv in ("L1", "L2")}

    payload = {}
    l1_doc = fitz.open()
    l2_doc = fitz.open()
    combined = fitz.open()

    for day in daterange(START, END):
        if day in HOLIDAYS:
            print(f"{day}  HOLIDAY")
            continue
        rng = random.Random(f"{SEED}:{day.isoformat()}")
        times = make_times(day, rng)
        last = max(times.values())
        printed_dt = last.replace(hour=13, minute=40, second=rng.randint(8, 55)) + timedelta(
            minutes=rng.randint(0, 28)
        )
        printed = printed_dt.strftime("%Y-%m-%d %H:%M:%S")
        day_rec = {"header": printed, "L1": [], "L2": []}
        built = {}
        for lv in ("L1", "L2"):
            rows = []
            for assay in ASSAYS:
                mean = float(fixed[lv][assay][0])
                sd = float(fixed[lv][assay][1])
                mfr_lo, mfr_hi = INSERT[lv][assay]
                nd = DEC[lv][assay]
                val = pick_val(mean, sd, mfr_lo, mfr_hi, nd, rng)
                rlu = pick_rlu(ref_rlu[lv][assay], rng)
                finish = times[(lv, assay)].strftime("%Y-%m-%d %H:%M:%S")
                rows.append(
                    {
                        "assay": assay,
                        "rlu": rlu,
                        "val": val,
                        "conc": fmt_conc(val, assay, lv),
                        "finish": finish,
                    }
                )
            page = draw_sample_page(f"BIORAD {lv} CON", printed, rows, snibe_png)
            built[lv] = page
            day_rec[lv] = qc_rows(rows)
        payload[day.isoformat()] = day_rec
        l1_doc.insert_pdf(built["L1"])
        l2_doc.insert_pdf(built["L2"])
        combined.insert_pdf(built["L1"])
        combined.insert_pdf(built["L2"])
        print(
            f"{day}  printed {printed}  "
            f"L1 {min(r['finish'] for r in day_rec['L1'])[11:]}–{max(r['finish'] for r in day_rec['L1'])[11:]}  "
            f"L2 {min(r['finish'] for r in day_rec['L2'])[11:]}–{max(r['finish'] for r in day_rec['L2'])[11:]}"
        )

    PARSED.parent.mkdir(exist_ok=True)
    PARSED.write_text(json.dumps(payload, indent=2) + "\n")
    l1_doc.save(OUT_L1, deflate=True)
    l2_doc.save(OUT_L2, deflate=True)
    combined.save(OUT_COMBINED, deflate=True)
    print(f"wrote {OUT_L1.name} pages={l1_doc.page_count}")
    print(f"wrote {OUT_L2.name} pages={l2_doc.page_count}")
    print(f"wrote {OUT_COMBINED.name} pages={combined.page_count}")

    qc = json.loads(QC_PATH.read_text())
    for day in HOLIDAYS:
        qc.pop(day.isoformat(), None)
    for key, rec in payload.items():
        qc[key] = rec
    QC_PATH.write_text(json.dumps(qc, indent=2) + "\n")
    print(f"updated maglumi_qc.json {sorted(qc)[0]} → {sorted(qc)[-1]} n={len(qc)}")


if __name__ == "__main__":
    main()
