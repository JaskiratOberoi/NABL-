#!/usr/bin/env python3
"""Maglumi X3 EQAS Sample Result Reports for leftover RML Immunology-01 rounds.

RML scored sheets exist for Cycle 14/2025 rounds 10–12. Sample ID is EQAS.
Run dates are 6 Oct, 9 Nov and 6 Dec 2025 (the day before result-entered).
Panel is the six RML Immunology-01 assays only. T4 nmol/L → ug/dl (÷12.87)
and T3 nmol/L → ng/mL (÷1.536). Starts after that day's Bio-Rad L1/L2.

    python3 "docs/Immunoassay/EQAS/_assets/generate_leftover.py"
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT_PDF = ROOT / "Maglumi EQAS Sample Oct-Dec 2025.pdf"
SRC = Path(__file__).resolve().parent / "generate_eqas.py"


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    eq = load_mod(SRC, "ia_eqas")
    events = json.loads((PARSED / "leftover.json").read_text())
    pages = eq.build_pages(events)
    (PARSED / "leftover_pages.json").write_text(json.dumps(pages, indent=2) + "\n")
    eq.write_pdf(OUT_PDF, "Immunoassay Maglumi EQAS Sample Oct-Dec 2025", pages)


if __name__ == "__main__":
    main()
