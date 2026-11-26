"""QCDart LJ Chart Reports for Qualicheck lot 32609123 (29 Oct–27 Nov 2026).

Mean/SD are the lab values from the first 20 working days (29 Oct–18 Nov,
excluding 8 Nov holiday). October LJ is 29–31 Oct; November is 1–27 Nov.

    python3 "docs/instrument-readings/TMS 30/2026/_assets/generate_lj_lot32609123.py"
"""
from __future__ import annotations

import base64
import json
import statistics
import subprocess
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
OUT = ASSETS.parent
QCDART = ASSETS / "qdart_logo_tight.png"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LAB = json.loads((ASSETS / "lab-mean-sd-lot32609123-d20.json").read_text())
MM = json.loads((ASSETS / "lot32609123-minmax.json").read_text())
PARSED = json.loads((OUT / "_parsed" / "lot32609123.json").read_text())

NEW_LOT, NEW_EXP_LJ = "32609123", "30/04/2028"
COPYRIGHT = "© Copyright 2025 Steller Infomatica. All rights reserved."
ORG = "Noble Diagnostic Centre / Noble Diagnostic Centre DELHI"
ADDR = "WZ 409 C HARI NAGAR NEW DELHI,India,Delhi,Delhi,110064"
CONTACT = "SHIPRA | M: 9511018366"
INSTRUMENT = "Agappe | TMS 30i"
LOT_LINE = f"Agappe | Qualicheck Control | {NEW_LOT} | {NEW_EXP_LJ}"
METHOD = "Clinical Chemistry"
LOT_X0, LOT_X1 = date(2026, 10, 29), date(2026, 11, 27)
HOLIDAYS = {date(2026, 11, 8)}
# Monthly LJ windows for this lot. October is 29–31 only; November is 1–27 skip 8 Nov.
PERIODS = [
    {
        "label": "OCTOBER 2026",
        "out": "QCDart LJ Chart Report - OCTOBER 2026 - Lot 32609123.pdf",
        "start": date(2026, 10, 29),
        "end": date(2026, 10, 31),
        "axis0": date(2026, 10, 1),
        "axis1": date(2026, 10, 31),
    },
    {
        "label": "NOVEMBER 2026",
        "out": "QCDart LJ Chart Report - NOVEMBER 2026.pdf",
        "start": date(2026, 11, 1),
        "end": date(2026, 11, 27),
        "axis0": date(2026, 11, 1),
        "axis1": date(2026, 11, 27),
    },
]

TESTS = [
    ("GLU", "Glucose", "MG/DL"), ("CHOL", "Cholesterol", "MG/DL"),
    ("TGL", "Triglycerides", "MG/DL"), ("HDL-C", "HDL-C", "MG/DL"),
    ("UREA UV", "Urea", "MG/DL"), ("UAC", "Uric Acid", "MG/DL"),
    ("BIL T", "Bilirubin Total", "MG/DL"), ("BIL D", "Bilirubin Direct", "MG/DL"),
    ("SGOT", "SGOT (AST)", "IU/L"), ("SGPT", "SGPT (ALT)", "IU/L"),
    ("ALP IFCC", "ALP", "IU/L"), ("TPR", "Total Protein", "GM/DL"),
    ("ALB", "Albumin", "g/dL"), ("CAL A", "Calcium", "MG/DL"),
    ("GGT", "GGT", "U/L"), ("CRT J", "Creatinine", "MG/DL"),
]
C_RED, C_YEL, C_GRN, C_MEAN = "#E53935", "#FBC02D", "#66BB6A", "#212121"
C_LINE, C_PT, C_PT_EDGE = "#1E88E5", "#81C784", "#43A047"
QCDART_B64 = base64.b64encode(QCDART.read_bytes()).decode()


def fmt_stat(x: float) -> str:
    s3 = f"{x:.3f}"
    if abs(x) >= 1 and s3.endswith("0"):
        return f"{x:.2f}"
    return s3


def fmt_num(x, mean):
    return f"{x:.3f}" if abs(mean) < 1 else f"{x:.2f}"


def cv_pct(values):
    return statistics.stdev(values) / statistics.mean(values) * 100


def x_tick_dates(start, end):
    n = (end - start).days
    if n <= 0:
        return [start]
    idxs = sorted(set(int(round(i * n / 5)) for i in range(6)))
    return [start + timedelta(days=i) for i in idxs]


def svg_chart(points, mean, sd, level_name, n, cv, x_start, x_end, mean_s, sd_s, month_cv,
              mfr_lo=None, mfr_hi=None):
    W, H = 720, 132
    ML, MR, MT, MB = 50, 58, 6, 20
    span = max(sd, abs(mean) * 0.01, 1e-6)
    hi = max([3.5] + [(v - mean) / span + 0.4 for _, v in points])
    lo = max([3.5] + [(mean - v) / span + 0.4 for _, v in points])
    H = round(H + (H - MT - MB) * ((hi + lo) / 7 - 1))
    pw, ph = W - ML - MR, H - MT - MB
    y_min, y_max = mean - lo * span, mean + hi * span

    def yx(v):
        return MT + (y_max - v) / (y_max - y_min) * ph

    def xx(d):
        s = max((x_end - x_start).days, 1)
        return ML + ((d - x_start).days / s) * pw

    levels = [
        (mean + 3 * sd, C_RED, "+3SD", "2.2 2.2"),
        (mean + 2 * sd, C_YEL, "+2SD", "2.2 2.2"),
        (mean + 1 * sd, C_GRN, "+1SD", "2.2 2.2"),
        (mean, C_MEAN, "Mean", None),
        (mean - 1 * sd, C_GRN, "-1SD", "2.2 2.2"),
        (mean - 2 * sd, C_YEL, "-2SD", "2.2 2.2"),
        (mean - 3 * sd, C_RED, "-3SD", "2.2 2.2"),
    ]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    parts.append(
        f'<rect x="{ML}" y="{MT}" width="{pw}" height="{ph}" fill="#fff" stroke="#D6D6D6" stroke-width="1"/>'
    )
    for val, color, lab, dash in levels:
        y = yx(val)
        if dash:
            parts.append(
                f'<line x1="{ML}" y1="{y:.2f}" x2="{ML + pw}" y2="{y:.2f}" '
                f'stroke="{color}" stroke-width="1.15" stroke-dasharray="{dash}"/>'
            )
        else:
            parts.append(
                f'<line x1="{ML}" y1="{y:.2f}" x2="{ML + pw}" y2="{y:.2f}" '
                f'stroke="{color}" stroke-width="1.45"/>'
            )
        parts.append(
            f'<text x="{ML - 5}" y="{y + 3:.1f}" text-anchor="end" '
            f'font-family="Arial,Helvetica,sans-serif" font-size="9.5" fill="#616161">'
            f"{fmt_num(val, mean)}</text>"
        )
        bw, bh = 38, 13
        parts.append(
            f'<rect x="{ML + pw + 5}" y="{y - bh / 2:.2f}" width="{bw}" height="{bh}" '
            f'rx="2.5" ry="2.5" fill="{color}"/>'
        )
        parts.append(
            f'<text x="{ML + pw + 5 + bw / 2}" y="{y + 3.5:.2f}" text-anchor="middle" '
            f'font-family="Arial,Helvetica,sans-serif" font-size="8" font-weight="700" '
            f'fill="#fff">{lab}</text>'
        )
    if points:
        coords = " ".join(f"{xx(d):.2f},{yx(v):.2f}" for d, v in points)
        parts.append(
            f'<polyline points="{coords}" fill="none" stroke="{C_LINE}" '
            f'stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        for d, v in points:
            oor = mfr_lo is not None and mfr_hi is not None and (v < mfr_lo or v > mfr_hi)
            fill, edge = ("#EF9A9A", "#C62828") if oor else (C_PT, C_PT_EDGE)
            parts.append(
                f'<circle cx="{xx(d):.2f}" cy="{yx(v):.2f}" r="3.3" fill="{fill}" '
                f'stroke="{edge}" stroke-width="0.85"/>'
            )
    for t in x_tick_dates(x_start, x_end):
        x = xx(t)
        parts.append(
            f'<line x1="{x:.2f}" y1="{MT + ph}" x2="{x:.2f}" y2="{MT + ph + 3.5}" '
            f'stroke="#9E9E9E" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{x:.2f}" y="{H - 3}" text-anchor="middle" '
            f'font-family="Arial,Helvetica,sans-serif" font-size="9.5" fill="#616161">'
            f'{t.strftime("%d/%m")}</text>'
        )
    hx, hy = ML + pw - 13, MT + 5
    for i in range(3):
        parts.append(
            f'<line x1="{hx}" y1="{hy + i * 3.3}" x2="{hx + 10}" y2="{hy + i * 3.3}" '
            f'stroke="#9E9E9E" stroke-width="1.25" stroke-linecap="round"/>'
        )
    parts.append("</svg>")
    title = (
        f"{level_name} - Mean: {mean_s} | SD: {sd_s} | CV: {cv:.2f} | N: {n}"
        f" | Month CV: {month_cv:.2f}"
    )
    return f'<div class="chart-block"><div class="chart-title">{title}</div>{"".join(parts)}</div>'


CSS = """
@page { size: A4; margin: 10mm 11mm 10mm 11mm; }
* { box-sizing: border-box; }
html, body { margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; color:#212121;
  -webkit-print-color-adjust:exact; print-color-adjust:exact; }
.page { width:188mm; height:277mm; page-break-after:always; position:relative; overflow:hidden; }
.page:last-child { page-break-after:auto; }
.topbar { position:relative; margin-bottom:2px; }
.header-title { text-align:center; font-size:15.5px; font-weight:700; margin:0; padding-top:2px; }
.logo { position:absolute; top:0; right:0; height:18px; width:auto; }
.meta-wrap { position:relative; margin-top:8px; }
.page-num { position:absolute; top:0; right:0; font-size:11px; line-height:1.45; }
.meta { font-size:10px; line-height:1.42; width:calc(100% - 48px); border-collapse:collapse; }
.meta td { vertical-align:top; padding:0; }
.meta .lab { font-weight:700; width:150px; white-space:nowrap; padding-right:8px; }
.meta .val { font-weight:400; }
.charts { margin-top:16px; }
.chart-block { margin-bottom:16px; }
.chart-title { font-size:11.5px; font-weight:700; margin:0 0 3px 0; }
.chart-block svg { display:block; width:100%; height:auto; }
.footer { position:absolute; left:0; right:0; bottom:4mm; }
.signs { display:flex; justify-content:space-between; font-size:11px; margin-bottom:8mm; }
.copy { text-align:center; font-size:9.5px; color:#757575; }
"""

SUMMARY_CSS = """
@page { size: A4 landscape; margin: 10mm 10mm 10mm 10mm; }
* { box-sizing: border-box; }
html, body { margin:0; padding:0; font-family: Arial, Helvetica, sans-serif; color:#212121;
  -webkit-print-color-adjust:exact; print-color-adjust:exact; }
.topbar { position:relative; margin-bottom:6px; }
.header-title { text-align:center; font-size:15.5px; font-weight:700; margin:0; padding-top:2px; }
.logo { position:absolute; top:0; right:0; height:18px; width:auto; }
.meta { font-size:10px; line-height:1.42; border-collapse:collapse; margin-bottom:8px; }
.meta td { padding:0; } .meta .lab { font-weight:700; width:150px; padding-right:8px; }
table.cv { width:100%; border-collapse:collapse; font-size:9.5px; }
table.cv th, table.cv td { border:1px solid #BDBDBD; padding:1.8px 4px; text-align:center; }
table.cv tr.nrow td { background:#FAFAFA; font-weight:700; }
table.cv th { background:#EEEEEE; font-weight:700; }
table.cv td.name { text-align:left; white-space:nowrap; }
table.cv tr.l2 td { border-bottom-color:#757575; }
.note { font-size:9px; color:#616161; margin-top:6px; }
.signs { display:flex; justify-content:space-between; font-size:11px; margin-top:8mm; }
.copy { text-align:center; font-size:9.5px; color:#757575; margin-top:4mm; }
"""


def page_html(page_idx, test_name, unit, rf, rt, svg1, svg2):
    return f"""
<section class="page">
  <div class="topbar">
    <img class="logo" src="data:image/png;base64,{QCDART_B64}" alt="QCDart"/>
    <h1 class="header-title">QCDart LJ Chart Report</h1>
  </div>
  <div class="meta-wrap">
    <div class="page-num">Page {page_idx}</div>
    <table class="meta">
      <tr><td class="lab">Data Range</td><td class="val">From: {rf} To: {rt}</td></tr>
      <tr><td class="lab">Oragnization/Lab name</td><td class="val">{ORG}</td></tr>
      <tr><td class="lab">Lab Address</td><td class="val">{ADDR}</td></tr>
      <tr><td class="lab">Contact</td><td class="val">{CONTACT}</td></tr>
      <tr><td class="lab">QC Lot Information</td><td class="val">{LOT_LINE}</td></tr>
      <tr><td class="lab">Instrument Information</td><td class="val">{INSTRUMENT}</td></tr>
      <tr><td class="lab">Test Information</td><td class="val">{test_name} | {unit} | {METHOD}</td></tr>
    </table>
  </div>
  <div class="charts">{svg1}{svg2}</div>
  <div class="footer">
    <div class="signs"><div>Comments ____________________</div><div>Reviewed by ____________________</div><div>Sign &amp; Date ____________________</div></div>
    <div class="copy">{COPYRIGHT}</div>
  </div>
</section>"""


def summary_html(rows, months, rf, rt):
    n_by_month = {m: {rows[lv][a][m][1] for lv in rows for a in rows[lv]} for m in months}
    uniform = all(len(ns) == 1 for ns in n_by_month.values())
    head = "".join(f"<th>{m[:3].title()} {m[-2:]}</th>" for m in months)
    n_row = (
        "<tr class='nrow'><td colspan='3'>Cumulative N</td>"
        + "".join(f"<td>{next(iter(n_by_month[m]))}</td>" for m in months)
        + "</tr>"
    ) if uniform else ""

    def cell(cv, n):
        return f"<td>{cv:.2f}</td>" if uniform else f"<td>{cv:.2f}<br/><span style='color:#757575'>{n}</span></td>"

    body = []
    for assay, tname, unit in TESTS:
        for lv, lname, cls in (("NORM", "Level 1", ""), ("PATH", "Level 2", "l2")):
            rec = LAB[lv][assay]
            mean, sd = rec["mean"], rec["sd"]
            cells = "".join(cell(*rows[lv][assay][m]) for m in months)
            name = (
                f"<td class='name' rowspan='2'>{tname} <span style='color:#757575'>({unit})</span></td>"
                if lv == "NORM" else ""
            )
            body.append(
                f"<tr class='{cls}'>{name}<td>{lname}</td>"
                f"<td>{sd / mean * 100:.2f}</td>{cells}</tr>"
            )
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'/><style>{SUMMARY_CSS}</style></head><body>
<div class="topbar"><img class="logo" src="data:image/png;base64,{QCDART_B64}" alt="QCDart"/>
<h1 class="header-title">QCDart Cumulative CV Report</h1></div>
<table class="meta">
<tr><td class="lab">Data Range</td><td>From: {rf} To: {rt}</td></tr>
<tr><td class="lab">Oragnization/Lab name</td><td>{ORG}</td></tr>
<tr><td class="lab">QC Lot Information</td><td>{LOT_LINE}</td></tr>
<tr><td class="lab">Instrument Information</td><td>{INSTRUMENT} | {METHOD}</td></tr>
</table>
<table class="cv"><tr><th>Test</th><th>Level</th><th>Fixed CV %</th>{head}</tr>{n_row}{"".join(body)}</table>
<div class="note">Cumulative CV % = SD / mean x 100 of all QC results from {rf} to the end of each month. Fixed CV % is from the first 20 working days of lot {NEW_LOT} (29 Oct–18 Nov 2026, excluding 8 Nov holiday). Points outside the Qualicheck insert range are shown in red.</div>
<div class="signs"><div>Comments ____________________</div><div>Reviewed by ____________________</div><div>Sign &amp; Date ____________________</div></div>
<div class="copy">{COPYRIGHT}</div>
</body></html>"""


def render_pdf(html, out_pdf):
    with tempfile.TemporaryDirectory() as tdir:
        hp = Path(tdir) / "r.html"
        hp.write_text(html, encoding="utf-8")
        tp = Path(tdir) / "o.pdf"
        r = subprocess.run(
            [
                CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={tp}", f"file://{hp}",
            ],
            capture_output=True, text=True,
        )
        if r.returncode or not tp.exists():
            raise RuntimeError(r.stderr[-400:] if r.stderr else "chrome")
        out_pdf.write_bytes(tp.read_bytes())
    print("OK", out_pdf.name)


def load_points():
    merged = {"NORM": {}, "PATH": {}}
    for key, rec in PARSED.items():
        d = datetime.strptime(key, "%Y-%m-%d").date()
        if d < LOT_X0 or d > LOT_X1 or d in HOLIDAYS:
            continue
        for lv in ("NORM", "PATH"):
            merged[lv][d] = {assay: rec[lv][assay]["val"] for assay, _, _ in TESTS}
    return merged


def mean_sd(lv, assay):
    rec = LAB[lv][assay]
    return rec["mean"], rec["sd"], fmt_stat(rec["mean"]), fmt_stat(rec["sd"])


def render_month(merged, period, cum_rows):
    start, end = period["start"], period["end"]
    days = sorted(
        d for d in (set(merged["NORM"]) | set(merged["PATH"]))
        if start <= d <= end and d not in HOLIDAYS
    )
    assert days, period["label"]
    rf, rt = days[0].strftime("%d/%m/%Y"), days[-1].strftime("%d/%m/%Y")
    a0, a1 = period["axis0"], period["axis1"]
    pages = []
    for i, (assay, tname, unit) in enumerate(TESTS, 1):
        svgs = []
        for lv, lname in (("NORM", "Level 1"), ("PATH", "Level 2")):
            mean, sd, mean_s, sd_s = mean_sd(lv, assay)
            pts = [(d, merged[lv][d][assay]) for d in days]
            month_cv = cv_pct([v for _, v in pts])
            cum_rows[lv][assay][period["label"]] = (cv_pct(
                [merged[lv][d][assay] for d in sorted(merged[lv]) if d <= end]
            ), sum(1 for d in merged[lv] if d <= end))
            mfr = MM[lv][assay]
            svgs.append(
                svg_chart(
                    pts, mean, sd, lname, len(pts), sd / mean * 100, a0, a1,
                    mean_s, sd_s, month_cv, mfr["min"], mfr["max"],
                )
            )
        pages.append(page_html(i, tname, unit, rf, rt, svgs[0], svgs[1]))
        print(f"  {period['label']:16} {assay:8} N={len(pts)}")
    html = (
        f"<!DOCTYPE html><html><head><meta charset='utf-8'/><style>{CSS}</style></head>"
        f"<body>{''.join(pages)}</body></html>"
    )
    out = OUT / period["out"]
    render_pdf(html, out)
    return days[0], days[-1]


def main() -> None:
    merged = load_points()
    days = sorted(set(merged["NORM"]) | set(merged["PATH"]))
    assert days[0] == LOT_X0 and days[-1] == LOT_X1, (days[0], days[-1], len(days))
    assert not (HOLIDAYS & set(days)), HOLIDAYS & set(days)
    cum_rows = {"NORM": {a: {} for a, _, _ in TESTS}, "PATH": {a: {} for a, _, _ in TESTS}}
    first, last = None, None
    for period in PERIODS:
        a, b = render_month(merged, period, cum_rows)
        first = first or a
        last = b
    render_pdf(
        summary_html(
            cum_rows,
            [p["label"] for p in PERIODS],
            first.strftime("%d/%m/%Y"),
            last.strftime("%d/%m/%Y"),
        ),
        OUT / f"QCDart Cumulative CV Report - Lot {NEW_LOT}.pdf",
    )
    print("done lot", NEW_LOT)


if __name__ == "__main__":
    main()
