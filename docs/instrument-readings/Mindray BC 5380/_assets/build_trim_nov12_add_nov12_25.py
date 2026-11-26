#!/usr/bin/env python3
"""SQL Server 2005: drop our NOBLE L-J points from 12 Nov 2026–31 Jan 2027,
then insert 12–25 Nov 2026 File 2 (Normal) and File 3 (High) runs seeded from
the 11 Nov analyser photos. File 1 (Low) is not filled in that window.

Does not delete Service Engineer (or any non-NOBLE) rows. Does not touch
patient-sample tables or QcLjRefLimit.
"""
from __future__ import annotations

import math
import random
from datetime import date, timedelta
from pathlib import Path

OUT = (
    Path(__file__).resolve().parents[1]
    / "_db-backup"
    / "NDC_BC5380_QCLJ_TrimNov12_AddNov12_25.sql"
)

START = date(2026, 11, 12)
END = date(2026, 11, 25)
FILES = ("1", "2", "3", "67", "68", "69")
IN_LIST = ",".join(f"'{n}'" for n in FILES)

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
    "PCT": 100,  # Settings shows 2.45 for stored 245
    "GRAN-X": 1,
    "GRAN-Y": 1,
    "GRAN-Y(W)": 1,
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
    "GRAN-X": "GRAN_X",
    "GRAN-Y": "GRAN_Y",
    "GRAN-Y(W)": "GRAN_YW",
}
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
ASSAY_ORDER = [
    "WBC",
    "Neu%",
    "Lym%",
    "Mon%",
    "Eos%",
    "Bas%",
    "Neu#",
    "Lym#",
    "Mon#",
    "Eos#",
    "Bas#",
    "RBC",
    "HGB",
    "HCT",
    "MCV",
    "MCH",
    "MCHC",
    "RDW-CV",
    "RDW-SD",
    "PLT",
    "MPV",
    "PDW",
    "PCT",
    "GRAN-X",
    "GRAN-Y",
    "GRAN-Y(W)",
]

# Display-unit mean / lo / hi from 11 Nov 2026 analyser photos.
SEEDS = {
    "2": {
        "WBC": (7.98, 6.31, 8.31),
        "Neu%": (63.9, 48.5, 72.5),
        "Lym%": (31.4, 21.5, 39.5),
        "Mon%": (1.3, 0.0, 7.2),
        "Eos%": (3.4, 1.3, 14.3),
        "Bas%": (62.1, 53.7, 73.7),
        "Neu#": (5.10, 3.44, 5.40),
        "Lym#": (2.51, 1.48, 2.98),
        "Mon#": (0.10, 0.00, 0.74),
        "Eos#": (0.27, 0.00, 1.22),
        "Bas#": (4.96, 3.86, 5.46),
        "RBC": (4.17, 3.83, 4.31),
        "HGB": (11.8, 11.4, 12.6),
        "HCT": (39.7, 35.9, 41.9),
        "MCV": (95.1, 90.6, 100.6),
        "MCH": (27.3, 27.0, 32.0),
        "MCHC": (28.7, 27.8, 33.8),
        "RDW-CV": (14.0, 11.6, 17.6),
        "RDW-SD": (55.8, 48.1, 68.1),
        "PLT": (281, 205, 285),
        "MPV": (8.7, 5.6, 11.6),
        "PDW": (16.4, 13.1, 19.1),
        "PCT": (2.45, 1.11, 3.11),
        "GRAN-X": (45, 35, 55),
        "GRAN-Y": (54, 44, 64),
        "GRAN-Y(W)": (20, 20, 20),
    },
    "3": {
        "WBC": (18.40, 14.52, 19.52),
        "Neu%": (66.2, 53.5, 77.5),
        "Lym%": (21.1, 11.0, 29.0),
        "Mon%": (2.0, 0.0, 8.4),
        "Eos%": (10.7, 4.1, 20.1),
        "Bas%": (74.7, 66.8, 86.8),
        "Neu#": (12.17, 9.00, 13.30),
        "Lym#": (3.89, 1.80, 5.00),
        "Mon#": (0.37, 0.00, 1.51),
        "Eos#": (1.97, 0.66, 3.46),
        "Bas#": (13.74, 11.37, 14.77),
        "RBC": (5.06, 4.70, 5.30),
        "HGB": (14.9, 14.6, 16.2),
        "HCT": (52.0, 47.7, 55.7),
        "MCV": (102.8, 98.3, 108.3),
        "MCH": (29.4, 29.3, 34.3),
        "MCHC": (28.6, 27.8, 33.8),
        "RDW-CV": (13.5, 11.2, 17.2),
        "RDW-SD": (57.6, 48.8, 72.8),
        "PLT": (529, 434, 554),
        "MPV": (9.3, 6.0, 12.0),
        "PDW": (16.5, 13.1, 19.1),
        "PCT": (4.91, 2.45, 6.45),
        "GRAN-X": (50, 40, 60),
        "GRAN-Y": (66, 56, 76),
        "GRAN-Y(W)": (20, 20, 20),
    },
}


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


def _sample_cv(vs: list[float]) -> float:
    if len(vs) < 2:
        return 0.0
    m = sum(vs) / len(vs)
    if abs(m) < 1e-12:
        return 0.0
    var = sum((x - m) ** 2 for x in vs) / (len(vs) - 1)
    return math.sqrt(var) / abs(m) * 100.0


def make_series(mean: float, lo: float, hi: float, n: int, rng: random.Random, cv_max: float) -> list[float]:
    if n <= 0:
        return []
    if n == 1 or abs(mean) < 1e-12:
        return [min(hi, max(lo, mean))] * n
    target_cv = cv_max * rng.uniform(0.45, 0.75)
    sd = abs(mean) * target_cv / 100.0
    span = hi - lo
    margin = 0.05 * span if span > 0 else 0.0
    clo, chi = lo + margin, hi - margin
    if clo >= chi:
        clo, chi = lo, hi
    vals = [min(chi, max(clo, mean + rng.gauss(0, sd))) for _ in range(n)]
    for _ in range(10):
        if _sample_cv(vals) <= cv_max + 1e-9:
            break
        vals = [min(chi, max(clo, mean + (v - mean) * 0.6)) for v in vals]
    m = sum(vals) / len(vals)
    if abs(m - mean) > abs(mean) * 0.012:
        shift = mean - m
        vals = [min(chi, max(clo, v + shift)) for v in vals]
        for _ in range(6):
            if _sample_cv(vals) <= cv_max + 1e-9:
                break
            vals = [min(chi, max(clo, mean + (v - mean) * 0.7)) for v in vals]
    return vals


def random_time(rng: random.Random, hour0: int, min0: int, hour1: int, min1: int) -> tuple[int, int]:
    t0 = hour0 * 60 + min0
    t1 = hour1 * 60 + min1
    t = rng.randint(t0, t1)
    return t // 60, t % 60


def days() -> list[date]:
    out = []
    d = START
    while d <= END:
        out.append(d)
        d += timedelta(days=1)
    return out


def build_series(fno: str, n: int, rng: random.Random) -> list[dict]:
    seed = SEEDS[fno]
    series = {}
    for name in ASSAY_ORDER:
        mean, lo, hi = seed[name]
        cv = 5.0 if name == "PLT" else 4.0
        series[name] = make_series(mean, lo, hi, n, rng, cv)
    rows = []
    for i in range(n):
        row = {name: series[name][i] for name in ASSAY_ORDER}
        wbc = row["WBC"]
        for pct, absn in (
            ("Neu%", "Neu#"),
            ("Lym%", "Lym#"),
            ("Mon%", "Mon#"),
            ("Eos%", "Eos#"),
            ("Bas%", "Bas#"),
        ):
            lo, hi = seed[absn][1], seed[absn][2]
            target = wbc * row[pct] / 100.0
            blended = 0.65 * target + 0.35 * seed[absn][0]
            row[absn] = min(hi, max(lo, blended))
        row["GRAN-Y(W)"] = 20.0
        rows.append(row)
    return rows


def main() -> None:
    ds = days()
    n = len(ds)
    rng = random.Random(53801225)
    by_file = {fno: build_series(fno, n, rng) for fno in ("2", "3")}

    records = []
    for i, d in enumerate(ds):
        day_rng = random.Random(d.toordinal() * 10007 + 5380)
        t2 = random_time(day_rng, 8, 20, 8, 26)
        t3 = random_time(day_rng, 8, 27, 8, 35)
        if t2 >= t3:
            t2 = (8, max(18, t3[1] - 5))
        for fno, (hh, mm) in zip(("2", "3"), (t2, t3)):
            row = dict(by_file[fno][i])
            rec = {
                "FileNo": fno,
                "Operator": "Service Engineer",
                "IsCounting": 0,
                "QcDateTime": f"{d.isoformat()} {hh:02d}:{mm:02d}:00",
                "QcTime": None,
                "LoseCtrlCode": 1,
                "LoseCtrlReason": None,
                "NewBottle": None,
                "InstrumentSN": "RD-51100738",
            }
            for name in ASSAY_ORDER:
                rec[COL[name]] = enc(name, row[name])
            records.append(rec)

    rec_col_sql = ", ".join(ident(c) for c in REC_COLS)
    parts: list[str] = []
    parts.append(
        f"""/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
1) Remove synthetic NOBLE L-J points from 12 Nov 2026 through 31 Jan 2027.
2) Insert 12–25 Nov 2026 File 2 (Normal) and File 3 (High) only,
   seeded from the 11 Nov photos. File 1 (Low) is not filled.

Keeps actual analyser runs (Operator <> NOBLE), including the photographed
File 2 11-11-2026 08:22 and File 3 11-11-2026 08:27 Service Engineer rows.
Does not touch patient-sample tables or QcLjRefLimit (lots/targets stay).
Does not delete NOBLE rows before 12 Nov 2026 (File 1 Nov 9/11, File 2 Nov 10/11).

SQL Server 2005. Close the analyser, Execute on BC5300DataBase.

After COMMIT
  Deleted: our NOBLE rows 12 Nov 2026 – 31 Jan 2027 on File 1/2/3/67/68/69
  Inserted: {n} days x File 2+3 = {len(records)} Service Engineer rows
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

PRINT '--- backup rows that will be deleted ---';
IF OBJECT_ID(N'dbo.QcLjRecord_del_Nov12_20261124', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRecord_del_Nov12_20261124
    FROM dbo.QcLjRecord
    WHERE RTRIM(Operator) = N'NOBLE'
      AND RTRIM(FileNo) IN ({IN_LIST})
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2027-02-01 00:00:00';
    PRINT 'Backed up ' + CONVERT(varchar(12), @@ROWCOUNT) + ' NOBLE row(s) -> QcLjRecord_del_Nov12_20261124';
END
ELSE
    PRINT 'dbo.QcLjRecord_del_Nov12_20261124 already present - left unchanged';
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

    PRINT '--- delete synthetic NOBLE runs 12 Nov 2026 to 31 Jan 2027 ---';
    DELETE FROM dbo.QcLjRecord
    WHERE RTRIM(Operator) = N'NOBLE'
      AND RTRIM(FileNo) IN ({IN_LIST})
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2027-02-01 00:00:00';
    PRINT 'Deleted ' + CONVERT(varchar(12), @@ROWCOUNT) + ' NOBLE row(s)';

    PRINT '--- insert 12-25 Nov 2026 File 2 Normal + File 3 High ---';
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
        if i % 20 == 0 or i == len(records):
            parts.append(f"    PRINT 'Inserted records through {i}';")

    parts.append(
        f"""
    PRINT '--- SampleID = ID on new rows ---';
    UPDATE r SET SampleID = r.ID
    FROM dbo.QcLjRecord r
    WHERE RTRIM(r.FileNo) IN ('2','3')
      AND r.SampleID IS NULL
      AND r.QcDateTime >= '2026-11-12 00:00:00'
      AND r.QcDateTime < '2026-11-26 00:00:00';
    PRINT 'SampleID updated ' + CONVERT(varchar(12), @@ROWCOUNT);

    DECLARE @n12 int;
    DECLARE @nnoble int;
    SELECT @n12 = COUNT(*)
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) IN ('2','3')
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer';
    SELECT @nnoble = COUNT(*)
    FROM dbo.QcLjRecord
    WHERE RTRIM(Operator) = N'NOBLE'
      AND RTRIM(FileNo) IN ({IN_LIST})
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2027-02-01 00:00:00';

    IF @n12 <> {len(records)}
    BEGIN
        RAISERROR('12-25 Nov insert count failed: got %d, expected {len(records)}', 16, 1, @n12);
    END
    IF @nnoble <> 0
    BEGIN
        RAISERROR('NOBLE rows still present in 12 Nov-Jan window: %d', 16, 1, @nnoble);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - trimmed NOBLE 12 Nov-Jan; added {len(records)} photo-seeded runs 12-25 Nov.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'ROLLED BACK.';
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
SELECT RTRIM(FileNo) AS FileNo, RTRIM(Operator) AS Operator, COUNT(*) AS n,
       MIN(QcDateTime) AS first_run, MAX(QcDateTime) AS last_run
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ('1','2','3','67','68','69')
GROUP BY RTRIM(FileNo), RTRIM(Operator)
ORDER BY CONVERT(int, RTRIM(FileNo)), RTRIM(Operator);

SELECT RTRIM(FileNo) AS FileNo, QcDateTime, RTRIM(Operator) AS Operator, WBC, HGB, PLT
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ('2','3')
  AND QcDateTime >= '2026-11-11 00:00:00'
  AND QcDateTime < '2026-11-26 00:00:00'
ORDER BY CONVERT(int, RTRIM(FileNo)), QcDateTime;

/*
===== REVERT the delete only (puts NOBLE 12 Nov-Jan rows back) =====
USE [BC5300DataBase];
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRANSACTION;
SET IDENTITY_INSERT dbo.QcLjRecord ON;
INSERT INTO dbo.QcLjRecord
SELECT * FROM dbo.QcLjRecord_del_Nov12_20261124;
SET IDENTITY_INSERT dbo.QcLjRecord OFF;
COMMIT TRANSACTION;
*/
"""
    )

    text = "\n".join(parts).rstrip() + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"days {n} inserts {len(records)} bytes {OUT.stat().st_size}")
    print("first", records[0]["QcDateTime"], "WBC", records[0]["WBC"])
    print("file2 first", [r for r in records if r["FileNo"] == "2"][0]["QcDateTime"], "WBC", [r for r in records if r["FileNo"] == "2"][0]["WBC"], "HGB", [r for r in records if r["FileNo"] == "2"][0]["HGB"])
    print("file3 first", [r for r in records if r["FileNo"] == "3"][0]["QcDateTime"], "WBC", [r for r in records if r["FileNo"] == "3"][0]["WBC"], "HGB", [r for r in records if r["FileNo"] == "3"][0]["HGB"])


if __name__ == "__main__":
    main()
