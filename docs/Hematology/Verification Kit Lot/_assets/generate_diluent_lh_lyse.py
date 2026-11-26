#!/usr/bin/env python3
"""Diluent and LH Lyse new-lot verification, dates/lots shifted +2 years.

Photo binder (Issue III/IV) is rebuilt on NDC/DI/7.3.2 Page 13 Issue IV.
Each event is the verification form plus two L-J QC Run pages (old kit, new kit).
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT = ROOT / "Diluent and LH Lyse New Lot Verification 2025-2026.pdf"
OUT_NOV = ROOT / "Diluent and LH Lyse November 2026.pdf"
HEMAT_NEW = ROOT.parent / "Hemat-new"

_spec = importlib.util.spec_from_file_location(
    "lotver", Path(__file__).with_name("generate_lot_verification.py")
)
lotver = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
sys.modules["lotver"] = lotver
_spec.loader.exec_module(lotver)


def _copy(src: Path) -> None:
    HEMAT_NEW.mkdir(parents=True, exist_ok=True)
    dest = HEMAT_NEW / src.name
    shutil.copy2(src, dest)
    print(f"copied {dest}")


def main() -> None:
    kwargs = dict(
        events_path=PARSED / "events_diluent_lh_lyse.json",
        years=2,
        newest_first=False,
    )
    lotver.main(out_pdf=OUT, **kwargs)
    _copy(OUT)
    lotver.main(out_pdf=OUT_NOV, months={(2026, 11)}, **kwargs)
    _copy(OUT_NOV)


if __name__ == "__main__":
    main()
