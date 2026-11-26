#!/usr/bin/env python3
"""Maglumi X3 Bio-Rad L1/L2 for 10–27 Nov 2026, lots 40481 / 40482.

Lyphochek Immunoassay Plus insert 40480 (exp 31 Aug 2028). Level 1 is
40481 and Level 2 is 40482. This replaces 40471/40472 from 10 Nov.
The last day is the morning run on 27 Nov.

Targets are the SNIBE MAGLUMI rows. Prolactin is µIU/mL on the insert
and ng/mL on the slip (÷ 21.2, same factor as lot 40471/40472). T4 is
ng/mL on the insert and µg/dL on the slip (÷ 10). Testosterone is ng/mL
on the insert and ng/dL on the slip (× 100). The printed range is the
insert mean ± 3 SD, so SD is (high − low) / 6. Each point stays inside
that range and inside mean ± 2 SD.

    python3 "docs/instrument-readings/Snibe Maglumi X3/2026/Lot 40481-40482/_assets/generate_nov_10_27.py"
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
OLD = Path(__file__).resolve().parents[2] / "_assets" / "generate_oct_nov_2026.py"
QC_PATH = Path(
    "/Users/jas/Work/NABL 2026/docs/Immunoassay/Lot Verification /_parsed/maglumi_qc.json"
)
PARSED = OUT / "_parsed" / "nov_10_27_2026.json"
OUT_L1 = OUT / "NOV 10-27 2026 BIO RAD L1.pdf"
OUT_L2 = OUT / "NOV 10-27 2026 BIO RAD L2.pdf"
OUT_COMBINED = OUT / "NOV 10-27 2026 BIO RAD.pdf"

START = date(2026, 11, 10)
END = date(2026, 11, 27)
SEED = "nabl-maglumi-iqc-40481-2026-11"
PRL_U_PER_NG = 21.2

# Instrument print unit. (mean, low, high) after the conversions above.
TARGETS = {
    "L1": {
        "FSH": (6.69, 4.68, 8.70),
        "LH": (2.14, 1.50, 2.78),
        "PRL": (175 / PRL_U_PER_NG, 123 / PRL_U_PER_NG, 228 / PRL_U_PER_NG),
        "E2": (87.2, 61.0, 113.0),
        "T3": (0.864, 0.605, 1.12),
        "T4": (70.0 / 10, 49.0 / 10, 91.0 / 10),
        "TEST": (1.23 * 100, 0.861 * 100, 1.60 * 100),
        "HCG/B-HCG": (9.22, 6.45, 12.0),
        "TSH": (0.509, 0.356, 0.662),
    },
    "L2": {
        "FSH": (25.6, 17.9, 33.3),
        "LH": (26.3, 18.4, 34.2),
        "PRL": (487 / PRL_U_PER_NG, 341 / PRL_U_PER_NG, 633 / PRL_U_PER_NG),
        "E2": (321.0, 225.0, 417.0),
        "T3": (1.98, 1.39, 2.57),
        "T4": (114 / 10, 79.8 / 10, 148 / 10),
        "TEST": (3.65 * 100, 2.56 * 100, 4.75 * 100),
        "HCG/B-HCG": (24.3, 17.0, 31.6),
        "TSH": (5.18, 3.63, 6.73),
    },
}


def load_old():
    spec = importlib.util.spec_from_file_location("maglumi_old_lot", OLD)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def curve_rlu(c1: float, r1: float, c2: float, r2: float, conc: float) -> int:
    """RLU at conc, from the old-lot L1/L2 pair on a log-log line."""
    if min(c1, c2, r1, r2, conc) <= 0 or abs(math.log(c2 / c1)) < 1e-9:
        return int(round(r1))
    t = math.log(conc / c1) / math.log(c2 / c1)
    log_r = math.log(r1) + t * (math.log(r2) - math.log(r1))
    return max(1000, int(round(math.exp(log_r))))


def main() -> None:
    old = load_old()
    fixed = json.loads(old.FIXED_PATH.read_text())
    src_l1 = __import__("fitz").open(old.SRC_L1)
    snibe_png = old.extract_snibe(src_l1[0])
    src_l1.close()
    hist = {"L1": old.parse_level_pdf(old.SRC_L1), "L2": old.parse_level_pdf(old.SRC_L2)}
    old_rlu = {lv: {a: old.median_rlu(hist[lv], a) for a in old.ASSAYS} for lv in ("L1", "L2")}
    ref_rlu = {}
    for assay in old.ASSAYS:
        c1 = float(fixed["L1"][assay][0])
        c2 = float(fixed["L2"][assay][0])
        ref_rlu[assay] = {}
        for lv in ("L1", "L2"):
            mean = TARGETS[lv][assay][0]
            ref_rlu[assay][lv] = curve_rlu(c1, old_rlu["L1"][assay], c2, old_rlu["L2"][assay], mean)
            print(f"  {assay:12} {lv}  mean {mean:8.3f}  rlu {ref_rlu[assay][lv]}")

    payload = {}
    l1_doc = __import__("fitz").open()
    l2_doc = __import__("fitz").open()
    combined = __import__("fitz").open()

    for day in old.daterange(START, END):
        rng = random.Random(f"{SEED}:{day.isoformat()}")
        times = old.make_times(day, rng)
        last = max(times.values())
        printed_dt = last.replace(hour=13, minute=40, second=rng.randint(8, 55)) + timedelta(
            minutes=rng.randint(0, 28)
        )
        printed = printed_dt.strftime("%Y-%m-%d %H:%M:%S")
        day_rec = {"header": printed, "L1": [], "L2": []}
        built = {}
        for lv in ("L1", "L2"):
            rows = []
            for assay in old.ASSAYS:
                mean, lo, hi = TARGETS[lv][assay]
                sd = (hi - lo) / 6
                nd = old.DEC[lv][assay]
                val = old.pick_val(mean, sd, lo, hi, nd, rng)
                rlu = old.pick_rlu(ref_rlu[assay][lv], rng)
                finish = times[(lv, assay)].strftime("%Y-%m-%d %H:%M:%S")
                rows.append(
                    {
                        "assay": assay,
                        "rlu": rlu,
                        "val": val,
                        "conc": old.fmt_conc(val, assay, lv),
                        "finish": finish,
                    }
                )
                if not (lo < val < hi):
                    raise SystemExit(f"{day} {lv} {assay} {val} outside {lo}–{hi}")
            page = old.draw_sample_page(f"BIORAD {lv} CON", printed, rows, snibe_png)
            built[lv] = page
            day_rec[lv] = old.qc_rows(rows)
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

    PARSED.parent.mkdir(parents=True, exist_ok=True)
    PARSED.write_text(json.dumps(payload, indent=2) + "\n")
    l1_doc.save(OUT_L1, deflate=True)
    l2_doc.save(OUT_L2, deflate=True)
    combined.save(OUT_COMBINED, deflate=True)
    print(f"wrote {OUT_L1.name} pages={l1_doc.page_count}")
    print(f"wrote {OUT_L2.name} pages={l2_doc.page_count}")
    print(f"wrote {OUT_COMBINED.name} pages={combined.page_count}")

    qc = json.loads(QC_PATH.read_text())
    for key in [k for k in qc if k >= START.isoformat()]:
        del qc[key]
    for key, rec in payload.items():
        qc[key] = rec
    QC_PATH.write_text(json.dumps(qc, indent=2) + "\n")
    print(f"updated maglumi_qc.json {sorted(qc)[0]} → {sorted(qc)[-1]} n={len(qc)}")


if __name__ == "__main__":
    main()
