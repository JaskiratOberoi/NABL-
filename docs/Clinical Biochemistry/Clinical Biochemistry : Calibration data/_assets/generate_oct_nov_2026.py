#!/usr/bin/env python3
"""TMS 30i Calibration Data from the last Sep 2026 runs through 27 Nov 2026.

Uses the verified intervals (7 / 10 / 15 / 20 days). Running reagent lots stay
on the last September calibration. Extra single-assay recals on 8 Oct (SGPT)
and 23 Oct (Glucose) after those IQC fails.

    python3 "docs/Clinical Biochemistry/Clinical Biochemistry : Calibration data/_assets/generate_oct_nov_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Calibration Data Oct-Nov 2026.pdf"
OUT_JSON = PARSED / "oct_nov_2026.json"
SRC = Path(__file__).resolve().parent / "generate_calibration_data.py"
SEED = "nabl-tms-cal-oct-nov-2026"
END = date(2026, 11, 27)

spec = importlib.util.spec_from_file_location("tms_cal", SRC)
mod = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mod)

# last proper run → next cycle starts interval days later
LAST = {
    "CAL A": date(2026, 9, 26),
    "ALP IFCC": date(2026, 9, 26),
    "TPR": date(2026, 9, 26),
    "ALB": date(2026, 9, 26),
    "BIL D": date(2026, 9, 17),
    "BIL T": date(2026, 9, 17),
    "CRT J": date(2026, 9, 17),
    "GLU": date(2026, 9, 15),
    "UAC": date(2026, 9, 15),
    "UREA UV": date(2026, 9, 15),
    "TGL": date(2026, 9, 15),
    "CHOL": date(2026, 9, 15),
    "GGT": date(2026, 9, 15),
    "SGPT": date(2026, 9, 15),
    "SGOT": date(2026, 9, 15),
}
INTERVAL = {
    "CAL A": 7, "ALP IFCC": 7, "TPR": 7,
    "ALB": 10,
    "BIL D": 15, "BIL T": 15, "CRT J": 15,
    "GLU": 20, "UAC": 20, "UREA UV": 20, "TGL": 20,
    "CHOL": 20, "GGT": 20, "SGPT": 20, "SGOT": 20,
}
LOT = {
    "CAL A": "8267", "ALP IFCC": "0061", "TPR": "0241", "ALB": "9285",
    "BIL D": "0338", "BIL T": "0165", "CRT J": "6052",
    "GLU": "8527", "UAC": "8455", "UREA UV": "9159", "TGL": "9317",
    "CHOL": "8012", "GGT": "0027", "SGPT": "0273", "SGOT": "0140",
}
# last printed absorbances (pos 1 / pos 2)
ABS = {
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
# run order = first on analyser (printed at the bottom)
COHORTS = {
    "7d": ["CAL A", "ALP IFCC", "TPR"],
    "15d": ["BIL D", "BIL T", "CRT J"],
    "20d": ["GLU", "UAC", "UREA UV", "TGL", "CHOL", "GGT", "SGPT", "SGOT"],
}


def cycle_days(last: date, interval: int) -> list[date]:
    out = []
    d = last + timedelta(days=interval)
    while d <= END:
        out.append(d)
        d += timedelta(days=interval)
    return out


def fmt_abs(v: float) -> str:
    return f"{v:.4f}"


def pick_abs(item: str, pos: str, rng: random.Random) -> str:
    a1, a2 = ABS[item]
    base = a1 if pos == "1" else a2
    if pos == "1":
        v = base + rng.uniform(-0.0004, 0.0004)
    else:
        v = base * rng.uniform(0.985, 1.015)
        if abs(base) < 0.05:
            v = base + rng.uniform(-0.0012, 0.0012)
    return fmt_abs(round(v, 4))


def stamp_rows(day: date, items: list[str], start: datetime, rng: random.Random) -> list[dict]:
    t = start
    chronological = []
    for item in items:
        for pos in ("1", "2"):
            chronological.append(
                {
                    "datetime": t.strftime("%d-%m-%Y %H:%M:%S"),
                    "item": item,
                    "specimen": "Serum",
                    "lot": LOT[item],
                    "tray": "C1",
                    "pos": pos,
                    "result": pick_abs(item, pos, rng),
                }
            )
            t += timedelta(seconds=rng.randint(26, 28))
    return list(reversed(chronological))


def session_start(day: date, rng: random.Random, hour: int = 8, minute: int = 46) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, rng.randint(8, 52))


def main() -> None:
    pages: list[dict] = []

    days_7 = cycle_days(LAST["TPR"], 7)
    days_10 = cycle_days(LAST["ALB"], 10)
    days_15 = cycle_days(LAST["CRT J"], 15)
    days_20 = cycle_days(LAST["GLU"], 20)

    for d in days_7:
        rng = random.Random(f"{SEED}:7d:{d.isoformat()}")
        pages.append(
            {
                "file": f"{d.isoformat()}-7d",
                "kind": "7d",
                "rows": stamp_rows(d, COHORTS["7d"], session_start(d, rng, 8, 47), rng),
            }
        )
    for d in days_10:
        rng = random.Random(f"{SEED}:10d:{d.isoformat()}")
        # ALB never landed on a 7-day Saturday in this window
        pages.append(
            {
                "file": f"{d.isoformat()}-alb",
                "kind": "10d",
                "rows": stamp_rows(d, ["ALB"], session_start(d, rng, 8, 51), rng),
            }
        )
    for d in days_15:
        rng = random.Random(f"{SEED}:15d:{d.isoformat()}")
        start_h, start_m = (8, 42) if d in days_7 else (8, 48)
        pages.append(
            {
                "file": f"{d.isoformat()}-15d",
                "kind": "15d",
                "rows": stamp_rows(d, COHORTS["15d"], session_start(d, rng, start_h, start_m), rng),
            }
        )
    for d in days_20:
        rng = random.Random(f"{SEED}:20d:{d.isoformat()}")
        start_h, start_m = (8, 38) if d in days_7 else (8, 50)
        pages.append(
            {
                "file": f"{d.isoformat()}-20d",
                "kind": "20d",
                "rows": stamp_rows(d, COHORTS["20d"], session_start(d, rng, start_h, start_m), rng),
            }
        )

    # IQC-out recals: after that morning's fail, before the in-range rerun slip
    extras = [
        (date(2026, 10, 8), "SGPT", datetime(2026, 10, 8, 9, 8, 14)),
        (date(2026, 10, 23), "GLU", datetime(2026, 10, 23, 9, 14, 22)),
    ]
    for d, item, start in extras:
        rng = random.Random(f"{SEED}:iqc:{d.isoformat()}:{item}")
        pages.append(
            {
                "file": f"{d.isoformat()}-{item.lower()}-recal",
                "kind": "iqc-recal",
                "rows": stamp_rows(d, [item], start, rng),
            }
        )

    def sort_key(p: dict) -> datetime:
        return datetime.strptime(p["rows"][0]["datetime"], "%d-%m-%Y %H:%M:%S")

    pages.sort(key=sort_key, reverse=True)
    OUT_JSON.write_text(json.dumps(pages, indent=2) + "\n")

    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(OUT_PDF), pagesize=A4)
    c.setTitle("Calibration Data Oct-Nov 2026")
    c.setAuthor("Noble Diagnostic Centre")
    for p in pages:
        mod.draw_page(c, p["rows"])
        c.showPage()
    c.save()

    print(f"wrote {OUT_PDF}  pages={len(pages)}")
    print(f"wrote {OUT_JSON}")
    print("7d ", ", ".join(d.isoformat() for d in days_7))
    print("10d", ", ".join(d.isoformat() for d in days_10))
    print("15d", ", ".join(d.isoformat() for d in days_15))
    print("20d", ", ".join(d.isoformat() for d in days_20))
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
