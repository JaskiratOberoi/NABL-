#!/usr/bin/env python3
"""Daily Prolyte Sample Report slips, 1 Nov 2025 – 15 Nov 2026.

Two-level serum IQC (PID 0001 NORM, PID 0002 PATH) in the analyser's own
24-column thermal layout. Patient reference intervals and flag pattern
match the Aug 2024 photographed slips. Concentrations stay inside the
Qualicheck lot 52312044 Direct I.S.E. (I-SMART) insert ranges.

    python3 "docs/instrument-readings/Prolyte/_assets/generate_iqc.py"
"""
from __future__ import annotations

import calendar
import json
import math
import random
from datetime import date, datetime, timedelta
from io import BytesIO
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import Color
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ASSETS = Path(__file__).resolve().parent
OUT = ASSETS.parent / "2026"
PARSED = ASSETS.parent / "_parsed" / "iqc.json"
SEED = "nabl-prolyte-iqc-nov2025-nov2026"
START, END = date(2025, 11, 1), date(2026, 11, 30)

# Closed days used by Maglumi / Mindray LJ. Source slips are still printed
# (same as Maglumi BIO RAD and TMS NORM PATH daily pages).
HOLIDAYS = [
    "2026-01-26",
    "2026-03-04",
    "2026-08-15",
    "2026-11-08",
]

# Printed patient intervals on the slip (not the QC insert).
REF = {
    "K": (3.50, 5.50),
    "Na": (135.0, 145.0),
    "Cl": (98.0, 106.0),
}

# Qualicheck 52312044 Direct I.S.E. / I-SMART insert.
INSERT = {
    "0001": {"K": (3.60, 5.40), "Na": (97.0, 133.0), "Cl": (84.30, 116.30)},
    "0002": {"K": (5.40, 8.00), "Na": (143.7, 183.7), "Cl": (99.2, 139.2)},
}

# Means from the three Aug 2024 slips, nudged onto the Qualicheck Direct
# ISE targets where they already agreed (PATH Na).
MEAN = {
    "0001": {"K": 4.31, "Na": 113.1, "Cl": 92.7},
    "0002": {"K": 7.05, "Na": 163.5, "Cl": 123.0},
}
SD = {
    "0001": {"K": 0.055, "Na": 1.05, "Cl": 0.85},
    "0002": {"K": 0.16, "Na": 3.2, "Cl": 2.8},
}
DEC = {"K": 2, "Na": 1, "Cl": 1}

# Keep the photographed flag pattern: L1 K in, Na/Cl low; L2 all high.
FLAG_BOX = {
    "0001": {"K": (3.55, 5.45), "Na": (97.5, 125.0), "Cl": (85.0, 97.4)},
    "0002": {"K": (5.55, 7.90), "Na": (148.0, 180.0), "Cl": (110.0, 136.0)},
}

# Photocopy of thermal slips on A4, matched to the lab's filed copy.
PAGE = Color(0.955, 0.955, 0.952)
PAPER = Color(0.985, 0.985, 0.982)
SHADOW = Color(0.88, 0.88, 0.878)
EDGE = Color(0.74, 0.74, 0.735)
INK = Color(0.22, 0.22, 0.22)
SPECK = Color(0.62, 0.62, 0.62)

SLIP_W = 56 * mm
PAD = 3.8 * mm
HEAD = 12 * mm
TAIL = 10 * mm
COLS = 24
OUTER = 12 * mm
SIZE = 8.4
LEAD = 11.0
ROW_STRIDE = 12
GAP_STRIDE = 6

# 5x7 thermal glyphs, bit 4 = leftmost column.
def _g(*rows: str) -> tuple[int, ...]:
    return tuple(int(r.replace("#", "1").replace(".", "0"), 2) for r in rows)


GLYPHS: dict[str, tuple[int, ...]] = {
    " ": _g(".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "0": _g(".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": _g("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": _g(".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": _g(".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": _g("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": _g("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": _g(".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": _g("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": _g(".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": _g(".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "A": _g(".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": _g("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": _g(".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": _g("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": _g("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": _g("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": _g(".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": _g("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": _g(".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "K": _g("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": _g("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": _g("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": _g("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": _g(".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": _g("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "R": _g("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": _g(".###.", "#...#", "#....", ".###.", "....#", "#...#", ".###."),
    "T": _g("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Y": _g("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "a": _g(".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "e": _g(".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": _g("..##.", ".#...", ".#...", "###..", ".#...", ".#...", ".#..."),
    "i": _g(".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "l": _g(".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": _g(".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": _g(".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": _g(".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": _g(".....", ".....", "####.", "#...#", "####.", "#....", "#...."),
    "r": _g(".....", ".....", "#.##.", "##...", "#....", "#....", "#...."),
    "t": _g(".#...", ".#...", "###..", ".#...", ".#...", ".#..#", "..##."),
    "u": _g(".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "y": _g(".....", ".....", "#...#", "#...#", ".####", "....#", ".###."),
    ":": _g(".....", "..#..", ".....", ".....", "..#..", ".....", "....."),
    ".": _g(".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    "-": _g(".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": _g("....#", "...#.", "..#..", ".#...", "#....", ".....", "....."),
    "(": _g("..#..", ".#...", "#....", "#....", "#....", ".#...", "..#.."),
    ")": _g("..#..", "...#.", "....#", "....#", "....#", "...#.", "..#.."),
}
ARROW_U = _g("..#..", ".###.", "#.#.#", "..#..", "..#..", ".....", ".....")
ARROW_D = _g(".....", ".....", "..#..", "..#..", "#.#.#", ".###.", "..#..")


def daterange(start: date, end: date):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)


def round_nd(val: float, nd: int) -> float:
    return float(f"{val:.{nd}f}")


def fmt(val: float, assay: str) -> str:
    return f"{val:.{DEC[assay]}f}"


def flag_of(val: float, assay: str) -> str | None:
    lo, hi = REF[assay]
    if val < lo:
        return "d"
    if val > hi:
        return "u"
    return None


def pick(mean: float, sd: float, lo: float, hi: float, nd: int, rng: random.Random, z_prev: float) -> tuple[float, float]:
    inner_lo, inner_hi = lo, hi
    for _ in range(80):
        z = 0.32 * z_prev + rng.gauss(0, 0.78)
        z = max(-1.85, min(1.85, z))
        v = round_nd(mean + z * sd, nd)
        if inner_lo < v < inner_hi:
            return v, z
    return round_nd((inner_lo + inner_hi) / 2, nd), 0.0


def info_token(seq: int) -> str:
    return f"{seq % 90 + 10:02d}"


def build_lines(day: date, hh: int, mm: int, ss: int, info: str, pid: str, k: str, na: str, cl: str, flags: tuple):
    fk, fna, fcl = flags
    ds = day.strftime("%d-%m-%y")
    return [
        ("c", "Sample Report"),
        ("gap", None),
        ("l", f"Time:   {ds}  {hh:02d}:{mm:02d}:"),
        ("l", f"{ss:02d}"),
        ("l", f"Info:   1 1 0 0 1 {info}"),
        ("l", "Type:   Serum"),
        ("gap", None),
        ("l", f"PID  {pid} mmol/L   Norma"),
        ("l", "l"),
        ("l", f"    K:  {k}   (3.50--5"),
        ("a", (".50)", fk)),
        ("l", f"   Na:  {na}   (135.0--"),
        ("a", ("145.0)", fna)),
        ("l", f"   Cl:  {cl}   (98.0--1"),
        ("a", ("06.0)", fcl)),
    ]


def _blit_glyph(
    px: list[list[int]],
    gx: int,
    gy: int,
    glyph: tuple[int, ...],
    ink: int,
    paper: int,
    drop: float,
    rng: random.Random,
    skip_row: int = -1,
) -> None:
    h, w = len(px), len(px[0])
    for r, bits in enumerate(glyph):
        if r == skip_row:
            continue
        for c in range(5):
            if not (bits & (1 << (4 - c))):
                continue
            if rng.random() < drop:
                continue
            yy, xx = gy + r, gx + c
            if 0 <= yy < h and 0 <= xx < w:
                px[yy][xx] = max(0, min(255, ink + rng.randint(-12, 8)))


def _line_text(kind: str, val) -> tuple[str, bool, str | None]:
    if kind == "c":
        return val, True, None
    if kind == "a":
        text, fl = val
        return text, False, fl
    return val, False, None


def _render_thermal(lines: list, ink: Color, rng: random.Random) -> Image.Image:
    n_line = sum(1 for k, _ in lines if k != "gap")
    n_gap = sum(1 for k, _ in lines if k == "gap")
    rows = n_line * ROW_STRIDE + n_gap * GAP_STRIDE
    cols = COLS * 6
    paper = int(PAPER.red * 255)
    ink_v = int(ink.red * 255)
    px = [[paper] * cols for _ in range(max(rows, 8))]

    slots: list[tuple[int, int, str]] = []
    y = 0
    for kind, val in lines:
        if kind == "gap":
            y += GAP_STRIDE
            continue
        text, center, _ = _line_text(kind, val)
        s = text[:COLS].center(COLS) if center else text[:COLS].ljust(COLS)
        for i, ch in enumerate(s):
            if ch != " ":
                slots.append((y, i, ch))
        y += ROW_STRIDE

    letters = [(y, i, ch) for y, i, ch in slots if not (ch.isdigit() or ch in ".:")]
    n_break = rng.randint(5, 11) if letters else 0
    broken = set(rng.sample(letters, min(n_break, len(letters)))) if letters else set()

    y = 0
    for kind, val in lines:
        if kind == "gap":
            y += GAP_STRIDE
            continue
        text, center, arrow = _line_text(kind, val)
        s = text[:COLS].center(COLS) if center else text[:COLS].ljust(COLS)
        for i, ch in enumerate(s):
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            if (y, i, ch) in broken:
                drop = rng.uniform(0.22, 0.48)
                skip = rng.randrange(7) if rng.random() < 0.45 else -1
            else:
                drop = rng.uniform(0.0, 0.03)
                skip = -1
            _blit_glyph(px, i * 6, y, glyph, ink_v, paper, drop, rng, skip)
        if arrow:
            g = ARROW_U if arrow == "u" else ARROW_D
            _blit_glyph(px, min(len(text.rstrip()) * 6 + 1, cols - 5), y, g, ink_v, paper, rng.uniform(0.0, 0.04), rng)
        y += ROW_STRIDE

    img = Image.new("L", (cols, len(px)), paper)
    img.putdata([v for row in px for v in row])
    img = img.resize((cols * 4, len(px) * 4), Image.NEAREST)
    pix = img.load()
    w, h = img.size
    for _ in range(rng.randint(4, 10)):
        x = rng.randrange(w)
        y0 = rng.randrange(h)
        bw, bh = rng.randint(2, 4), rng.randint(2, 3)
        for yy in range(y0, min(h, y0 + bh)):
            for xx in range(x, min(w, x + bw)):
                pix[xx, yy] = paper
    return img


def photocopy_specks(c, W: float, H: float, rng: random.Random) -> None:
    c.setFillColor(SPECK)
    for _ in range(rng.randint(6, 14)):
        x = rng.uniform(10 * mm, W - 10 * mm)
        y = rng.uniform(12 * mm, H - 12 * mm)
        r = rng.uniform(0.18, 0.85)
        c.circle(x, y, r, fill=1, stroke=0)


def photocopy_scratches(c, W: float, H: float, rng: random.Random) -> None:
    """Faint copier-glass hairs and scuffs, drawn over the slips."""
    for _ in range(rng.randint(4, 8)):
        x1 = rng.uniform(8 * mm, W - 8 * mm)
        y1 = rng.uniform(10 * mm, H - 10 * mm)
        length = rng.uniform(10 * mm, 48 * mm)
        ang = rng.uniform(0, math.tau)
        gray = rng.uniform(0.78, 0.90)
        c.setStrokeColor(Color(gray, gray, gray))
        c.setLineWidth(rng.uniform(0.14, 0.38))
        c.line(x1, y1, x1 + length * math.cos(ang), y1 + length * math.sin(ang))
    for _ in range(rng.randint(5, 11)):
        x1 = rng.uniform(12 * mm, W - 12 * mm)
        y1 = rng.uniform(14 * mm, H - 14 * mm)
        length = rng.uniform(2.5 * mm, 12 * mm)
        ang = rng.uniform(0, math.tau)
        gray = rng.uniform(0.80, 0.92)
        c.setStrokeColor(Color(gray, gray, gray))
        c.setLineWidth(rng.uniform(0.10, 0.26))
        c.line(x1, y1, x1 + length * math.cos(ang), y1 + length * math.sin(ang))
    if rng.random() < 0.55:
        x = rng.uniform(18 * mm, W - 18 * mm)
        gray = rng.uniform(0.86, 0.93)
        c.setStrokeColor(Color(gray, gray, gray))
        c.setLineWidth(rng.uniform(0.18, 0.40))
        c.line(x, rng.uniform(H * 0.55, H * 0.92), x + rng.uniform(-3, 3), rng.uniform(H * 0.08, H * 0.28))


def slip_height(line_count: int, gap_count: int) -> float:
    return PAD * 2 + SIZE + LEAD * (line_count - 1) + LEAD * 0.55 * gap_count


def draw_slip(c, x0, top, reports, dx: float, dy: float, angle: float, ink: Color, rng: random.Random):
    lines = []
    for i, r in enumerate(reports):
        if i:
            lines += [("gap", None)] * 5
        lines += r
    n_line = sum(1 for k, _ in lines if k != "gap")
    n_gap = sum(1 for k, _ in lines if k == "gap")
    text_h = slip_height(n_line, n_gap)
    height = HEAD + text_h + TAIL
    bmp = _render_thermal(lines, ink, rng)
    buf = BytesIO()
    bmp.save(buf, format="PNG")
    buf.seek(0)

    c.saveState()
    c.translate(x0 + SLIP_W / 2 + dx, top - dy)
    c.rotate(angle)
    c.translate(-SLIP_W / 2, 0)
    c.setFillColor(SHADOW)
    c.setStrokeColor(SHADOW)
    c.roundRect(1.1, -height - 1.3, SLIP_W, height, 0.6, fill=1, stroke=0)
    c.setFillColor(PAPER)
    c.setStrokeColor(EDGE)
    c.setLineWidth(0.35)
    c.roundRect(0, -height, SLIP_W, height, 0.7, fill=1, stroke=1)
    c.drawImage(
        ImageReader(buf),
        PAD,
        -HEAD - text_h,
        width=SLIP_W - 2 * PAD,
        height=text_h,
        preserveAspectRatio=False,
        mask="auto",
    )
    c.restoreState()
    return height


def month_span(year: int, month: int) -> tuple[date, date]:
    last = calendar.monthrange(year, month)[1]
    lo = max(START, date(year, month, 1))
    hi = min(END, date(year, month, last))
    return lo, hi


def generate_days() -> list[dict]:
    days = list(daterange(START, END))
    rng = random.Random(SEED)
    z = {pid: {a: 0.0 for a in MEAN[pid]} for pid in MEAN}
    seq = 47
    out = []
    for day in days:
        rec = {"date": day.isoformat(), "holiday": day.isoformat() in HOLIDAYS, "runs": []}
        l1_h = rng.randint(8, 8)
        l1_m = rng.randint(0, 11)
        l1_s = rng.randint(4, 52)
        start = datetime(day.year, day.month, day.day, l1_h, l1_m, l1_s)
        gap = timedelta(seconds=rng.randint(56, 78))
        t2 = start + gap
        times = [start, t2]
        for pid, t in zip(("0001", "0002"), times):
            vals = {}
            flags = {}
            for assay in ("K", "Na", "Cl"):
                lo = max(INSERT[pid][assay][0], FLAG_BOX[pid][assay][0])
                hi = min(INSERT[pid][assay][1], FLAG_BOX[pid][assay][1])
                v, z[pid][assay] = pick(
                    MEAN[pid][assay], SD[pid][assay], lo, hi, DEC[assay], rng, z[pid][assay]
                )
                vals[assay] = v
                flags[assay] = flag_of(v, assay)
            info = info_token(seq)
            seq += 1
            rec["runs"].append(
                {
                    "pid": pid,
                    "time": t.strftime("%H:%M:%S"),
                    "info": f"1 1 0 0 1 {info}",
                    "K": vals["K"],
                    "Na": vals["Na"],
                    "Cl": vals["Cl"],
                    "flags": flags,
                }
            )
        out.append(rec)
    return out


def report_from_run(day: date, run: dict):
    hh, mm, ss = (int(x) for x in run["time"].split(":"))
    info = run["info"].split()[-1]
    return build_lines(
        day,
        hh,
        mm,
        ss,
        info,
        run["pid"],
        fmt(run["K"], "K"),
        fmt(run["Na"], "Na"),
        fmt(run["Cl"], "Cl"),
        (run["flags"]["K"], run["flags"]["Na"], run["flags"]["Cl"]),
    )


def draw_month_pdf(path: Path, records: list[dict], title: str) -> int:
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle(title)
    W, H = A4
    gap = max(7.5 * mm, (W - 2 * OUTER - 3 * SLIP_W) / 2)
    pages = 0
    i = 0
    while i < len(records):
        pages += 1
        c.setFillColor(PAGE)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        page_rng = random.Random(f"{SEED}:page:{title}:{pages}")
        photocopy_specks(c, W, H, page_rng)
        top = H - 28 * mm
        batch = records[i : i + 3]
        y_bias = [page_rng.uniform(0, 18 * mm) for _ in batch]
        if y_bias and max(y_bias) - min(y_bias) < 9 * mm:
            y_bias[page_rng.randrange(len(y_bias))] += page_rng.uniform(10 * mm, 16 * mm)
        tilt = [page_rng.uniform(-1.7, 1.7) for _ in batch]
        fades = [
            Color(0.32, 0.32, 0.32),
            Color(0.20, 0.20, 0.20),
            Color(0.24, 0.24, 0.24),
        ]
        page_rng.shuffle(fades)
        for col, rec in enumerate(batch):
            day = date.fromisoformat(rec["date"])
            rng = random.Random(f"{SEED}:place:{day.isoformat()}")
            x = OUTER + col * (SLIP_W + gap) + page_rng.uniform(-3.2 * mm, 3.2 * mm)
            reports = [report_from_run(day, r) for r in rec["runs"]]
            draw_slip(
                c,
                x,
                top - y_bias[col],
                reports,
                dx=rng.uniform(-1.8 * mm, 1.8 * mm),
                dy=rng.uniform(-2.0 * mm, 5.0 * mm),
                angle=tilt[col],
                ink=fades[col],
                rng=rng,
            )
        photocopy_scratches(c, W, H, page_rng)
        i += 3
        c.showPage()
    c.save()
    return pages


def payload_from(records: list[dict]) -> dict:
    body = {}
    for rec in records:
        body[rec["date"]] = {
            "holiday": rec["holiday"],
            "0001": {
                "time": rec["runs"][0]["time"],
                "info": rec["runs"][0]["info"],
                "K": rec["runs"][0]["K"],
                "Na": rec["runs"][0]["Na"],
                "Cl": rec["runs"][0]["Cl"],
                "flags": rec["runs"][0]["flags"],
            },
            "0002": {
                "time": rec["runs"][1]["time"],
                "info": rec["runs"][1]["info"],
                "K": rec["runs"][1]["K"],
                "Na": rec["runs"][1]["Na"],
                "Cl": rec["runs"][1]["Cl"],
                "flags": rec["runs"][1]["flags"],
            },
        }
    return {
        "analyser": "Prolyte",
        "layout": "24-column thermal Sample Report",
        "sample_type": "Serum",
        "pid": {"0001": "NORM", "0002": "PATH"},
        "units": "mmol/L",
        "lot": "Qualicheck 52312044 Direct I.S.E. I-SMART",
        "patient_reference": REF,
        "insert": INSERT,
        "start": START.isoformat(),
        "end": END.isoformat(),
        "holidays": HOLIDAYS,
        "days": body,
    }


def main() -> None:
    OUT.mkdir(exist_ok=True)
    PARSED.parent.mkdir(exist_ok=True)
    records = generate_days()
    PARSED.write_text(json.dumps(payload_from(records), indent=2) + "\n")

    combined = []
    month = START.replace(day=1)
    while month <= END:
        lo, hi = month_span(month.year, month.month)
        chunk = [r for r in records if lo <= date.fromisoformat(r["date"]) <= hi]
        name = month.strftime("%B %Y").upper()
        pdf = OUT / f"{name} Sample Reports.pdf"
        pages = draw_month_pdf(pdf, chunk, f"Prolyte Sample Reports — {name}")
        combined.extend(chunk)
        print(f"{pdf.name:42s}  days={len(chunk):3d}  pages={pages:3d}")
        if month.month == 12:
            month = date(month.year + 1, 1, 1)
        else:
            month = date(month.year, month.month + 1, 1)

    all_pdf = OUT / "NOV 2025-NOV 2026 Sample Reports.pdf"
    pages = draw_month_pdf(
        all_pdf, combined, "Prolyte Sample Reports — Nov 2025 to Nov 2026"
    )
    print(f"{all_pdf.name:42s}  days={len(combined):3d}  pages={pages:3d}")
    print(f"wrote {PARSED}")


if __name__ == "__main__":
    main()
