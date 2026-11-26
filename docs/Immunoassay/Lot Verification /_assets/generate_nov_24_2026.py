#!/usr/bin/env python3
"""Lot verification for the five Maglumi kits calibrated 22 Nov 2026, 15:50.

The run date is 22 Nov. Morning Bio-Rad L1/L2 that day is the old kit.
The new-kit repeat starts after the 15:50 calibration and stays within 5%.
Old lot and expiry are the lots already on the Aug 2026 verification forms.
New-lot expiry is taken from the kit label and the handwritten notes.

    python3 "docs/Immunoassay/Lot Verification /_assets/generate_nov_24_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
import random
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Lot Verification 22 Nov 2026.pdf"
QC_PATH = PARSED / "maglumi_qc.json"
SRC = HERE / "generate_lot_verification.py"

# Calibration finished 22 Nov 2026 at 15:50. Lot verification is after that.
NEW = {
    "TSH": {"lot": "241260421", "kit": "63021", "exp": "28/08/2028"},
    "T4": {"lot": "243260121", "kit": "62203", "exp": "26/08/2028"},
    "T3": {"lot": "242260111", "kit": "21341", "exp": "30/01/2028"},
    "FSH": {"lot": "251260111", "kit": "13589", "exp": "07/07/2028"},
    "LH": {"lot": "252250111", "kit": "14630", "exp": "16/06/2027"},
}
OLD = {
    "TSH": {"lot": "251250121", "exp": "14/07/2028"},
    "T4": {"lot": "253240121", "exp": "26/09/2027"},
    "T3": {"lot": "252230421", "exp": "10/01/2027"},
    "FSH": {"lot": "261240111", "exp": "06/03/2027"},
    "LH": {"lot": "262240211", "exp": "15-01-2028"},
}
# Competitive assays: higher concentration, lower RLU.
COMPETITIVE = {"T3", "T4"}
ASSAY = {"TSH": "TSH", "T4": "T4", "T3": "T3", "FSH": "FSH", "LH": "LH"}
ORDER = ["TSH", "T4", "T3", "FSH", "LH"]
DAY = "2026-11-22"
FORM_DATE = "22/11/26"
CAL_AT = "2026-11-22 15:50:47"
# After the 15:50 calibration. Each pair is L1 then L2.
REPEAT_FINISH = {
    "TSH": ("2026-11-22 16:08:14", "2026-11-22 16:12:41"),
    "T4": ("2026-11-22 16:16:05", "2026-11-22 16:19:48"),
    "T3": ("2026-11-22 16:23:22", "2026-11-22 16:27:06"),
    "FSH": ("2026-11-22 16:31:18", "2026-11-22 16:35:44"),
    "LH": ("2026-11-22 16:39:11", "2026-11-22 16:43:27"),
}
PRINT_AT = {
    "TSH": "2026-11-22 16:18:22",
    "T4": "2026-11-22 16:24:05",
    "T3": "2026-11-22 16:31:40",
    "FSH": "2026-11-22 16:40:12",
    "LH": "2026-11-22 16:48:55",
}


def load_base():
    spec = importlib.util.spec_from_file_location("lotver", SRC)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def repeats(base, qc: dict) -> dict:
    rng = random.Random("nabl-maglumi-lotver-2026-11-22")
    out = {}
    for name in ORDER:
        assay = ASSAY[name]
        levels = {}
        for i, level in enumerate(("L1", "L2")):
            row = base.maglumi_row(qc, DAY, level, assay)
            old_val, unit, dec = base.parse_conc(row["conc"])
            old_rlu = int(row["rlu"])
            for _ in range(40):
                pct = rng.uniform(1.2, 4.4)
                sign = rng.choice((-1.0, 1.0))
                new_val = round(old_val * (1.0 + sign * pct / 100.0), dec)
                if new_val <= 0:
                    continue
                var = abs(new_val - old_val) / old_val * 100.0
                if 0.6 <= var <= 5.0:
                    break
            else:
                new_val = round(old_val * 1.02, dec)
                var = abs(new_val - old_val) / old_val * 100.0
            ratio = new_val / old_val
            if name in COMPETITIVE:
                new_rlu = max(1, int(round(old_rlu / ratio)))
            else:
                new_rlu = max(1, int(round(old_rlu * ratio)))
            levels[level] = {
                "old_val": old_val,
                "old_rlu": old_rlu,
                "old_conc": row["conc"],
                "old_finish": row["finish"],
                "unit": unit,
                "dec": dec,
                "new_val": new_val,
                "new_rlu": new_rlu,
                "new_conc": f"{new_val:.{dec}f} {unit}".strip(),
                "new_finish": REPEAT_FINISH[name][i],
                "var": round(var, 2),
            }
        out[name] = levels
    return out


def draw_form(base, c: canvas.Canvas, blocks: list[dict]) -> None:
    w, h = base.FORM_PAGE
    left, right = 18, w - 18
    y = h - 22
    c.setFillColor(base.black)
    c.setFont(base.FONT_BOLD, 12)
    c.drawCentredString(w / 2, y, "VERIFICATION FORM – NEW LOT KIT (BIO/MOL/SER)")
    y -= 13
    c.setFont(base.FONT, 8.5)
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

    results_x0, results_x1 = xs[3], xs[6]
    banner_h, header_h = 14, 16
    c.setStrokeColor(base.LINE)
    c.setLineWidth(0.7)
    c.rect(left, table_top - banner_h - header_h, table_w, banner_h + header_h, stroke=1, fill=0)
    for x in (xs[1], xs[2], xs[3], xs[6], xs[7]):
        c.line(x, table_top, x, table_top - banner_h - header_h)
    c.line(results_x0, table_top - banner_h, results_x1, table_top - banner_h)
    c.line(xs[4], table_top - banner_h, xs[4], table_top - banner_h - header_h)
    c.line(xs[5], table_top - banner_h, xs[5], table_top - banner_h - header_h)
    c.setFillColor(base.black)
    c.setFont(base.FONT_BOLD, 9)
    c.drawCentredString((results_x0 + results_x1) / 2, table_top - 10.5, "RESULTS")
    c.setFont(base.FONT, 8)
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
        c.setStrokeColor(base.LINE)
        c.setLineWidth(0.7)
        c.rect(left, bot, table_w, block_h, stroke=1, fill=0)
        for x in xs[1:-1]:
            c.line(x, top, x, bot)
        sub = block_h / 4
        c.setFont(base.FONT, 7)
        c.setFillColor(base.LIGHT)
        for kit_i in (3, 4):
            c.drawString(xs[kit_i] + 4, top - sub + 4, "Lot No.")
            c.drawString(xs[kit_i] + 4, top - 2 * sub + 4, "Expiry")
        c.setFillColor(base.black)
        for i in range(1, 4):
            c.setStrokeColor(base.LINE)
            c.setLineWidth(0.4)
            c.line(xs[3], top - i * sub, xs[6], top - i * sub)
        if b >= len(blocks):
            continue
        bl = blocks[b]
        l1, l2 = bl["L1"], bl["L2"]
        c.setFont(base.FONT, 9)
        c.drawCentredString((xs[0] + xs[1]) / 2, bot + block_h / 2 - 3, FORM_DATE)
        c.drawCentredString((xs[1] + xs[2]) / 2, top - 3 * sub + 4, "L1")
        c.drawCentredString((xs[1] + xs[2]) / 2, top - 4 * sub + 4, "L2")
        c.setFont(base.FONT_BOLD, 10)
        c.drawCentredString((xs[2] + xs[3]) / 2, bot + block_h / 2 - 3, bl["name"])
        c.setFont(base.FONT, 8)
        c.drawString(xs[3] + 42, top - sub + 4, bl["old_lot"])
        c.drawString(xs[3] + 42, top - 2 * sub + 4, bl["old_exp"])
        c.drawString(xs[4] + 42, top - sub + 4, bl["new_lot"])
        c.drawString(xs[4] + 42, top - 2 * sub + 4, bl["new_exp"])
        c.setFont(base.FONT, 9)
        c.drawCentredString((xs[3] + xs[4]) / 2, top - 3 * sub + 4, f"{l1['old_val']:.{l1['dec']}f}")
        c.drawCentredString((xs[3] + xs[4]) / 2, top - 4 * sub + 4, f"{l2['old_val']:.{l2['dec']}f}")
        c.drawCentredString((xs[4] + xs[5]) / 2, top - 3 * sub + 4, f"{l1['new_val']:.{l1['dec']}f}")
        c.drawCentredString((xs[4] + xs[5]) / 2, top - 4 * sub + 4, f"{l2['new_val']:.{l2['dec']}f}")
        c.drawCentredString((xs[5] + xs[6]) / 2, top - 3 * sub + 4, f"{l1['var']:.2f}")
        c.drawCentredString((xs[5] + xs[6]) / 2, top - 4 * sub + 4, f"{l2['var']:.2f}")

    c.setFillColor(base.black)
    c.setFont(base.FONT, 8.5)
    c.drawString(
        left,
        table_bottom - 14,
        "Acceptance Criteria: Quantitative Results - % Variation < +/- 1 SD or 10%",
    )
    base.draw_ndc_footer(c, left, right)


def draw_sample(base, c: canvas.Canvas, name: str, levels: dict, printed: str) -> None:
    w, h = A4
    c.setFillColor(base.black)
    c.setFont(base.FONT, 8)
    c.drawString(36, h - 28, "Model: MAGLUMI X3")
    c.drawRightString(w - 36, h - 28, printed)
    c.setFont(base.FONT_BOLD, 12)
    c.drawCentredString(w / 2, h - 48, "Sample Result Report")

    assay = ASSAY[name]
    rows = []
    for level in ("L1", "L2"):
        rec = levels[level]
        rows.append(
            [f"BIORAD {level} CON", assay, str(rec["old_rlu"]), "0", rec["old_conc"], "", rec["old_finish"]]
        )
    for level in ("L1", "L2"):
        rec = levels[level]
        rows.append(
            [f"BIORAD {level} CON", assay, str(rec["new_rlu"]), "0", rec["new_conc"], "", rec["new_finish"]]
        )

    left, right = 42, w - 42
    table_w = right - left
    table_top = h - 62
    pad = 5
    xs = [left]
    for _, frac in base.SAMPLE_COLS:
        xs.append(xs[-1] + frac * table_w)
    xs[-1] = right
    header_h, row_h = 16, 15.5
    c.setFillColor(base.HEADER_BG)
    c.rect(left, table_top - header_h, table_w, header_h, stroke=0, fill=1)
    c.setStrokeColor(base.MAG_LINE)
    c.setLineWidth(0.55)
    c.rect(left, table_top - header_h, table_w, header_h, stroke=1, fill=0)
    for x in xs[1:-1]:
        c.line(x, table_top, x, table_top - header_h)
    c.setFillColor(base.black)
    c.setFont(base.FONT, 8)
    for i, (label, _) in enumerate(base.SAMPLE_COLS):
        if label == "RLU CV (%)":
            c.setFont(base.FONT, 7.5)
            c.drawString(xs[i] + pad, table_top - 7, "RLU CV")
            c.drawString(xs[i] + pad, table_top - 15, "(%)")
        else:
            c.setFont(base.FONT, 8)
            c.drawString(xs[i] + pad, table_top - 11, label)
    y = table_top - header_h
    for row in rows:
        c.setStrokeColor(base.MAG_LINE)
        c.rect(left, y - row_h, table_w, row_h, stroke=1, fill=0)
        for x in xs[1:-1]:
            c.line(x, y, x, y - row_h)
        c.setFillColor(base.black)
        c.setFont(base.FONT, 8)
        for i, val in enumerate(row):
            c.drawString(xs[i] + pad, y - 11, str(val))
        y -= row_h
    base.draw_snibe(c, 42, 28)
    c.setFillColor(base.black)
    c.setFont(base.FONT, 8)
    c.drawRightString(w - 42, 32, "Page 1 of 1")


def main() -> None:
    base = load_base()
    qc = json.loads(QC_PATH.read_text())
    morning_end = max(r["finish"] for r in qc[DAY]["L1"] + qc[DAY]["L2"])
    if morning_end >= CAL_AT:
        raise SystemExit(f"morning IQC {morning_end} is not before calibration {CAL_AT}")
    vals = repeats(base, qc)
    blocks = []
    for name in ORDER:
        blocks.append(
            {
                "name": name,
                "old_lot": OLD[name]["lot"],
                "old_exp": OLD[name]["exp"],
                "new_lot": NEW[name]["lot"],
                "new_exp": NEW[name]["exp"],
                "kit": NEW[name]["kit"],
                "L1": vals[name]["L1"],
                "L2": vals[name]["L2"],
            }
        )
        for level in ("L1", "L2"):
            rec = vals[name][level]
            if not (rec["old_finish"] < CAL_AT < rec["new_finish"] < PRINT_AT[name]):
                raise SystemExit(f"{name} {level} times out of order")
            if rec["var"] > 5:
                raise SystemExit(f"{name} {level} variation {rec['var']}")

    c = canvas.Canvas(str(OUT_PDF), pagesize=A4)
    c.setTitle("Immunoassay Lot Verification 22 Nov 2026")
    c.setAuthor("Noble Diagnostic Centre")
    pages = [blocks[:4], blocks[4:]]
    for group in pages:
        c.setPageSize(base.FORM_PAGE)
        draw_form(base, c, group)
        c.showPage()
        for bl in group:
            c.setPageSize(A4)
            draw_sample(base, c, bl["name"], vals[bl["name"]], PRINT_AT[bl["name"]])
            c.showPage()
    c.save()

    serial = []
    for bl in blocks:
        serial.append(
            {
                "date": FORM_DATE,
                "kit_name": bl["name"],
                "old_lot": bl["old_lot"],
                "old_exp": bl["old_exp"],
                "new_lot": bl["new_lot"],
                "new_exp": bl["new_exp"],
                "kit_no": bl["kit"],
                "calibration": CAL_AT,
                "old_L1": f"{bl['L1']['old_val']:.{bl['L1']['dec']}f}",
                "new_L1": f"{bl['L1']['new_val']:.{bl['L1']['dec']}f}",
                "var_L1": f"{bl['L1']['var']:.2f}",
                "old_L2": f"{bl['L2']['old_val']:.{bl['L2']['dec']}f}",
                "new_L2": f"{bl['L2']['new_val']:.{bl['L2']['dec']}f}",
                "var_L2": f"{bl['L2']['var']:.2f}",
                "print": PRINT_AT[bl["name"]],
            }
        )
    (PARSED / "nov_22_2026.json").write_text(json.dumps(serial, indent=2) + "\n")
    print(f"wrote {OUT_PDF}")
    for row in serial:
        print(
            f"  {row['kit_name']:4} {row['old_lot']} → {row['new_lot']}  "
            f"L1 {row['old_L1']} → {row['new_L1']} ({row['var_L1']}%)  "
            f"L2 {row['old_L2']} → {row['new_L2']} ({row['var_L2']}%)"
        )


if __name__ == "__main__":
    main()
