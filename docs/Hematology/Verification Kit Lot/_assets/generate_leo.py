#!/usr/bin/env python3
"""Leo I and Leo II new-lot verification only, dates/lots shifted +2 years.

Each event is the NDC/DI/7.3.2 Page 13 form plus two L-J QC Run pages.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSED = ROOT / "_parsed"
OUT = ROOT / "Leo I and Leo II New Lot Verification 2025-2026.pdf"
OUT_OCT = ROOT / "Leo I and Leo II October 2026.pdf"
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
        events_path=PARSED / "events.json",
        years=2,
        kits={"Leo I", "Leo II"},
        newest_first=False,
    )
    lotver.main(out_pdf=OUT, **kwargs)
    _copy(OUT)
    lotver.main(out_pdf=OUT_OCT, months={(2026, 10)}, **kwargs)
    _copy(OUT_OCT)


if __name__ == "__main__":
    main()
