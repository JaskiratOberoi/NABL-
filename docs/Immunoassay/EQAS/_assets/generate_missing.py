#!/usr/bin/env python3
"""Maglumi X3 EQAS Sample Result Reports for months missing from the CMC pack.

CMC monthly sheets exist for Feb, Mar, May, Jun, Jul, Aug, Sep 2026.
This fills January, April and October 2026 (1 day before result-entered
20th; after that day's IQC and any same-day calibration). November is
not due yet (entered ~20 Nov).

    python3 "docs/Immunoassay/EQAS/_assets/generate_missing.py"
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Maglumi EQAS Sample Jan Apr Oct 2026.pdf"
SRC = Path(__file__).resolve().parent / "generate_eqas.py"


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    eq = load_mod(SRC, "ia_eqas")
    events = json.loads((PARSED / "missing.json").read_text())
    pages = eq.build_pages(events)
    eq.write_pdf(OUT_PDF, "Immunoassay Maglumi EQAS Sample Jan Apr Oct 2026", pages)


if __name__ == "__main__":
    main()
