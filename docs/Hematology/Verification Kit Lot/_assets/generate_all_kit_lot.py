#!/usr/bin/env python3
"""Haematology new-lot kit verification (Diluent, LH Lyse, Leo I, Leo II).

Photo dates/lots shifted +2 years. Each event is the NDC/DI/7.3.2 Page 13 form
plus two L-J QC Run pages. QC-lot days stay in Lot Verification 2026.pdf.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT = ROOT / "Kit Lot Verification 2025-2026.pdf"
HEMAT_NEW = ROOT.parent / "Hemat-new"

_spec = importlib.util.spec_from_file_location(
    "lotver", Path(__file__).with_name("generate_lot_verification.py")
)
lotver = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
sys.modules["lotver"] = lotver
_spec.loader.exec_module(lotver)


def main() -> None:
    lotver.main(
        events_path=PARSED / "events.json",
        out_pdf=OUT,
        years=2,
        kits={"Diluent", "LH Lyse", "Leo I", "Leo II"},
        newest_first=False,
    )
    HEMAT_NEW.mkdir(parents=True, exist_ok=True)
    dest = HEMAT_NEW / OUT.name
    shutil.copy2(OUT, dest)
    print(f"copied {dest}")


if __name__ == "__main__":
    main()
