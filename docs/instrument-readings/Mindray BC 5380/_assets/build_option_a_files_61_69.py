#!/usr/bin/env python3
"""Build one SQL Server 2005 script: open Mindray L-J File Nos 61-69.

Does not talk to the analyser. Does not touch File 1-60.

SQL Server 2005 rules learned from the 16 Oct USB run
(NDC_BC5380_QCLJ_Files_43_63.sql):
  - no multi-row INSERT ... VALUES (row), (row)
  - no DECLARE @x int = 1  (DECLARE then SET / SELECT)
  - no TRY_CONVERT (2005 has CONVERT)
  - omit IDENTITY columns
  - one INSERT per QcLjRecord row
  - TestSeq = @base + n after SELECT @base = MAX(TestSeq)
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS.parent / "_db-backup"
payload = json.loads((ROOT / "dry-run" / "proposed-inserts.json").read_text())

FILE_NOS = [str(n) for n in range(61, 70)]
IN_LIST = ",".join(f"'{n}'" for n in FILE_NOS)
OUT = ROOT / "NDC_BC5380_QCLJ_Files_61_69.sql"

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

LIM_SET_COLS = [
    "LotNo",
    "ValidDate",
    "BloodMode",
    "QcLevel",
    "Setter",
    "OpenScanner",
    "CalType",
    "CalRange",
    "HasSet_Flag",
    "HasData_Flag",
    "HasDoLjAfterSetSampleID",
    "NotPromptOnFull",
    "WBC_Ref",
    "WBC_Limit",
    "Bas#_Ref",
    "Bas#_Limit",
    "Bas_Percent_Ref",
    "Bas_Percent_Limit",
    "Neu#_Ref",
    "Neu#_Limit",
    "Neu_Percent_Ref",
    "Neu_Percent_Limit",
    "Eos#_Ref",
    "Eos#_Limit",
    "Eos_Percent_Ref",
    "Eos_Percent_Limit",
    "Lym#_Ref",
    "Lym#_Limit",
    "Lym_Percent_Ref",
    "Lym_Percent_Limit",
    "Mon#_Ref",
    "Mon#_Limit",
    "Mon_Percent_Ref",
    "Mon_Percent_Limit",
    "ALY#_Ref",
    "ALY#_Limit",
    "ALY_Percent_Ref",
    "ALY_Percent_Limit",
    "LIC#_Ref",
    "LIC#_Limit",
    "LIC_Percent_Ref",
    "LIC_Percent_Limit",
    "RBC_Ref",
    "RBC_Limit",
    "HGB_Ref",
    "HGB_Limit",
    "MCV_Ref",
    "MCV_Limit",
    "MCH_Ref",
    "MCH_Limit",
    "MCHC_Ref",
    "MCHC_Limit",
    "RDW_CV_Ref",
    "RDW_CV_Limit",
    "RDW_SD_Ref",
    "RDW_SD_Limit",
    "HCT_Ref",
    "HCT_Limit",
    "PLT_Ref",
    "PLT_Limit",
    "MPV_Ref",
    "MPV_Limit",
    "PDW_Ref",
    "PDW_Limit",
    "PCT_Ref",
    "PCT_Limit",
    "GRAN_X_Ref",
    "GRAN_X_Limit",
    "GRAN_Y_Ref",
    "GRAN_Y_Limit",
    "GRAN_YW_Ref",
    "GRAN_YW_Limit",
    "WBC_MCV_Ref",
    "WBC_MCV_Limit",
]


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
    limits = [x for x in payload["limits"] if str(x["FileNo"]) in FILE_NOS]
    records = [x for x in payload["records"] if str(x["FileNo"]) in FILE_NOS]
    by_file = Counter(str(x["FileNo"]) for x in records)
    expected_n = len(records)
    if set(by_file) != set(FILE_NOS):
        missing = [n for n in FILE_NOS if n not in by_file]
        raise SystemExit(f"missing records for FileNo {missing}")
    if len(limits) != 9:
        raise SystemExit(f"expected 9 RefLimit rows, got {len(limits)}")

    lot_lines = []
    for lim in limits:
        lot_lines.append(
            f"  File {lim['FileNo']} {lim['LotNo']} {lim['Level_UI']:<6} "
            f"{by_file[str(lim['FileNo'])]} rows  "
            f"WBC Target {lim['WBC_Target_UI']}  "
            f"Upper {lim['WBC_Upper_UI']}  Lower {lim['WBC_Lower_UI']}"
        )

    union_expected = " UNION ALL ".join(
        f"SELECT '{n}' FileNo, {by_file[n]} expected" for n in FILE_NOS
    )

    parts: list[str] = []
    parts.append(
        f"""/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
Option A: open L-J QC File Nos 61-69 (printed pack lots BC2607 / BC2609 / BC2611).

Written for SQL Server 2005 (Mindray analyser). Same syntax rules as
NDC_BC5380_QCLJ_Files_43_63.sql after the 16 Oct failures:

  - one INSERT per row (no multi-row VALUES lists)
  - DECLARE then SET / SELECT (no DECLARE @x int = 1)
  - CONVERT, not TRY_CONVERT
  - omit IDENTITY ID on insert

Do NOT use sql/03_records_*.sql — those still use multi-row VALUES and
will raise Msg 102 Incorrect syntax near ',' on this PC.

This PC has no sqlcmd on PATH. Close the analyser software, then open
this file in SQL Query Analyzer (SQLQuer), database BC5300DataBase,
and Execute.

What this script does
  0. Copies the full live tables (once) for revert:
       dbo.QcLjRecord   -> dbo.QcLjRecord_20261124Bck
       dbo.QcLjRefLimit -> dbo.QcLjRefLimit_20261124Bck
     If those _20261124Bck tables already exist, they are left as-is.
     The Oct 16 copies (_2026Bck) are not touched.
  1. Deletes live QcLjRecord rows for File 61-69 only
  2. Updates QcLjRefLimit if File 61-69 already exist; inserts if missing
  3. Inserts {expected_n} QC runs (File 61-69)
  4. Sets SampleID = ID on the new rows
  5. Rolls back the replace (not the _20261124Bck copies) if counts do not match

Does not change File 1-60. Does not change printed File Nos.
Instrument SN on new rows: RD-51100738. Operator: NOBLE. Setter: MU.
BloodMode 0 = CT-WB.

Expected after a successful run
{chr(10).join(lot_lines)}
  Total records File 61-69 = {expected_n}

To revert File 61-69 only, run the commented block at the bottom.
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

PRINT '--- full-table copies for revert: <table>_20261124Bck ---';

IF OBJECT_ID(N'dbo.QcLjRecord_20261124Bck', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRecord_20261124Bck FROM dbo.QcLjRecord;
    PRINT 'Copied dbo.QcLjRecord -> dbo.QcLjRecord_20261124Bck  rows=' + CONVERT(varchar(12), @@ROWCOUNT);
END
ELSE
    PRINT 'dbo.QcLjRecord_20261124Bck already present - left unchanged';

IF OBJECT_ID(N'dbo.QcLjRefLimit_20261124Bck', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRefLimit_20261124Bck FROM dbo.QcLjRefLimit;
    PRINT 'Copied dbo.QcLjRefLimit -> dbo.QcLjRefLimit_20261124Bck  rows=' + CONVERT(varchar(12), @@ROWCOUNT);
END
ELSE
    PRINT 'dbo.QcLjRefLimit_20261124Bck already present - left unchanged';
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

    PRINT '--- delete live QcLjRecord File 61-69 ---';
    DELETE FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) IN ({IN_LIST});
    PRINT 'Deleted ' + CONVERT(varchar(12), @@ROWCOUNT) + ' record(s)';

    PRINT '--- upsert QcLjRefLimit File 61-69 ---';
""".rstrip()
    )

    for lim in limits:
        fno = str(lim["FileNo"])
        assigns = []
        for col in LIM_SET_COLS:
            assigns.append(f"            {ident(col)} = {lit(lim.get(col))}")
        assigns.append("            [ModifiedDataTime] = GETDATE()")
        insert_cols = ["FileNo"] + LIM_SET_COLS + ["ModifiedDataTime"]
        insert_vals = [lit(fno)] + [lit(lim.get(c)) for c in LIM_SET_COLS] + ["GETDATE()"]
        parts.append(
            f"""
    IF EXISTS (SELECT 1 FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '{fno}')
    BEGIN
        UPDATE dbo.QcLjRefLimit SET
{',\n'.join(assigns)}
        WHERE RTRIM(FileNo) = '{fno}';
        PRINT 'Updated RefLimit File {fno} {lim["LotNo"]}';
    END
    ELSE
    BEGIN
        INSERT INTO dbo.QcLjRefLimit ({', '.join(ident(c) for c in insert_cols)})
        VALUES ({', '.join(insert_vals)});
        PRINT 'Inserted RefLimit File {fno} {lim["LotNo"]}';
    END
""".rstrip()
        )

    rec_col_sql = ", ".join(ident(c) for c in REC_COLS)
    parts.append(
        """
    PRINT '--- insert QcLjRecord rows ---';
    DECLARE @base int;
    SELECT @base = ISNULL(MAX(TestSeq), 0) FROM dbo.QcLjRecord;
""".rstrip()
    )

    for i, rec in enumerate(records, 1):
        rec = dict(rec)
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
        if i % 50 == 0 or i == expected_n:
            parts.append(f"    PRINT 'Inserted records through {i}';")

    parts.append(
        f"""
    PRINT '--- SampleID = ID ---';
    UPDATE r SET SampleID = r.ID
    FROM dbo.QcLjRecord r
    WHERE RTRIM(r.FileNo) IN ({IN_LIST})
      AND r.SampleID IS NULL;
    PRINT 'SampleID updated ' + CONVERT(varchar(12), @@ROWCOUNT);

    DECLARE @n int;
    DECLARE @nlim int;
    SELECT @n = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) IN ({IN_LIST});
    SELECT @nlim = COUNT(*) FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) IN ({IN_LIST});

    IF @n <> {expected_n}
    BEGIN
        RAISERROR('Insert count failed: got %d QcLjRecord rows, expected {expected_n}', 16, 1, @n);
    END
    IF @nlim <> 9
    BEGIN
        RAISERROR('RefLimit count failed: got %d File 61-69 rows, expected 9', 16, 1, @nlim);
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
        RAISERROR('Per-file row counts do not match the printed pack', 16, 1);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - File 61-69 opened. Records=' + CONVERT(varchar(12), @n);
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'ROLLED BACK - live tables restored to the state before this replace.';
    PRINT 'Full-table copies dbo.QcLjRecord_20261124Bck and dbo.QcLjRefLimit_20261124Bck are still there.';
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
SELECT RTRIM(FileNo) AS FileNo, COUNT(*) AS n, MIN(QcDateTime) AS first_run, MAX(QcDateTime) AS last_run
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ({IN_LIST})
GROUP BY RTRIM(FileNo)
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT RTRIM(FileNo) AS FileNo, RTRIM(LotNo) AS LotNo, QcLevel, WBC_Ref, WBC_Limit, HasData_Flag, HasSet_Flag
FROM dbo.QcLjRefLimit
WHERE RTRIM(FileNo) IN ({IN_LIST})
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT COUNT(*) AS records_61_69
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ({IN_LIST});

SELECT
    (SELECT COUNT(*) FROM dbo.QcLjRecord) AS live_QcLjRecord,
    (SELECT COUNT(*) FROM dbo.QcLjRecord_20261124Bck) AS bck_QcLjRecord,
    (SELECT COUNT(*) FROM dbo.QcLjRefLimit) AS live_QcLjRefLimit,
    (SELECT COUNT(*) FROM dbo.QcLjRefLimit_20261124Bck) AS bck_QcLjRefLimit;

/*
===== REVERT: restore both tables from the _20261124Bck copies =====
This restores the WHOLE tables to the moment this script first ran.
Close the analyser software first. IDENTITY_INSERT is required because ID is an identity.

USE [BC5300DataBase];

SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRANSACTION;

DELETE FROM dbo.QcLjRecord;
SET IDENTITY_INSERT dbo.QcLjRecord ON;
INSERT INTO dbo.QcLjRecord
SELECT * FROM dbo.QcLjRecord_20261124Bck;
SET IDENTITY_INSERT dbo.QcLjRecord OFF;

DELETE FROM dbo.QcLjRefLimit;
SET IDENTITY_INSERT dbo.QcLjRefLimit ON;
INSERT INTO dbo.QcLjRefLimit
SELECT * FROM dbo.QcLjRefLimit_20261124Bck;
SET IDENTITY_INSERT dbo.QcLjRefLimit OFF;

COMMIT TRANSACTION;
*/
"""
    )

    text = "\n".join(parts).rstrip() + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"records {expected_n} limits {len(limits)}")
    print("by_file", dict(sorted(by_file.items(), key=lambda kv: int(kv[0]))))
    print("bytes", OUT.stat().st_size)


if __name__ == "__main__":
    main()
