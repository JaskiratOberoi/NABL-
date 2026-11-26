#!/usr/bin/env python3
"""Build SQL Server 2005 script: BC2611B L/N/H on File 1/2/3 plus pack L-J runs.

RefLimit values come from the CE insert (BC-5380 block).
QcLjRecord rows are the printed-pack BC2611B runs (File 67/68/69 remapped
to 1/2/3) so Settings/Run are not blank.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS.parent / "_db-backup"
payload = json.loads((ROOT / "dry-run" / "proposed-inserts.json").read_text())
OUT = ROOT / "NDC_BC5380_QCLJ_Files_1_2_3_BC2611B.sql"

FILE_MAP = {"67": "1", "68": "2", "69": "3"}
IN_LIST = "'1','2','3'"

SCALE = {
    "WBC": 100,
    "Neu#": 100,
    "Lym#": 100,
    "Mon#": 100,
    "Eos#": 100,
    "Bas#": 100,
    "Neu%": 10,
    "Lym%": 10,
    "Mon%": 10,
    "Eos%": 10,
    "Bas%": 10,
    "RBC": 100,
    "HGB": 10,
    "HCT": 10,
    "MCV": 10,
    "MCH": 10,
    "MCHC": 10,
    "RDW-CV": 10,
    "RDW-SD": 10,
    "PLT": 1,
    "MPV": 10,
    "PDW": 10,
    "PCT": 1000,
}
COL = {
    "WBC": "WBC",
    "Neu#": "Neu#",
    "Lym#": "Lym#",
    "Mon#": "Mon#",
    "Eos#": "Eos#",
    "Bas#": "Bas#",
    "Neu%": "Neu_Percent",
    "Lym%": "Lym_Percent",
    "Mon%": "Mon_Percent",
    "Eos%": "Eos_Percent",
    "Bas%": "Bas_Percent",
    "RBC": "RBC",
    "HGB": "HGB",
    "HCT": "HCT",
    "MCV": "MCV",
    "MCH": "MCH",
    "MCHC": "MCHC",
    "RDW-CV": "RDW_CV",
    "RDW-SD": "RDW_SD",
    "PLT": "PLT",
    "MPV": "MPV",
    "PDW": "PDW",
    "PCT": "PCT",
}
ASSAY_ORDER = [
    "WBC",
    "Bas#",
    "Bas%",
    "Neu#",
    "Neu%",
    "Eos#",
    "Eos%",
    "Lym#",
    "Lym%",
    "Mon#",
    "Mon%",
    "RBC",
    "HGB",
    "MCV",
    "MCH",
    "MCHC",
    "RDW-CV",
    "RDW-SD",
    "HCT",
    "PLT",
    "MPV",
    "PDW",
    "PCT",
]
HIDDEN = (
    "ALY#",
    "ALY_Percent",
    "LIC#",
    "LIC_Percent",
    "GRAN_X",
    "GRAN_Y",
    "GRAN_YW",
    "WBC_MCV",
)

# BC-5380 / BC-5180 block, BC-5D BC2611B CE insert, exp 2027-01-10
FILES = [
    (
        "1",
        "BC2611BL",
        0,
        "Low",
        {
            "WBC": (3.15, 0.50),
            "Neu#": (1.64, 0.40),
            "Lym#": (1.20, 0.40),
            "Mon#": (0.10, 0.30),
            "Eos#": (0.21, 0.20),
            "Bas#": (1.67, 0.35),
            "Neu%": (51.8, 12.0),
            "Lym%": (38.1, 9.0),
            "Mon%": (3.3, 5.0),
            "Eos%": (6.8, 5.5),
            "Bas%": (53.0, 10.0),
            "RBC": (2.35, 0.18),
            "HGB": (5.9, 0.5),
            "HCT": (20.0, 2.0),
            "MCV": (85.0, 5.0),
            "MCH": (26.4, 2.5),
            "MCHC": (31.0, 3.0),
            "RDW-CV": (16.9, 3.0),
            "RDW-SD": (60.1, 10.0),
            "PLT": (39, 20),
            "MPV": (8.6, 3.0),
            "PDW": (16.4, 3.0),
            "PCT": (0.034, 0.050),
        },
    ),
    (
        "2",
        "BC2611BN",
        1,
        "Normal",
        {
            "WBC": (7.31, 1.00),
            "Neu#": (4.42, 0.98),
            "Lym#": (2.23, 0.75),
            "Mon#": (0.09, 0.65),
            "Eos#": (0.57, 0.65),
            "Bas#": (4.66, 0.80),
            "Neu%": (60.5, 12.0),
            "Lym%": (30.5, 9.0),
            "Mon%": (1.2, 6.0),
            "Eos%": (7.8, 6.5),
            "Bas%": (63.7, 10.0),
            "RBC": (4.07, 0.24),
            "HGB": (12.0, 0.6),
            "HCT": (38.9, 3.0),
            "MCV": (95.6, 5.0),
            "MCH": (29.5, 2.5),
            "MCHC": (30.8, 3.0),
            "RDW-CV": (14.6, 3.0),
            "RDW-SD": (58.1, 10.0),
            "PLT": (245, 40),
            "MPV": (8.6, 3.0),
            "PDW": (16.1, 3.0),
            "PCT": (0.211, 0.100),
        },
    ),
    (
        "3",
        "BC2611BH",
        2,
        "High",
        {
            "WBC": (17.02, 2.50),
            "Neu#": (11.15, 2.15),
            "Lym#": (3.40, 1.60),
            "Mon#": (0.41, 1.10),
            "Eos#": (2.06, 1.40),
            "Bas#": (13.07, 1.70),
            "Neu%": (65.5, 12.0),
            "Lym%": (20.0, 9.0),
            "Mon%": (2.4, 6.0),
            "Eos%": (12.1, 8.0),
            "Bas%": (76.8, 10.0),
            "RBC": (5.00, 0.30),
            "HGB": (15.4, 0.8),
            "HCT": (51.7, 4.0),
            "MCV": (103.3, 5.0),
            "MCH": (31.8, 2.5),
            "MCHC": (30.8, 3.0),
            "RDW-CV": (14.2, 3.0),
            "RDW-SD": (60.8, 12.0),
            "PLT": (494, 60),
            "MPV": (9.0, 3.0),
            "PDW": (16.1, 3.0),
            "PCT": (0.445, 0.200),
        },
    ),
]

REC_COLS = [
    "FileNo",
    "Operator",
    "IsCounting",
    "QcDateTime",
    "QcTime",
    "LoseCtrlCode",
    "LoseCtrlReason",
    "NewBottle",
    "WBC",
    "Bas#",
    "Bas_Percent",
    "Neu#",
    "Neu_Percent",
    "Eos#",
    "Eos_Percent",
    "Lym#",
    "Lym_Percent",
    "Mon#",
    "Mon_Percent",
    "RBC",
    "HGB",
    "MCV",
    "MCH",
    "MCHC",
    "RDW_CV",
    "RDW_SD",
    "HCT",
    "PLT",
    "MPV",
    "PDW",
    "PCT",
    "GRAN_X",
    "GRAN_Y",
    "GRAN_YW",
    "TestSeq",
    "InstrumentSN",
]


def enc(name: str, val: float) -> int:
    return int(round(float(val) * SCALE[name]))


def ident(name: str) -> str:
    return f"[{name}]"


def lit(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return str(v)
    return "N'" + str(v).replace("'", "''") + "'"


def main() -> None:
    records = []
    for rec in payload["records"]:
        src = str(rec["FileNo"])
        if src not in FILE_MAP:
            continue
        row = dict(rec)
        row["FileNo"] = FILE_MAP[src]
        records.append(row)
    by_file = Counter(r["FileNo"] for r in records)
    expected = {"1": 47, "2": 47, "3": 30}
    if dict(by_file) != expected:
        raise SystemExit(f"unexpected counts {dict(by_file)}")
    first = min(r["QcDateTime"] for r in records)
    last = max(r["QcDateTime"] for r in records)
    n = len(records)

    rec_col_sql = ", ".join(ident(c) for c in REC_COLS)
    union_expected = " UNION ALL ".join(
        f"SELECT '{f}' FileNo, {expected[f]} expected" for f in ("1", "2", "3")
    )

    parts: list[str] = []
    parts.append(
        f"""/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
Put BC2611B L / N / H on File 1 / 2 / 3, with the printed L-J runs.

Source:
  Assay insert BC-5D_BC2611B_CE_2026-07-30 (AS904 Rev.012) page 2
  instrument block BC-5380, BC-5180. Lot exp 2027-01-10.
  Runs = pack File 67/68/69 remapped to 1/2/3
  ({n} points, {first[:10]} to {last[:10]}).

SQL Server 2005 rules (same as Files_61_69.sql):
  - one INSERT per row (no multi-row VALUES lists)
  - DECLARE then SET / SELECT (no DECLARE @x int = 1)
  - CONVERT, not TRY_CONVERT

Settings File No list is hardcoded 1-60. Files 61-69 stay in SQL and
work on the Run tab, but Settings will never list them. This script
puts the current lot + L-J points on the first three Settings slots
so File 1/2/3 do not open blank.

Does NOT touch File 4-69.
Old File 1-3 rows (BC2409 / leftovers) are backed up then replaced.

Close the analyser, then Execute in SSMS Express against BC5300DataBase.

Expected after a successful run
  File 1 BC2611BL Low    {expected['1']} rows  WBC 3.15 +/- 0.50
  File 2 BC2611BN Normal {expected['2']} rows  WBC 7.31 +/- 1.00
  File 3 BC2611BH High   {expected['3']} rows  WBC 17.02 +/- 2.50
  Total records File 1-3 = {n}
*/

USE [BC5300DataBase];
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

IF DB_NAME() <> N'BC5300DataBase'
BEGIN
    RAISERROR('Wrong database - expected BC5300DataBase', 16, 1);
    RETURN;
END

PRINT '--- backup File 1-3 only ---';

IF OBJECT_ID(N'dbo.QcLjRecord_F123_20261124', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRecord_F123_20261124
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) IN ({IN_LIST});
    PRINT 'Copied File 1-3 QcLjRecord -> dbo.QcLjRecord_F123_20261124  rows=' + CONVERT(varchar(12), @@ROWCOUNT);
END
ELSE
    PRINT 'dbo.QcLjRecord_F123_20261124 already present - left unchanged';

IF OBJECT_ID(N'dbo.QcLjRefLimit_F123_20261124', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRefLimit_F123_20261124
    FROM dbo.QcLjRefLimit
    WHERE RTRIM(FileNo) IN ({IN_LIST});
    PRINT 'Copied File 1-3 QcLjRefLimit -> dbo.QcLjRefLimit_F123_20261124  rows=' + CONVERT(varchar(12), @@ROWCOUNT);
END
ELSE
    PRINT 'dbo.QcLjRefLimit_F123_20261124 already present - left unchanged';
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

IF DB_NAME() <> N'BC5300DataBase'
BEGIN
    RAISERROR('Wrong database - expected BC5300DataBase', 16, 1);
    RETURN;
END

BEGIN TRY
    BEGIN TRANSACTION;

    PRINT '--- delete live QcLjRecord File 1-3 ---';
    DELETE FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) IN ({IN_LIST});
    PRINT 'Deleted ' + CONVERT(varchar(12), @@ROWCOUNT) + ' record(s)';

    PRINT '--- update QcLjRefLimit File 1-3 from BC2611B insert ---';
""".rstrip()
    )

    for fno, lot, level, lname, assays in FILES:
        assigns = [
            f"            [LotNo] = N'{lot}'",
            "            [ValidDate] = N'2027-01-10 23:59:59'",
            "            [BloodMode] = 0",
            f"            [QcLevel] = {level}",
            "            [Setter] = N'MU'",
            "            [OpenScanner] = 0",
            "            [CalType] = 0",
            "            [CalRange] = 0",
            "            [HasSet_Flag] = 1",
            "            [HasData_Flag] = 1",
            "            [HasDoLjAfterSetSampleID] = 0",
            "            [NotPromptOnFull] = 0",
        ]
        for name in ASSAY_ORDER:
            tgt, lim = assays[name]
            col = COL[name]
            assigns.append(f"            [{col}_Ref] = {enc(name, tgt)}")
            assigns.append(f"            [{col}_Limit] = {enc(name, lim)}")
        for hidden in HIDDEN:
            assigns.append(f"            [{hidden}_Ref] = -1")
            assigns.append(f"            [{hidden}_Limit] = -1")
        assigns.append("            [ModifiedDataTime] = GETDATE()")
        wbc_t, wbc_l = assays["WBC"]
        parts.append(
            f"""
    IF NOT EXISTS (SELECT 1 FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '{fno}')
    BEGIN
        RAISERROR('File {fno} is missing from QcLjRefLimit - Settings slot not found', 16, 1);
    END

    UPDATE dbo.QcLjRefLimit SET
{',\n'.join(assigns)}
    WHERE RTRIM(FileNo) = '{fno}';
    PRINT 'Updated RefLimit File {fno} {lot} {lname}  WBC {wbc_t} +/- {wbc_l}';
""".rstrip()
        )

    parts.append(
        """
    PRINT '--- insert QcLjRecord File 1-3 (BC2611B pack runs) ---';
    DECLARE @base int;
    SELECT @base = ISNULL(MAX(TestSeq), 0) FROM dbo.QcLjRecord;
""".rstrip()
    )

    for i, rec in enumerate(records, 1):
        vals = []
        for c in REC_COLS:
            if c == "TestSeq":
                vals.append(f"@base + {i}")
            else:
                vals.append(lit(rec.get(c)))
        parts.append(
            "    INSERT INTO dbo.QcLjRecord ("
            + rec_col_sql
            + ") VALUES ("
            + ", ".join(vals)
            + ");"
        )
        if i % 50 == 0 or i == n:
            parts.append(f"    PRINT 'Inserted records through {i}';")

    parts.append(
        f"""
    PRINT '--- SampleID = ID ---';
    UPDATE r SET SampleID = r.ID
    FROM dbo.QcLjRecord r
    WHERE RTRIM(r.FileNo) IN ({IN_LIST})
      AND r.SampleID IS NULL;
    PRINT 'SampleID updated ' + CONVERT(varchar(12), @@ROWCOUNT);

    DECLARE @lot1 nvarchar(20);
    DECLARE @lot2 nvarchar(20);
    DECLARE @lot3 nvarchar(20);
    DECLARE @nrec int;
    DECLARE @n1 int;
    DECLARE @n2 int;
    DECLARE @n3 int;
    DECLARE @wbc int;
    DECLARE @hgb int;

    SELECT @lot1 = RTRIM(LotNo) FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '1';
    SELECT @lot2 = RTRIM(LotNo) FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '2';
    SELECT @lot3 = RTRIM(LotNo) FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '3';
    SELECT @nrec = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) IN ({IN_LIST});
    SELECT @n1 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '1';
    SELECT @n2 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '2';
    SELECT @n3 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '3';
    SELECT @wbc = WBC_Ref, @hgb = HGB_Ref FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '1';

    IF @lot1 <> N'BC2611BL' OR @lot2 <> N'BC2611BN' OR @lot3 <> N'BC2611BH'
    BEGIN
        RAISERROR('Lot numbers on File 1-3 are not BC2611B L/N/H', 16, 1);
    END
    IF @nrec <> {n} OR @n1 <> {expected['1']} OR @n2 <> {expected['2']} OR @n3 <> {expected['3']}
    BEGIN
        RAISERROR('File 1-3 row counts failed: total=%d (1=%d 2=%d 3=%d), expected {n} ({expected['1']}/{expected['2']}/{expected['3']})', 16, 1, @nrec, @n1, @n2, @n3);
    END
    IF @wbc <> 315 OR @hgb <> 59
    BEGIN
        RAISERROR('File 1 WBC/HGB Ref failed: WBC=%d HGB=%d (expected 315 / 59)', 16, 1, @wbc, @hgb);
    END

    IF EXISTS (
        SELECT e.FileNo
        FROM ({union_expected}) e
        LEFT JOIN (
            SELECT RTRIM(FileNo) FileNo, COUNT(*) n
            FROM dbo.QcLjRecord
            WHERE RTRIM(FileNo) IN ({IN_LIST})
            GROUP BY RTRIM(FileNo)
        ) a ON a.FileNo = e.FileNo
        WHERE ISNULL(a.n, 0) <> e.expected
    )
    BEGIN
        RAISERROR('Per-file row counts do not match the BC2611B pack', 16, 1);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - File 1/2/3 = BC2611BL/BN/BH. Records=' + CONVERT(varchar(12), @nrec);
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'ROLLED BACK - File 1-3 unchanged.';
    PRINT 'Backups dbo.QcLjRecord_F123_20261124 and dbo.QcLjRefLimit_F123_20261124 are still there.';
    DECLARE @errmsg nvarchar(4000);
    DECLARE @errsev int;
    DECLARE @errstate int;
    SET @errmsg = ERROR_MESSAGE();
    SET @errsev = ERROR_SEVERITY();
    SET @errstate = ERROR_STATE();
    RAISERROR(@errmsg, @errsev, @errstate);
END CATCH
GO

PRINT '--- verification ---';
SELECT RTRIM(FileNo) AS FileNo, RTRIM(LotNo) AS LotNo, QcLevel, ValidDate,
       WBC_Ref, WBC_Limit, HGB_Ref, HGB_Limit, PLT_Ref, PLT_Limit,
       HasSet_Flag, HasData_Flag
FROM dbo.QcLjRefLimit
WHERE RTRIM(FileNo) IN ({IN_LIST})
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT RTRIM(FileNo) AS FileNo, COUNT(*) AS n, MIN(QcDateTime) AS first_run, MAX(QcDateTime) AS last_run
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ({IN_LIST})
GROUP BY RTRIM(FileNo)
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT COUNT(*) AS records_1_2_3
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ({IN_LIST});

/*
===== REVERT File 1-3 only =====
USE [BC5300DataBase];
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRANSACTION;

DELETE FROM dbo.QcLjRecord WHERE RTRIM(FileNo) IN ('1','2','3');
SET IDENTITY_INSERT dbo.QcLjRecord ON;
INSERT INTO dbo.QcLjRecord
SELECT * FROM dbo.QcLjRecord_F123_20261124;
SET IDENTITY_INSERT dbo.QcLjRecord OFF;

DELETE FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) IN ('1','2','3');
SET IDENTITY_INSERT dbo.QcLjRefLimit ON;
INSERT INTO dbo.QcLjRefLimit
SELECT * FROM dbo.QcLjRefLimit_F123_20261124;
SET IDENTITY_INSERT dbo.QcLjRefLimit OFF;

COMMIT TRANSACTION;
*/
"""
    )

    text = "\n".join(parts).rstrip() + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"records {n} by_file {dict(sorted(by_file.items()))}")
    print(f"range {first} .. {last}")
    print("bytes", OUT.stat().st_size)


if __name__ == "__main__":
    main()
