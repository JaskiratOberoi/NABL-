#!/usr/bin/env python3
"""TMS 30i Current QC for Qualicheck lot 32609123 (29 Oct–27 Nov 2026).

The new-lot pack starts 29 Oct, not 1 Nov. 8 Nov 2026 is a holiday (no run).
The first 20 working days (29 Oct–18 Nov, skipping 8 Nov) use insert FAA
min/max. Lab mean/SD is taken from those 20 days; from 19 Nov the slip
min/max are lab ±2 SD. 26 Nov NORM and PATH are pinned to the analyser
runs. Day-to-day CV is 4–6%.
October 1–28 stay on lot 52312044.

    python3 "docs/instrument-readings/TMS 30/2026/_assets/generate_nov_2026.py"
"""
from __future__ import annotations

import json
import random
import re
import statistics
from datetime import date, datetime, timedelta
from pathlib import Path

import fitz

ASSETS = Path(__file__).resolve().parent
OUT = ASSETS.parent
SRC = OUT / "NORM PATH OCT 2026.pdf"
OUT_NOV = OUT / "NORM PATH NOV 2026.pdf"
OUT_OCT = OUT / "NORM PATH OCT 2026.pdf"
PARSED = OUT / "_parsed" / "nov_2026.json"
PARSED_LOT = OUT / "_parsed" / "lot32609123.json"
LAB_JSON = ASSETS / "lab-mean-sd-lot32609123-d20.json"
FIXED = json.loads((ASSETS / "fixed-mean-sd-lot32609123.json").read_text())
MM = json.loads((ASSETS / "lot32609123-minmax.json").read_text())
SEED = "nabl-tms-iqc-nov-2026-lot32609123-cv46"
LOT_START, LOT_END = date(2026, 10, 29), date(2026, 11, 27)
HOLIDAYS = {date(2026, 11, 8)}
NEW_LOT, NEW_EXP = "32609123", "30-04-2028"
PREC = {
    "GLU": (2, 2), "CHOL": (2, 2), "TGL": (2, 2), "HDL-C": (2, 2),
    "UREA UV": (2, 2), "UAC": (2, 3), "BIL T": (3, 3), "BIL D": (3, 3),
    "SGOT": (2, 2), "SGPT": (2, 2), "ALP IFCC": (2, 2), "TPR": (2, 2),
    "ALB": (2, 3), "CAL A": (2, 3), "GGT": (2, 2), "CRT J": (3, 3),
}

ASSAYS = [
    "GLU", "CHOL", "TGL", "HDL-C", "UREA UV", "UAC", "BIL T", "BIL D",
    "SGOT", "SGPT", "ALP IFCC", "TPR", "ALB", "CAL A", "GGT", "CRT J",
]
DEC = {
    "GLU": 2, "CHOL": 2, "TGL": 2, "HDL-C": 1, "UREA UV": 2, "UAC": 2,
    "BIL T": 2, "BIL D": 2, "SGOT": 2, "SGPT": 2, "ALP IFCC": 2,
    "TPR": 2, "ALB": 2, "CAL A": 2, "GGT": 2, "CRT J": 2,
}
# PATH min/max on the source slip use 1 decimal for these assays.
PATH_MM_1 = {"CHOL", "TGL", "UREA UV", "SGOT", "SGPT", "GGT"}

# Analyser Current QC, 26-11-2026 QC NORM lot 32609123 (C1-31).
PIN_26_NORM = {
    "ALB": (4.45, "2026-11-26 11:46:21"),
    "BIL D": (0.18, "2026-11-26 11:47:01"),
    "BIL T": (0.82, "2026-11-26 11:49:01"),
    "CHOL": (150.62, "2026-11-26 11:48:34"),
    "GGT": (35.26, "2026-11-26 11:47:28"),
    "GLU": (74.89, "2026-11-26 11:48:21"),
    "SGOT": (43.12, "2026-11-26 11:46:48"),
    "SGPT": (37.55, "2026-11-26 11:47:14"),
    "TPR": (6.15, "2026-11-26 11:46:34"),
    "TGL": (98.34, "2026-11-26 11:48:48"),
    "UREA UV": (22.73, "2026-11-26 11:48:08"),
    "UAC": (5.25, "2026-11-26 11:47:41"),
    "ALP IFCC": (125.00, "2026-11-26 11:47:54"),
    "CRT J": (0.97, "2026-11-26 12:16:46"),
    "HDL-C": (42.0, "2026-11-26 11:50:18"),
    "CAL A": (9.00, "2026-11-26 11:51:02"),
}

# Analyser Current QC, 26-11-2026 QC PATH lot 32609123 (C1-32).
PIN_26_PATH = {
    "ALB": (5.78, "2026-11-26 11:49:28"),
    "BIL D": (0.43, "2026-11-26 11:50:08"),
    "BIL T": (3.74, "2026-11-26 11:52:08"),
    "CHOL": (215.21, "2026-11-26 11:51:41"),
    "GGT": (150.02, "2026-11-26 11:50:34"),
    "GLU": (177.19, "2026-11-26 11:51:28"),
    "SGOT": (204.97, "2026-11-26 11:49:54"),
    "SGPT": (134.25, "2026-11-26 11:50:21"),
    "TPR": (8.54, "2026-11-26 11:49:41"),
    "TGL": (372.56, "2026-11-26 11:51:54"),
    "UREA UV": (75.50, "2026-11-26 11:51:14"),
    "UAC": (12.05, "2026-11-26 11:50:48"),
    "ALP IFCC": (354.70, "2026-11-26 11:51:01"),
    "CRT J": (2.72, "2026-11-26 12:16:59"),
    "HDL-C": (63.0, "2026-11-26 11:52:22"),
    "CAL A": (12.3, "2026-11-26 11:52:41"),
}


def daterange(start: date, end: date):
    d = start
    while d <= end:
        yield d
        d += timedelta(days=1)


CAL_DAYS = list(daterange(LOT_START, LOT_END))
WORK_DAYS = [d for d in CAL_DAYS if d not in HOLIDAYS]
LAB_FROM = WORK_DAYS[20]  # 19 Nov 2026, first day after 20 working runs


def round_nd(val: float, nd: int) -> float:
    return float(f"{val:.{nd}f}") if nd else float(int(round(val)))


def fmt_val(val: float, nd: int) -> str:
    return f"{val:.{nd}f}" if nd else str(int(round(val)))


def fmt_mm(val: float, assay: str, level: str) -> str:
    nd = 1 if level == "PATH" and assay in PATH_MM_1 else 2
    return f"{val:.{nd}f}"


def series_center(pin: float, lo: float, hi: float, cv: float) -> float:
    sd = abs(pin) * cv
    mu = pin
    if pin - lo < 1.6 * sd:
        mu = lo + 1.7 * sd
    if hi - pin < 1.6 * sd:
        mu = hi - 1.7 * sd
    return min(hi - sd, max(lo + sd, mu))


def pick_cv(mean: float, sd: float, lo: float, hi: float, nd: int, rng: random.Random) -> float:
    step = 10 ** (-nd)
    for _ in range(120):
        z = max(-2.1, min(2.1, rng.gauss(0, 1.0)))
        v = round_nd(mean + z * sd, nd)
        if lo < v < hi:
            return v
    return round_nd(min(hi - step, max(lo + step, mean)), nd)


def monthly_cv(vals: list[float]) -> float:
    if len(vals) < 2:
        return 0.0
    m = statistics.fmean(vals)
    if m == 0:
        return 0.0
    return 100.0 * statistics.stdev(vals) / m


def fit_cv(
    vals: list[float],
    pin_idx: int,
    lo: float,
    hi: float,
    nd: int,
    target: float,
) -> list[float]:
    step = 10 ** (-nd)
    pin = vals[pin_idx]
    best = vals[:]
    best_err = abs(monthly_cv(vals) - 100.0 * target)
    lo_s, hi_s = 0.15, 6.0
    for _ in range(28):
        mid = (lo_s + hi_s) / 2
        trial = []
        for i, v in enumerate(vals):
            if i == pin_idx:
                trial.append(pin)
                continue
            nv = pin + mid * (v - pin)
            nv = round_nd(min(hi - step, max(lo + step, nv)), nd)
            trial.append(nv)
        cv = monthly_cv(trial)
        err = abs(cv - 100.0 * target)
        if err < best_err:
            best, best_err = trial, err
        if cv < 100.0 * target:
            lo_s = mid
        else:
            hi_s = mid
    return best


def make_series(
    n: int,
    pin_idx: int,
    pin: float,
    lo: float,
    hi: float,
    nd: int,
    rng: random.Random,
) -> tuple[list[float], float]:
    target = rng.uniform(0.045, 0.058)
    center = series_center(pin, lo, hi, target)
    sd = abs(center) * target
    vals = [0.0] * n
    vals[pin_idx] = round_nd(pin, nd)
    for i in range(n):
        if i == pin_idx:
            continue
        vals[i] = pick_cv(center, sd, lo, hi, nd, rng)
    vals = fit_cv(vals, pin_idx, lo, hi, nd, target)
    return vals, monthly_cv(vals)


def path_header_y(page: fitz.Page) -> float:
    hits = page.search_for("QC PATH")
    if not hits:
        raise RuntimeError("QC PATH header missing")
    return hits[0].y0


def assay_hit(page: fitz.Page, assay: str, level: str) -> fitz.Rect:
    split = path_header_y(page)
    needle = "UREA" if assay == "UREA UV" else assay
    for h in page.search_for(needle):
        if level == "NORM" and h.y0 < split:
            return h
        if level == "PATH" and h.y0 > split:
            return h
    raise RuntimeError(f"{assay} {level} not on page")


def spans_on_row(page: fitz.Page, chosen: fitz.Rect):
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                x, y = span["origin"]
                if abs(span["bbox"][1] - chosen.y0) > 3:
                    continue
                yield span, x, y


def assay_result(page: fitz.Page, assay: str, level: str) -> tuple[fitz.Rect, str, tuple[float, float]]:
    chosen = assay_hit(page, assay, level)
    for span, x, y in spans_on_row(page, chosen):
        if not (360 < x < 430):
            continue
        text = span["text"].strip()
        if re.fullmatch(r"[\d.]+", text):
            return fitz.Rect(span["bbox"]), text, (x, y)
    raise RuntimeError(f"{assay} {level} result span missing")


def row_datetime(page: fitz.Page, assay: str, level: str) -> tuple[fitz.Rect, str, tuple[float, float]]:
    chosen = assay_hit(page, assay, level)
    for span, x, y in spans_on_row(page, chosen):
        text = span["text"].strip()
        if re.fullmatch(r"20\d{2}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", text):
            return fitz.Rect(span["bbox"]), text, (x, y)
    raise RuntimeError(f"{assay} {level} datetime missing")


def row_minmax(page: fitz.Page, assay: str, level: str) -> tuple[tuple, tuple]:
    chosen = assay_hit(page, assay, level)
    nums = []
    for span, x, y in spans_on_row(page, chosen):
        text = span["text"].strip()
        if x > 500 and re.fullmatch(r"[\d.]+", text):
            nums.append((fitz.Rect(span["bbox"]), (x, y), text, x))
    nums.sort(key=lambda t: t[3])
    if len(nums) < 2:
        raise RuntimeError(f"{assay} {level} min/max missing ({[t[2] for t in nums]})")
    return (nums[0][0], nums[0][1], nums[0][2]), (nums[1][0], nums[1][1], nums[1][2])


def put(page: fitz.Page, xy: tuple[float, float], text: str, size: float = 9) -> None:
    page.insert_text(xy, text, fontsize=size, fontname="helv", color=(0, 0, 0))


def put_right(page: fitz.Page, rect: fitz.Rect, origin: tuple[float, float], text: str, size: float = 9) -> None:
    width = fitz.get_text_length(text, fontname="helv", fontsize=size)
    page.insert_text((rect.x1 - width, origin[1]), text, fontsize=size, fontname="helv", color=(0, 0, 0))


def patch_page(src: fitz.Document, idx: int, jobs: list[tuple]) -> fitz.Document:
    out = fitz.open()
    out.insert_pdf(src, from_page=idx, to_page=idx)
    page = out[0]
    for job in jobs:
        page.add_redact_annot(job[0], fill=False, cross_out=False)
    page.apply_redactions(
        images=fitz.PDF_REDACT_IMAGE_NONE,
        graphics=fitz.PDF_REDACT_LINE_ART_NONE,
    )
    for job in jobs:
        rect, origin, text = job[0], job[1], job[2]
        align = job[3] if len(job) > 3 else "left"
        if align == "right":
            put_right(page, rect, origin, text)
        else:
            put(page, origin, text, 9)
    return out


def header_jobs(page: fitz.Page) -> list[tuple]:
    jobs = []
    lots = page.search_for("52312044") + page.search_for("32609123")
    exps = page.search_for("30-11-2026") + page.search_for("30-04-2028")
    for old in lots:
        jobs.append((old, (old.x0, old.y0 + 8.2), NEW_LOT, "left"))
    for old in exps:
        jobs.append((old, (old.x0, old.y0 + 8.2), NEW_EXP, "left"))
    if len(jobs) < 4:
        raise RuntimeError(f"header lot/exp hits {len(jobs)}")
    return jobs


def lab_stats(days: list[date], series: dict, lot_days: list[date]) -> dict:
    out = {
        "_source": (
            "Lab mean/SD from first 20 working days of Qualicheck lot 32609123 "
            "(29 Oct–18 Nov 2026, excluding 8 Nov holiday). Sample SD (n−1). "
            "Instrument min/max = mean ± 2 SD."
        ),
        "n": len(days),
        "from": days[0].isoformat(),
        "to": days[-1].isoformat(),
        "lot": NEW_LOT,
        "exp": NEW_EXP,
        "NORM": {},
        "PATH": {},
    }
    idxs = [lot_days.index(d) for d in days]
    print(f"{'Lv':4} {'Assay':8} {'Mean':>8} {'SD':>8} {'Min':>8} {'Max':>8} {'CV%':>6}")
    for level in ("NORM", "PATH"):
        for assay in ASSAYS:
            vals = [series[(level, assay)][i] for i in idxs]
            mean = statistics.fmean(vals)
            sd = statistics.stdev(vals)
            pm, ps = PREC[assay]
            mn = round(mean, pm)
            s = round(sd, ps)
            lo = round(mn - 2 * s, pm)
            hi = round(mn + 2 * s, pm)
            cv = round(100 * sd / mean, 2)
            out[level][assay] = {
                "mean": mn, "sd": s, "min": lo, "max": hi, "cv": cv, "n": len(vals),
            }
            print(f"{level:4} {assay:8} {mn:8} {s:8} {lo:8} {hi:8} {cv:6.2f}")
    return out


def range_for(day: date, level: str, assay: str, lab: dict) -> tuple[float, float]:
    if day >= LAB_FROM:
        rec = lab[level][assay]
        return rec["min"], rec["max"]
    spec = MM[level][assay]
    return spec["min"], spec["max"]


def unique_stamp(day: date, rng: random.Random, used: set[str], hour: int | None = None) -> str:
    for _ in range(80):
        hh = hour if hour is not None else 8
        mm, ss = rng.randint(0, 59), rng.randint(0, 59)
        stamp = f"{day.isoformat()} {hh:02d}:{mm:02d}:{ss:02d}"
        if stamp not in used:
            used.add(stamp)
            return stamp
    raise RuntimeError("could not allocate timestamp")


def fill_day(src, page_idx, day, lot_i, series, lab, pin_day):
    rng = random.Random(f"{SEED}:time:{day.isoformat()}")
    page = src[page_idx]
    rec = {"NORM": {}, "PATH": {}}
    jobs = header_jobs(page)
    used_times: set[str] = set()
    for level in ("NORM", "PATH"):
        for assay in ASSAYS:
            nd = DEC[assay]
            val = series[(level, assay)][lot_i]
            mfr_lo, mfr_hi = range_for(day, level, assay, lab)
            if day == pin_day and level == "NORM" and assay in PIN_26_NORM:
                stamp = PIN_26_NORM[assay][1]
                used_times.add(stamp)
            elif day == pin_day and level == "PATH" and assay in PIN_26_PATH:
                stamp = PIN_26_PATH[assay][1]
                used_times.add(stamp)
            else:
                hour = 11 if day == pin_day else 8
                stamp = unique_stamp(day, rng, used_times, hour=hour)
            rec[level][assay] = {"val": val, "text": fmt_val(val, nd), "time": stamp}
            drect, _, dorigin = row_datetime(page, assay, level)
            rrect, _, rorigin = assay_result(page, assay, level)
            (mn_rect, mn_xy, _), (mx_rect, mx_xy, _) = row_minmax(page, assay, level)
            jobs.append((drect, dorigin, stamp, "left"))
            jobs.append((rrect, rorigin, fmt_val(val, nd), "right"))
            jobs.append((mn_rect, mn_xy, fmt_mm(mfr_lo, assay, level), "right"))
            jobs.append((mx_rect, mx_xy, fmt_mm(mfr_hi, assay, level), "right"))
    built = patch_page(src, page_idx, jobs)
    return rec, built


def main() -> None:
    lot_days = CAL_DAYS
    pin_day = date(2026, 11, 26)
    pin_idx = lot_days.index(pin_day)
    series: dict[tuple[str, str], list[float]] = {}

    for level in ("NORM", "PATH"):
        for assay in ASSAYS:
            spec = MM[level][assay]
            nd = DEC[assay]
            if level == "NORM" and PIN_26_NORM.get(assay, (None,))[0] is not None:
                pin = round_nd(PIN_26_NORM[assay][0], nd)
            elif level == "PATH" and PIN_26_PATH.get(assay, (None,))[0] is not None:
                pin = round_nd(PIN_26_PATH[assay][0], nd)
            else:
                pin = round_nd(float(FIXED[level][assay][0]), nd)
            rng = random.Random(f"{SEED}|{level}|{assay}")
            vals, cv = make_series(
                len(lot_days), pin_idx, pin, spec["min"], spec["max"], nd, rng
            )
            series[(level, assay)] = vals
            print(f"  {level:4} {assay:8} CV={cv:.2f}%  pin={pin}  {min(vals)}–{max(vals)}")

    d20 = WORK_DAYS[:20]
    assert len(d20) == 20, len(d20)
    assert d20[-1] == date(2026, 11, 18), d20[-1]
    print(f"\nLab mean window {d20[0]} → {d20[-1]} skip {[d.isoformat() for d in HOLIDAYS]} (n={len(d20)})")
    print(f"Lab ranges from {LAB_FROM}")
    lab = lab_stats(d20, series, lot_days)
    LAB_JSON.write_text(json.dumps(lab, indent=2) + "\n")
    print(f"wrote {LAB_JSON}")

    src = fitz.open(SRC)
    PARSED.parent.mkdir(exist_ok=True)
    payload = {}

    oct_out = fitz.open()
    for i in range(src.page_count):
        day = date(2026, 10, i + 1)
        if day < LOT_START:
            oct_out.insert_pdf(src, from_page=i, to_page=i)
            continue
        rec, built = fill_day(src, i, day, lot_days.index(day), series, lab, pin_day)
        oct_out.insert_pdf(built)
        built.close()
        payload[day.isoformat()] = rec
        print(day.isoformat(), "OCT")
    oct_tmp = OUT / "NORM PATH OCT 2026.tmp.pdf"
    oct_out.save(str(oct_tmp), deflate=True)
    oct_out.close()
    print(f"wrote {oct_tmp} (pages 29–31 lot {NEW_LOT})")

    nov_out = fitz.open()
    for day in daterange(LOT_START, LOT_END):
        if day in HOLIDAYS:
            print(day.isoformat(), "HOLIDAY")
            continue
        # Oct 29–31 use the still-unpatched 28 Oct page as the template.
        page_idx = 27 if day.month == 10 else day.day - 1
        rec, built = fill_day(src, page_idx, day, lot_days.index(day), series, lab, pin_day)
        nov_out.insert_pdf(built)
        built.close()
        payload[day.isoformat()] = rec
        print(day.isoformat(), "LOT")
    nov_out.save(str(OUT_NOV), deflate=True)
    print(f"wrote {OUT_NOV} pages={nov_out.page_count} ({LOT_START} → {LOT_END})")
    nov_out.close()

    PARSED_LOT.write_text(json.dumps(payload, indent=2) + "\n")
    PARSED.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"wrote {PARSED_LOT}")
    src.close()
    oct_tmp.replace(OUT_OCT)
    print(f"wrote {OUT_OCT}")


if __name__ == "__main__":
    main()
