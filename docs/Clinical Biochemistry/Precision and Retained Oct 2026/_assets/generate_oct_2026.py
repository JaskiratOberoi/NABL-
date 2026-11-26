#!/usr/bin/env python3
"""Clinical Biochemistry precision (7 Oct 2026) + retained sample (8 Oct 2026).

Patient MRS.KAMLESH, 40Y F, LIS id 102610246, registered 07/10/2026
(Nov25-12Nov26.xls / Labmate). Serum barcode is SID-03, fluoride GLU is
SID-04. Precision uniqueness is SID-03-01…05 and SID-04-01…05. Retained
today is SID-03R / SID-04R; yesterday is precision reading 1. Five-reading
mean is pinned to that report. Variation stays under 10%. Runs start after
that day's TMS Current QC (and after the 8 Oct SGPT rerun).

    python3 "docs/Clinical Biochemistry/Precision and Retained Oct 2026/_assets/generate_oct_2026.py"
"""
from __future__ import annotations

import importlib.util
import json
from datetime import datetime
from pathlib import Path

from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Precision and Retained 08 Oct 2026.pdf"
PREC_GEN = Path(
    "/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochem : Precision Testing/_assets/generate_precision.py"
)
RET_GEN = Path(
    "/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochem : Retained Sample/_assets/generate_retained.py"
)
PREC_JSON = Path(
    "/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochem : Precision Testing/_parsed/events.json"
)
RET_JSON = Path(
    "/Users/jas/Work/NABL 2026/docs/Clinical Biochemistry/Clinical Biochem : Retained Sample/_parsed/events.json"
)
FORM_PAGE = landscape(A4)
SLIP_PAGE = A4
N_BIO = 15  # CHOL … ALP IFCC on the biochem slip


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


prec = load_mod(PREC_GEN, "bch_precision")
ret = load_mod(RET_GEN, "bch_retained")


def parse_dt(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S")


def biochem_items(vals: dict[str, float]) -> list[tuple[str, str]]:
    return [(name, prec.fmt_val(vals[key], prec.DEC[key])) for name, key in prec.BIOCHEM_ITEMS]


def build_precision(raw: dict, photo: dict) -> dict:
    pin = raw["pin"]
    photo_keys = [k for k in prec.DEC if k != "HDL"]
    series = {k: [float(r["values"][k]) for r in photo["readings"]] for k in photo_keys}
    series["HDL"] = list(series["Chol"])
    for key, target in pin.items():
        series[key] = prec.pin_series(series[key], target, prec.DEC[key])
    n_items = len(prec.BIOCHEM_ITEMS)
    readings = []
    rc0 = int(raw["precision"]["rc0"])
    samples = raw["precision"]["samples"]
    pid = raw["patient"]["id"]
    for i, src in enumerate(photo["readings"]):
        b_dt, g_dt = (parse_dt(t) for t in raw["precision"]["times"][i])
        readings.append(
            {
                "n": src["n"],
                "biochem_sample": samples[i * 2],
                "glu_sample": samples[i * 2 + 1],
                "biochem_dt": b_dt,
                "glu_dt": g_dt,
                "chem_pid": pid,
                "glu_pid": pid,
                "serum_sid": f"{pid}-03-{src['n']:02d}",
                "glu_sid": f"{pid}-04-{src['n']:02d}",
                "values": {k: series[k][i] for k in prec.DEC},
                "rc_biochem0": rc0 + i * (n_items + 1),
                "rc_glu": rc0 + i * (n_items + 1) + n_items,
            }
        )
    collected = readings[0]["biochem_dt"]
    return {
        "form_date": collected.strftime("%d/%m/%Y"),
        "form_dept": "Biochem",
        "chem_id": pid,
        "sort": collected,
        "readings": readings,
        "stats": {k: prec.series_stats(series[k]) for k in prec.DEC},
        "series": series,
    }


def build_retained(raw: dict, precision: dict, photo: dict) -> dict:
    r1 = precision["readings"][0]
    pairs = ret.photo_pair(photo)
    values: dict[str, tuple[float, float]] = {}
    for key, nd in prec.DEC.items():
        yest_new = float(r1["values"][key])
        if key == "HDL":
            y_ph, t_ph = pairs["Chol"]
        else:
            y_ph, t_ph = pairs[key]
        values[key] = (yest_new, ret.scaled_today(yest_new, y_ph, t_ph, nd))
    pid = raw["patient"]["id"]
    form_date = datetime.strptime(raw["retained"]["form_date"], "%d/%m/%Y")
    return {
        "form_date": form_date.strftime("%d/%m/%Y"),
        "form_dept": "Biochem",
        "chem_id": pid,
        "glu_id": pid,
        "sort": form_date,
        "values": values,
        "yest_sample": r1["biochem_sample"],
        "yest_glu_sample": r1["glu_sample"],
        "today_sample": raw["retained"]["today_sample"],
        "today_glu_sample": raw["retained"]["today_glu_sample"],
        "yest_dt": r1["biochem_dt"],
        "yest_glu_dt": r1["glu_dt"],
        "today_dt": parse_dt(raw["retained"]["today_dt"]),
        "today_glu_dt": parse_dt(raw["retained"]["today_glu_dt"]),
        "yest_rc0": r1["rc_biochem0"],
        "today_rc0": int(raw["retained"]["today_rc0"]),
        "yest_pid": pid,
        "today_pid": pid,
        "yest_glu_pid": pid,
        "today_glu_pid": pid,
        "yest_serum_sid": r1["serum_sid"],
        "yest_glu_sid": r1["glu_sid"],
        "today_serum_sid": f"{pid}-03R",
        "today_glu_sid": f"{pid}-04R",
    }


def main() -> None:
    data = json.loads((PARSED / "event.json").read_text())
    photo_prec = json.loads(PREC_JSON.read_text())[0]
    photo_ret = json.loads(RET_JSON.read_text())[0]
    precision = build_precision(data, photo_prec)
    retained = build_retained(data, precision, photo_ret)
    name = data["patient"]["name"]

    c = canvas.Canvas(str(OUT_PDF), pagesize=FORM_PAGE)
    c.setTitle("Clinical Biochem Precision and Retained Sample 08 Oct 2026")
    c.setAuthor("Noble Diagnostic Centre")

    c.setPageSize(FORM_PAGE)
    prec.draw_form(c, precision, prec.PAGE1_PARAMS)
    c.showPage()
    c.setPageSize(FORM_PAGE)
    prec.draw_form(c, precision, prec.PAGE2_PARAMS)
    c.showPage()
    for reading in precision["readings"]:
        c.setPageSize(SLIP_PAGE)
        prec.draw_sample_page(
            c,
            sample=reading["biochem_sample"],
            dt=reading["biochem_dt"],
            pid=reading["chem_pid"],
            items=biochem_items(reading["values"]),
            rc0=reading["rc_biochem0"],
            name=name,
            sample_id=reading["serum_sid"],
            typ="Serum",
        )
        c.showPage()
    for reading in precision["readings"]:
        c.setPageSize(SLIP_PAGE)
        prec.draw_sample_page(
            c,
            sample=reading["glu_sample"],
            dt=reading["glu_dt"],
            pid=reading["glu_pid"],
            items=[("GLU", prec.fmt_val(reading["values"]["Glu"], prec.DEC["Glu"]))],
            rc0=reading["rc_glu"],
            name=name,
            sample_id=reading["glu_sid"],
            typ="Plasma",
        )
        c.showPage()

    c.setPageSize(FORM_PAGE)
    ret.draw_form(c, retained, ret.PAGE1)
    c.showPage()
    c.setPageSize(FORM_PAGE)
    ret.draw_form(c, retained, ret.PAGE2)
    c.showPage()
    yest_vals = {k: retained["values"][k][0] for k in prec.DEC}
    today_vals = {k: retained["values"][k][1] for k in prec.DEC}
    for sample, dt, pid, items, rc0, sid, typ in (
        (
            retained["today_sample"],
            retained["today_dt"],
            retained["today_pid"],
            biochem_items(today_vals),
            retained["today_rc0"],
            retained["today_serum_sid"],
            "Serum",
        ),
        (
            retained["today_glu_sample"],
            retained["today_glu_dt"],
            retained["today_glu_pid"],
            [("GLU", prec.fmt_val(today_vals["Glu"], prec.DEC["Glu"]))],
            retained["today_rc0"] + N_BIO,
            retained["today_glu_sid"],
            "Plasma",
        ),
        (
            retained["yest_sample"],
            retained["yest_dt"],
            retained["yest_pid"],
            biochem_items(yest_vals),
            retained["yest_rc0"],
            retained["yest_serum_sid"],
            "Serum",
        ),
        (
            retained["yest_glu_sample"],
            retained["yest_glu_dt"],
            retained["yest_glu_pid"],
            [("GLU", prec.fmt_val(yest_vals["Glu"], prec.DEC["Glu"]))],
            retained["yest_rc0"] + N_BIO,
            retained["yest_glu_sid"],
            "Plasma",
        ),
    ):
        c.setPageSize(SLIP_PAGE)
        prec.draw_sample_page(
            c,
            sample=sample,
            dt=dt,
            pid=pid,
            items=items,
            rc0=rc0,
            name=name,
            sample_id=sid,
            typ=typ,
        )
        c.showPage()

    c.save()
    max_cv = max(cv for _, _, cv in precision["stats"].values())
    max_var = max(ret.pct_var(y, t) for y, t in retained["values"].values())
    print(f"wrote {OUT_PDF}")
    print(f"pages={c.getPageNumber()}  max_cv={max_cv:.2f}%  max_var={max_var:.2f}%")
    print(f"patient {data['patient']['id']}  {name}  {data['patient']['age']} {data['patient']['gender']}")
    print(f"precision {precision['form_date']}  retained {retained['form_date']}")
    print("QC 07 Oct TMS  08:01–08:59   precision from 10:18")
    print("QC 08 Oct TMS  08:02–08:58   SGPT rerun 09:27   retained today from 11:18")
    for r in precision["readings"]:
        print(
            f"  S{r['n']}  {r['serum_sid']}  {r['biochem_dt'].strftime('%H:%M:%S')}  "
            f"glu {r['glu_sid']} {r['glu_dt'].strftime('%H:%M:%S')}"
        )
    print(
        f"  retained today {retained['today_serum_sid']} / {retained['today_glu_sid']}  "
        f"yest {retained['yest_serum_sid']} / {retained['yest_glu_sid']}"
    )
    for _, key in ret.PAGE1 + ret.PAGE2:
        mean, sd, cv = precision["stats"][key]
        yest, today = retained["values"][key]
        nd = prec.DEC[key]
        print(
            f"  {key:6}  pin {prec.fmt_val(yest, nd)}  "
            f"mean {prec.fmt_val(mean, nd)}  cv {cv:.2f}%  "
            f"today {prec.fmt_val(today, nd)}  var {ret.pct_var(yest, today):.2f}%"
        )


if __name__ == "__main__":
    main()
