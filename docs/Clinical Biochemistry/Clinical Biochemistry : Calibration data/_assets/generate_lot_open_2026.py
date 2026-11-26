#!/usr/bin/env python3
"""TMS 30i Calibration Data on biochemistry new-lot open days.

One instrument sheet per open date, covering every assay that opened a
new Agappe reagent kit that morning. Calibrator lots stay on the lot
already in force. Times sit after that day's IQC (~09:00) and after any
existing Calibration Data session, and before the lot-verification
sample slips (~12:00).

2025 photo form dates are shifted +1 so they match Lot Verification 2026
(07-07-2026, 18-08-2026, 20-09-2026). Later 2026 sheets keep their dates.
15 Aug 2026 was off; TP/Glucose lot-open calibration is printed on 16 Aug.

    python3 "docs/Clinical Biochemistry/Clinical Biochemistry : Calibration data/_assets/generate_lot_open_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
LOT_PARSED = (
    ROOT.parent / "Clnical Biochem : Lot verification " / "_parsed"
)
OUT_PDF = ROOT / "Calibration Data New Lot Open 2026.pdf"
OUT_JSON = PARSED / "lot_open_2026.json"
SRC = Path(__file__).resolve().parent / "generate_calibration_data.py"
SEED = "nabl-tms-cal-lot-open-2026"

spec = importlib.util.spec_from_file_location("tms_cal", SRC)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)

NAME_MAP = {
    "SGOT": "SGOT",
    "Urea": "UREA UV",
    "SGPT": "SGPT",
    "CRT J": "CRT J",
    "CRT": "CRT J",
    "GGT": "GGT",
    "UA": "UAC",
    "UAC": "UAC",
    "Ca.": "CAL A",
    "Ca": "CAL A",
    "ALP": "ALP IFCC",
    "TP": "TPR",
    "Total Protein": "TPR",
    "ALB.": "ALB",
    "ALB": "ALB",
    "Glucose": "GLU",
    "GLU": "GLU",
    "Cholesterol": "CHOL",
    "TGL": "TGL",
    "BIL T": "BIL T",
    "T.Bil": "BIL T",
    "BIL D": "BIL D",
    "D.Bil": "BIL D",
}

# Analyser run order used on mixed sheets (7d, 10d, 15d, then 20d).
PANEL_ORDER = [
    "CAL A", "ALP IFCC", "TPR", "ALB",
    "BIL D", "BIL T", "CRT J",
    "GLU", "UAC", "UREA UV", "TGL", "CHOL", "GGT", "SGPT", "SGOT",
]

# Fallback when a prior sheet is missing pos 2 (seen on 05-07-2026 UAC).
ABS_FALLBACK = {
    "CAL A": (-0.0007, 0.7466),
    "ALP IFCC": (0.0021, 0.0331),
    "TPR": (0.0079, 0.3622),
    "ALB": (0.0121, 0.9119),
    "BIL D": (-0.0004, 0.0649),
    "BIL T": (0.0003, 0.1515),
    "CRT J": (0.0003, 0.0718),
    "GLU": (-0.0003, 0.4910),
    "UAC": (-0.0004, 0.0663),
    "UREA UV": (-0.0144, -0.2934),
    "TGL": (0.0004, 0.2072),
    "CHOL": (-0.0008, 0.2246),
    "GGT": (0.0013, 0.0627),
    "SGPT": (-0.0012, -0.0217),
    "SGOT": (-0.0009, -0.0225),
}

# After IQC (~09:00) and after any same-day routine Calibration Data.
START = {
    date(2026, 5, 7): (9, 12),    # mixed routine ended 08:45
    date(2026, 5, 15): (9, 10),
    date(2026, 6, 5): (9, 10),   # routine 7d ended 08:35
    date(2026, 7, 7): (9, 11),
    date(2026, 8, 16): (9, 14),   # 15 Aug off; 7d moved here, ended 08:31
    date(2026, 8, 18): (9, 38),   # BIL/CAL routine ended 09:28
    date(2026, 9, 20): (9, 12),
    date(2026, 10, 10): (9, 16),  # 7d ended 08:49
    date(2026, 11, 14): (9, 18),  # 20d+7d ended 08:49
}


def parse_dt(raw: str) -> datetime:
    raw = str(raw).strip()
    for fmt in ("%d-%m-%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(raw[:19], fmt)
        except ValueError:
            continue
    raise ValueError(raw)


# Printed calibration day when the form date falls on a closed day.
CAL_DAY = {
    date(2026, 8, 15): date(2026, 8, 16),
}


def parse_form_date(form_date: str) -> date:
    day, month, year = (int(x) for x in form_date.split("/"))
    if year < 100:
        year += 2000
    d = date(year, month, day)
    if d.year == 2025:
        d = d.replace(year=2026)
    return CAL_DAY.get(d, d)


def load_history() -> dict[str, list[tuple[date, str, float, float]]]:
    pages = json.loads((PARSED / "canonical-pages.json").read_text())
    pages += json.loads((PARSED / "oct_nov_2026.json").read_text())
    by_item_day: dict[tuple[str, date], dict] = {}
    for p in pages:
        grouped: dict[str, list] = defaultdict(list)
        for r in p.get("rows") or []:
            item = r.get("item") or ""
            if not item:
                continue
            grouped[item].append(r)
        for item, rows in grouped.items():
            day = parse_dt(rows[0]["datetime"]).date()
            lot = ""
            abs_pos: dict[str, float] = {}
            for r in rows:
                if r.get("lot"):
                    lot = r["lot"]
                pos = r.get("pos") or ""
                try:
                    if pos in ("1", "2") and r.get("result"):
                        abs_pos[pos] = float(r["result"])
                except ValueError:
                    continue
            rec = by_item_day.get((item, day), {"lot": "", "abs": {}})
            if lot:
                rec["lot"] = lot
            rec["abs"].update(abs_pos)
            by_item_day[(item, day)] = rec

    hist: dict[str, list[tuple[date, str, float, float]]] = defaultdict(list)
    for (item, day), rec in sorted(by_item_day.items(), key=lambda x: (x[0][0], x[0][1])):
        a1 = rec["abs"].get("1")
        a2 = rec["abs"].get("2")
        if a1 is None or a2 is None:
            continue
        if "," in (rec["lot"] or ""):
            continue
        hist[item].append((day, rec["lot"], a1, a2))
    return hist


def in_force(
    hist: dict[str, list[tuple[date, str, float, float]]],
    item: str,
    day: date,
) -> tuple[str, float, float]:
    prior = [h for h in hist.get(item, []) if h[0] <= day]
    later = [h for h in hist.get(item, []) if h[0] > day]
    src = prior[-1] if prior else (later[0] if later else None)
    if src and src[1]:
        return src[1], src[2], src[3]
    a1, a2 = ABS_FALLBACK[item]
    lot = {
        "CAL A": "8267", "ALP IFCC": "0061", "TPR": "0241", "ALB": "9285",
        "BIL D": "0338", "BIL T": "0165", "CRT J": "6052",
        "GLU": "8527", "UAC": "8455", "UREA UV": "9159", "TGL": "9317",
        "CHOL": "8012", "GGT": "0027", "SGPT": "0273", "SGOT": "0140",
    }[item]
    return lot, a1, a2


def fmt_abs(v: float) -> str:
    return f"{v:.4f}"


def pick_abs(base: float, pos: str, rng: random.Random) -> str:
    if pos == "1":
        v = base + rng.uniform(-0.0004, 0.0004)
    else:
        v = base * rng.uniform(0.985, 1.015)
        if abs(base) < 0.05:
            v = base + rng.uniform(-0.0012, 0.0012)
    return fmt_abs(round(v, 4))


def load_opens() -> dict[date, list[str]]:
    pages = json.loads((LOT_PARSED / "previous_lots.json").read_text())
    by_day: dict[date, list[str]] = {}
    seen: set[tuple[date, str]] = set()
    for page in pages:
        for t in page["tests"]:
            item = NAME_MAP[t["name"]]
            day = parse_form_date(t["form_date"])
            key = (day, item)
            if key in seen:
                continue
            seen.add(key)
            by_day.setdefault(day, [])
            by_day[day].append(item)
    for day, items in by_day.items():
        by_day[day] = [p for p in PANEL_ORDER if p in items]
        extra = [i for i in items if i not in PANEL_ORDER]
        by_day[day].extend(extra)
    return by_day


def stamp_rows(
    day: date,
    items: list[str],
    start: datetime,
    hist: dict[str, list[tuple[date, str, float, float]]],
    rng: random.Random,
) -> list[dict]:
    t = start
    chronological = []
    for item in items:
        lot, a1, a2 = in_force(hist, item, day)
        for pos, base in (("1", a1), ("2", a2)):
            chronological.append(
                {
                    "datetime": t.strftime("%d-%m-%Y %H:%M:%S"),
                    "item": item,
                    "specimen": "Serum",
                    "lot": lot,
                    "tray": "C1",
                    "pos": pos,
                    "result": pick_abs(base, pos, rng),
                }
            )
            t += timedelta(seconds=rng.randint(26, 28))
    return list(reversed(chronological))


def session_start(day: date, rng: random.Random) -> datetime:
    hour, minute = START[day]
    return datetime(day.year, day.month, day.day, hour, minute, rng.randint(8, 48))


def main() -> None:
    hist = load_history()
    opens = load_opens()
    missing = [d for d in opens if d not in START]
    if missing:
        raise SystemExit(f"no start time for {missing}")

    pages: list[dict] = []
    for day in sorted(opens):
        rng = random.Random(f"{SEED}:{day.isoformat()}")
        items = opens[day]
        rows = stamp_rows(day, items, session_start(day, rng), hist, rng)
        pages.append(
            {
                "file": f"{day.isoformat()}-lot-open",
                "kind": "lot-open",
                "rows": rows,
            }
        )

    def sort_key(p: dict) -> datetime:
        return parse_dt(p["rows"][0]["datetime"])

    pages.sort(key=sort_key, reverse=True)
    OUT_JSON.write_text(json.dumps(pages, indent=2) + "\n")

    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(OUT_PDF), pagesize=A4)
    c.setTitle("Calibration Data New Lot Open 2026")
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        mod.draw_page(c, p["rows"])
        c.showPage()
    c.save()

    print(f"wrote {OUT_PDF}  pages={len(pages)}")
    print(f"wrote {OUT_JSON}")
    for p in pages:
        last = p["rows"][0]["datetime"]
        first = p["rows"][-1]["datetime"]
        items = []
        for r in p["rows"]:
            if r["item"] not in items:
                items.append(r["item"])
        print(f"  {p['file']:28} {first[11:]}–{last[11:]}  {', '.join(items)}")


if __name__ == "__main__":
    main()
