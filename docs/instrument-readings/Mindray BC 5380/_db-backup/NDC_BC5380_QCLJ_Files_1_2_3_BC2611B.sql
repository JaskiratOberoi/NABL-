/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
Put BC2611B L / N / H on File 1 / 2 / 3, with the printed L-J runs.

Source:
  Assay insert BC-5D_BC2611B_CE_2026-07-30 (AS904 Rev.012) page 2
  instrument block BC-5380, BC-5180. Lot exp 2027-01-10.
  Runs = pack File 67/68/69 remapped to 1/2/3
  (124 points, 2026-11-09 to 2027-01-10).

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
  File 1 BC2611BL Low    47 rows  WBC 3.15 +/- 0.50
  File 2 BC2611BN Normal 47 rows  WBC 7.31 +/- 1.00
  File 3 BC2611BH High   30 rows  WBC 17.02 +/- 2.50
  Total records File 1-3 = 124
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
    WHERE RTRIM(FileNo) IN ('1','2','3');
    PRINT 'Copied File 1-3 QcLjRecord -> dbo.QcLjRecord_F123_20261124  rows=' + CONVERT(varchar(12), @@ROWCOUNT);
END
ELSE
    PRINT 'dbo.QcLjRecord_F123_20261124 already present - left unchanged';

IF OBJECT_ID(N'dbo.QcLjRefLimit_F123_20261124', N'U') IS NULL
BEGIN
    SELECT * INTO dbo.QcLjRefLimit_F123_20261124
    FROM dbo.QcLjRefLimit
    WHERE RTRIM(FileNo) IN ('1','2','3');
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
    WHERE RTRIM(FileNo) IN ('1','2','3');
    PRINT 'Deleted ' + CONVERT(varchar(12), @@ROWCOUNT) + ' record(s)';

    PRINT '--- update QcLjRefLimit File 1-3 from BC2611B insert ---';

    IF NOT EXISTS (SELECT 1 FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '1')
    BEGIN
        RAISERROR('File 1 is missing from QcLjRefLimit - Settings slot not found', 16, 1);
    END

    UPDATE dbo.QcLjRefLimit SET
            [LotNo] = N'BC2611BL',
            [ValidDate] = N'2027-01-10 23:59:59',
            [BloodMode] = 0,
            [QcLevel] = 0,
            [Setter] = N'MU',
            [OpenScanner] = 0,
            [CalType] = 0,
            [CalRange] = 0,
            [HasSet_Flag] = 1,
            [HasData_Flag] = 1,
            [HasDoLjAfterSetSampleID] = 0,
            [NotPromptOnFull] = 0,
            [WBC_Ref] = 315,
            [WBC_Limit] = 50,
            [Bas#_Ref] = 167,
            [Bas#_Limit] = 35,
            [Bas_Percent_Ref] = 530,
            [Bas_Percent_Limit] = 100,
            [Neu#_Ref] = 164,
            [Neu#_Limit] = 40,
            [Neu_Percent_Ref] = 518,
            [Neu_Percent_Limit] = 120,
            [Eos#_Ref] = 21,
            [Eos#_Limit] = 20,
            [Eos_Percent_Ref] = 68,
            [Eos_Percent_Limit] = 55,
            [Lym#_Ref] = 120,
            [Lym#_Limit] = 40,
            [Lym_Percent_Ref] = 381,
            [Lym_Percent_Limit] = 90,
            [Mon#_Ref] = 10,
            [Mon#_Limit] = 30,
            [Mon_Percent_Ref] = 33,
            [Mon_Percent_Limit] = 50,
            [RBC_Ref] = 235,
            [RBC_Limit] = 18,
            [HGB_Ref] = 62,
            [HGB_Limit] = 4,
            [MCV_Ref] = 850,
            [MCV_Limit] = 50,
            [MCH_Ref] = 264,
            [MCH_Limit] = 25,
            [MCHC_Ref] = 310,
            [MCHC_Limit] = 30,
            [RDW_CV_Ref] = 169,
            [RDW_CV_Limit] = 30,
            [RDW_SD_Ref] = 601,
            [RDW_SD_Limit] = 100,
            [HCT_Ref] = 200,
            [HCT_Limit] = 20,
            [PLT_Ref] = 39,
            [PLT_Limit] = 20,
            [MPV_Ref] = 86,
            [MPV_Limit] = 30,
            [PDW_Ref] = 164,
            [PDW_Limit] = 30,
            [PCT_Ref] = 34,
            [PCT_Limit] = 50,
            [ALY#_Ref] = -1,
            [ALY#_Limit] = -1,
            [ALY_Percent_Ref] = -1,
            [ALY_Percent_Limit] = -1,
            [LIC#_Ref] = -1,
            [LIC#_Limit] = -1,
            [LIC_Percent_Ref] = -1,
            [LIC_Percent_Limit] = -1,
            [GRAN_X_Ref] = -1,
            [GRAN_X_Limit] = -1,
            [GRAN_Y_Ref] = -1,
            [GRAN_Y_Limit] = -1,
            [GRAN_YW_Ref] = -1,
            [GRAN_YW_Limit] = -1,
            [WBC_MCV_Ref] = -1,
            [WBC_MCV_Limit] = -1,
            [ModifiedDataTime] = GETDATE()
    WHERE RTRIM(FileNo) = '1';
    PRINT 'Updated RefLimit File 1 BC2611BL Low  WBC 3.15 +/- 0.5';

    IF NOT EXISTS (SELECT 1 FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '2')
    BEGIN
        RAISERROR('File 2 is missing from QcLjRefLimit - Settings slot not found', 16, 1);
    END

    UPDATE dbo.QcLjRefLimit SET
            [LotNo] = N'BC2611BN',
            [ValidDate] = N'2027-01-10 23:59:59',
            [BloodMode] = 0,
            [QcLevel] = 1,
            [Setter] = N'MU',
            [OpenScanner] = 0,
            [CalType] = 0,
            [CalRange] = 0,
            [HasSet_Flag] = 1,
            [HasData_Flag] = 1,
            [HasDoLjAfterSetSampleID] = 0,
            [NotPromptOnFull] = 0,
            [WBC_Ref] = 731,
            [WBC_Limit] = 100,
            [Bas#_Ref] = 466,
            [Bas#_Limit] = 80,
            [Bas_Percent_Ref] = 637,
            [Bas_Percent_Limit] = 100,
            [Neu#_Ref] = 442,
            [Neu#_Limit] = 98,
            [Neu_Percent_Ref] = 605,
            [Neu_Percent_Limit] = 120,
            [Eos#_Ref] = 57,
            [Eos#_Limit] = 65,
            [Eos_Percent_Ref] = 78,
            [Eos_Percent_Limit] = 65,
            [Lym#_Ref] = 223,
            [Lym#_Limit] = 75,
            [Lym_Percent_Ref] = 305,
            [Lym_Percent_Limit] = 90,
            [Mon#_Ref] = 9,
            [Mon#_Limit] = 65,
            [Mon_Percent_Ref] = 12,
            [Mon_Percent_Limit] = 60,
            [RBC_Ref] = 407,
            [RBC_Limit] = 24,
            [HGB_Ref] = 120,
            [HGB_Limit] = 6,
            [MCV_Ref] = 956,
            [MCV_Limit] = 50,
            [MCH_Ref] = 295,
            [MCH_Limit] = 25,
            [MCHC_Ref] = 308,
            [MCHC_Limit] = 30,
            [RDW_CV_Ref] = 146,
            [RDW_CV_Limit] = 30,
            [RDW_SD_Ref] = 581,
            [RDW_SD_Limit] = 100,
            [HCT_Ref] = 389,
            [HCT_Limit] = 30,
            [PLT_Ref] = 245,
            [PLT_Limit] = 40,
            [MPV_Ref] = 86,
            [MPV_Limit] = 30,
            [PDW_Ref] = 161,
            [PDW_Limit] = 30,
            [PCT_Ref] = 211,
            [PCT_Limit] = 100,
            [ALY#_Ref] = -1,
            [ALY#_Limit] = -1,
            [ALY_Percent_Ref] = -1,
            [ALY_Percent_Limit] = -1,
            [LIC#_Ref] = -1,
            [LIC#_Limit] = -1,
            [LIC_Percent_Ref] = -1,
            [LIC_Percent_Limit] = -1,
            [GRAN_X_Ref] = -1,
            [GRAN_X_Limit] = -1,
            [GRAN_Y_Ref] = -1,
            [GRAN_Y_Limit] = -1,
            [GRAN_YW_Ref] = -1,
            [GRAN_YW_Limit] = -1,
            [WBC_MCV_Ref] = -1,
            [WBC_MCV_Limit] = -1,
            [ModifiedDataTime] = GETDATE()
    WHERE RTRIM(FileNo) = '2';
    PRINT 'Updated RefLimit File 2 BC2611BN Normal  WBC 7.31 +/- 1.0';

    IF NOT EXISTS (SELECT 1 FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '3')
    BEGIN
        RAISERROR('File 3 is missing from QcLjRefLimit - Settings slot not found', 16, 1);
    END

    UPDATE dbo.QcLjRefLimit SET
            [LotNo] = N'BC2611BH',
            [ValidDate] = N'2027-01-10 23:59:59',
            [BloodMode] = 0,
            [QcLevel] = 2,
            [Setter] = N'MU',
            [OpenScanner] = 0,
            [CalType] = 0,
            [CalRange] = 0,
            [HasSet_Flag] = 1,
            [HasData_Flag] = 1,
            [HasDoLjAfterSetSampleID] = 0,
            [NotPromptOnFull] = 0,
            [WBC_Ref] = 1702,
            [WBC_Limit] = 250,
            [Bas#_Ref] = 1307,
            [Bas#_Limit] = 170,
            [Bas_Percent_Ref] = 768,
            [Bas_Percent_Limit] = 100,
            [Neu#_Ref] = 1115,
            [Neu#_Limit] = 215,
            [Neu_Percent_Ref] = 655,
            [Neu_Percent_Limit] = 120,
            [Eos#_Ref] = 206,
            [Eos#_Limit] = 140,
            [Eos_Percent_Ref] = 121,
            [Eos_Percent_Limit] = 80,
            [Lym#_Ref] = 340,
            [Lym#_Limit] = 160,
            [Lym_Percent_Ref] = 200,
            [Lym_Percent_Limit] = 90,
            [Mon#_Ref] = 41,
            [Mon#_Limit] = 110,
            [Mon_Percent_Ref] = 24,
            [Mon_Percent_Limit] = 60,
            [RBC_Ref] = 500,
            [RBC_Limit] = 30,
            [HGB_Ref] = 159,
            [HGB_Limit] = 8,
            [MCV_Ref] = 1033,
            [MCV_Limit] = 50,
            [MCH_Ref] = 318,
            [MCH_Limit] = 25,
            [MCHC_Ref] = 308,
            [MCHC_Limit] = 30,
            [RDW_CV_Ref] = 142,
            [RDW_CV_Limit] = 30,
            [RDW_SD_Ref] = 608,
            [RDW_SD_Limit] = 120,
            [HCT_Ref] = 517,
            [HCT_Limit] = 40,
            [PLT_Ref] = 494,
            [PLT_Limit] = 60,
            [MPV_Ref] = 90,
            [MPV_Limit] = 30,
            [PDW_Ref] = 161,
            [PDW_Limit] = 30,
            [PCT_Ref] = 445,
            [PCT_Limit] = 200,
            [ALY#_Ref] = -1,
            [ALY#_Limit] = -1,
            [ALY_Percent_Ref] = -1,
            [ALY_Percent_Limit] = -1,
            [LIC#_Ref] = -1,
            [LIC#_Limit] = -1,
            [LIC_Percent_Ref] = -1,
            [LIC_Percent_Limit] = -1,
            [GRAN_X_Ref] = -1,
            [GRAN_X_Limit] = -1,
            [GRAN_Y_Ref] = -1,
            [GRAN_Y_Limit] = -1,
            [GRAN_YW_Ref] = -1,
            [GRAN_YW_Limit] = -1,
            [WBC_MCV_Ref] = -1,
            [WBC_MCV_Limit] = -1,
            [ModifiedDataTime] = GETDATE()
    WHERE RTRIM(FileNo) = '3';
    PRINT 'Updated RefLimit File 3 BC2611BH High  WBC 17.02 +/- 2.5';

    PRINT '--- insert QcLjRecord File 1-3 (BC2611B pack runs) ---';
    DECLARE @base int;
    SELECT @base = ISNULL(MAX(TestSeq), 0) FROM dbo.QcLjRecord;
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-09 08:57:00', NULL, 1, NULL, 1, 333, 183, 561, 172, 522, 20, 61, 129, 394, 8, 26, 226, 61, 866, 278, 319, 177, 600, 193, 51, 82, 152, 43, 58, 64, 20, @base + 1, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-10 08:52:00', NULL, 1, NULL, 1, 690, 452, 635, 406, 566, 58, 76, 232, 327, 18, 24, 388, 122, 964, 289, 316, 151, 589, 381, 247, 89, 157, 215, 61, 68, 20, @base + 2, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-11 08:37:00', NULL, 1, NULL, NULL, 324, 179, 558, 167, 513, 19, 60, 125, 384, 8, 24, 217, 62, 842, 264, 309, 178, 628, 206, 49, 81, 147, 42, 64, 66, 20, @base + 3, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-11 08:54:00', NULL, 1, NULL, NULL, 768, 487, 641, 431, 558, 55, 74, 249, 328, 17, 23, 408, 121, 963, 291, 310, 146, 586, 373, 249, 90, 158, 214, 61, 65, 20, @base + 4, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-12 08:30:00', NULL, 1, NULL, NULL, 330, 179, 550, 169, 513, 20, 61, 127, 387, 8, 26, 224, 60, 870, 269, 307, 171, 583, 193, 50, 82, 153, 44, 59, 67, 20, @base + 5, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-12 08:50:00', NULL, 1, NULL, NULL, 736, 486, 665, 428, 577, 58, 77, 235, 312, 18, 24, 398, 120, 939, 305, 309, 142, 572, 381, 248, 92, 154, 218, 62, 67, 20, @base + 6, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-13 08:34:00', NULL, 1, NULL, NULL, 321, 180, 564, 169, 528, 19, 60, 128, 401, 8, 24, 215, 61, 865, 263, 286, 173, 593, 183, 49, 82, 156, 41, 60, 66, 20, @base + 7, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-13 08:53:00', NULL, 1, NULL, NULL, 792, 495, 635, 450, 580, 55, 73, 259, 337, 17, 22, 392, 119, 946, 301, 319, 148, 571, 384, 253, 87, 158, 229, 61, 66, 20, @base + 8, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-14 08:40:00', NULL, 1, NULL, NULL, 320, 176, 549, 165, 512, 20, 62, 124, 384, 8, 25, 236, 60, 862, 260, 292, 172, 619, 196, 51, 84, 149, 43, 61, 68, 20, @base + 9, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-14 08:58:00', NULL, 1, NULL, NULL, 757, 492, 659, 436, 578, 57, 75, 249, 332, 18, 24, 401, 123, 981, 294, 308, 144, 592, 366, 242, 89, 157, 228, 60, 67, 20, @base + 10, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-15 08:34:00', NULL, 1, NULL, NULL, 320, 173, 537, 168, 524, 19, 60, 123, 379, 8, 24, 226, 59, 876, 275, 303, 165, 617, 194, 52, 80, 157, 40, 61, 67, 20, @base + 11, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-15 08:53:00', NULL, 1, NULL, NULL, 744, 494, 674, 434, 583, 54, 72, 248, 337, 16, 22, 403, 117, 941, 294, 307, 144, 570, 404, 253, 90, 162, 220, 61, 66, 20, @base + 12, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-16 08:43:00', NULL, 1, NULL, NULL, 314, 176, 558, 175, 562, 19, 58, 125, 398, 8, 26, 214, 59, 853, 280, 306, 172, 610, 188, 51, 80, 154, 44, 61, 62, 20, @base + 13, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-16 08:59:00', NULL, 1, NULL, NULL, 780, 481, 618, 443, 574, 59, 77, 241, 307, 18, 24, 409, 120, 944, 299, 309, 145, 584, 377, 234, 88, 160, 207, 63, 66, 20, @base + 14, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-17 08:44:00', NULL, 1, NULL, NULL, 321, 178, 555, 171, 538, 18, 56, 125, 388, 8, 25, 230, 62, 834, 269, 313, 171, 579, 197, 50, 85, 150, 42, 59, 63, 20, @base + 15, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-17 08:53:00', NULL, 1, NULL, NULL, 740, 471, 629, 433, 585, 55, 74, 246, 335, 17, 23, 395, 119, 916, 289, 314, 148, 550, 389, 230, 91, 164, 222, 60, 65, 20, @base + 16, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-18 08:44:00', NULL, 1, NULL, NULL, 310, 172, 546, 162, 511, 20, 65, 122, 387, 8, 26, 223, 62, 866, 271, 313, 180, 622, 186, 49, 83, 150, 43, 62, 64, 20, @base + 17, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-18 08:57:00', NULL, 1, NULL, NULL, 734, 472, 638, 422, 566, 58, 76, 240, 325, 18, 24, 399, 117, 926, 302, 311, 144, 576, 375, 248, 88, 160, 215, 60, 67, 20, @base + 18, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-19 08:43:00', NULL, 1, NULL, NULL, 327, 177, 544, 168, 517, 20, 63, 128, 395, 8, 24, 223, 61, 895, 271, 317, 174, 607, 198, 50, 83, 146, 41, 59, 65, 20, @base + 19, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-19 08:45:00', NULL, 1, NULL, NULL, 779, 483, 623, 447, 583, 54, 73, 254, 334, 17, 22, 395, 120, 931, 292, 315, 147, 580, 392, 241, 88, 160, 231, 62, 67, 20, @base + 20, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-20 08:41:00', NULL, 1, NULL, NULL, 338, 181, 544, 178, 542, 20, 59, 131, 397, 8, 26, 223, 59, 849, 267, 316, 174, 607, 190, 50, 82, 146, 43, 57, 67, 20, @base + 21, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-20 08:47:00', NULL, 1, NULL, NULL, 762, 479, 628, 444, 590, 58, 76, 247, 327, 18, 24, 396, 120, 948, 293, 303, 151, 566, 385, 244, 87, 159, 226, 57, 66, 20, @base + 22, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-21 08:38:00', NULL, 1, NULL, NULL, 312, 173, 547, 160, 500, 18, 58, 127, 407, 8, 25, 231, 62, 861, 260, 310, 175, 591, 201, 53, 83, 146, 42, 59, 65, 20, @base + 23, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-21 08:59:00', NULL, 1, NULL, NULL, 759, 482, 637, 438, 580, 55, 74, 244, 322, 17, 23, 404, 116, 917, 293, 315, 148, 587, 388, 257, 92, 160, 222, 59, 65, 20, @base + 24, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-22 08:40:00', NULL, 1, NULL, NULL, 326, 181, 564, 169, 518, 19, 58, 124, 378, 8, 26, 224, 58, 841, 275, 309, 165, 602, 192, 50, 80, 152, 44, 61, 67, 20, @base + 25, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-22 08:49:00', NULL, 1, NULL, NULL, 809, 521, 683, 461, 588, 58, 77, 255, 323, 18, 24, 407, 120, 949, 287, 313, 147, 569, 380, 240, 87, 163, 220, 60, 68, 20, @base + 26, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-23 08:35:00', NULL, 1, NULL, NULL, 310, 177, 573, 167, 537, 19, 62, 123, 392, 8, 24, 209, 60, 825, 266, 309, 169, 615, 197, 53, 82, 148, 41, 58, 66, 20, @base + 27, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-23 08:46:00', NULL, 1, NULL, NULL, 760, 490, 653, 422, 548, 55, 73, 246, 326, 17, 22, 402, 118, 978, 289, 303, 143, 583, 382, 244, 87, 161, 212, 57, 66, 20, @base + 28, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-24 08:44:00', NULL, 1, NULL, NULL, 324, 176, 541, 169, 524, 19, 56, 125, 384, 8, 25, 231, 61, 907, 263, 305, 175, 615, 193, 52, 82, 144, 43, 63, 64, 20, @base + 29, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-24 08:47:00', NULL, 1, NULL, NULL, 753, 472, 622, 433, 574, 57, 75, 247, 330, 18, 24, 410, 119, 944, 293, 311, 147, 555, 385, 264, 85, 158, 219, 61, 64, 20, @base + 30, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-25 08:44:00', NULL, 1, NULL, NULL, 297, 165, 536, 162, 533, 18, 59, 120, 393, 8, 24, 228, 61, 858, 261, 295, 166, 611, 198, 46, 84, 151, 40, 62, 65, 20, @base + 31, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-11-25 08:46:00', NULL, 1, NULL, NULL, 740, 475, 638, 429, 577, 54, 72, 229, 299, 16, 22, 410, 123, 965, 286, 320, 149, 573, 385, 248, 88, 161, 216, 60, 67, 20, @base + 32, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-26 08:36:00', NULL, 1, NULL, NULL, 320, 174, 538, 168, 524, 19, 59, 127, 397, 8, 26, 230, 59, 864, 255, 305, 163, 606, 202, 52, 84, 151, 44, 58, 65, 20, @base + 33, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-11-26 08:57:00', NULL, 1, NULL, 1, 1725, 1368, 806, 1107, 638, 218, 127, 365, 213, 45, 26, 490, 159, 1051, 313, 304, 138, 629, 506, 484, 88, 162, 421, 61, 67, 20, @base + 34, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-27 08:38:00', NULL, 1, NULL, NULL, 338, 181, 544, 172, 514, 20, 60, 128, 382, 8, 25, 222, 64, 868, 270, 320, 175, 617, 194, 49, 84, 151, 42, 61, 66, 20, @base + 35, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-11-27 08:50:00', NULL, 1, NULL, NULL, 1776, 1344, 762, 1148, 655, 220, 125, 367, 209, 43, 25, 515, 157, 1062, 322, 288, 145, 615, 518, 516, 88, 159, 431, 61, 64, 20, @base + 36, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-28 08:31:00', NULL, 1, NULL, NULL, 323, 176, 544, 172, 540, 19, 60, 126, 388, 8, 26, 232, 61, 828, 265, 306, 170, 616, 201, 53, 85, 154, 43, 63, 68, 20, @base + 37, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-11-28 08:55:00', NULL, 1, NULL, NULL, 1779, 1360, 775, 1118, 627, 224, 128, 348, 193, 46, 26, 504, 157, 1015, 315, 298, 139, 586, 523, 485, 86, 163, 434, 62, 63, 20, @base + 38, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-29 08:43:00', NULL, 1, NULL, NULL, 321, 174, 539, 168, 521, 19, 59, 126, 392, 8, 24, 224, 58, 861, 264, 316, 176, 606, 181, 50, 80, 143, 41, 62, 70, 20, @base + 39, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-11-29 08:58:00', NULL, 1, NULL, NULL, 1715, 1288, 739, 1096, 631, 218, 127, 354, 205, 42, 24, 487, 152, 999, 322, 315, 135, 614, 519, 512, 86, 158, 431, 58, 67, 20, @base + 40, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-11-30 08:39:00', NULL, 1, NULL, NULL, 307, 171, 550, 167, 543, 19, 63, 122, 392, 8, 26, 233, 59, 867, 267, 308, 169, 635, 188, 50, 82, 151, 43, 62, 66, 20, @base + 41, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-11-30 08:51:00', NULL, 1, NULL, NULL, 1700, 1315, 770, 1100, 640, 210, 122, 354, 207, 44, 26, 490, 159, 1060, 309, 309, 138, 597, 509, 519, 84, 161, 450, 61, 68, 20, @base + 42, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-01 08:39:00', NULL, 1, NULL, NULL, 331, 179, 548, 171, 523, 20, 61, 128, 390, 8, 26, 227, 61, 850, 282, 304, 168, 612, 194, 54, 84, 154, 43, 56, 66, 20, @base + 43, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-01 08:50:00', NULL, 1, NULL, NULL, 1787, 1328, 744, 1111, 619, 221, 125, 360, 202, 45, 26, 503, 152, 999, 324, 297, 136, 613, 514, 500, 89, 155, 432, 62, 68, 20, @base + 44, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-02 08:37:00', NULL, 1, NULL, NULL, 326, 177, 543, 165, 502, 19, 59, 122, 367, 8, 25, 226, 60, 834, 264, 303, 176, 571, 190, 48, 84, 150, 41, 62, 66, 20, @base + 45, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-02 08:57:00', NULL, 1, NULL, NULL, 1670, 1310, 780, 1083, 636, 213, 126, 347, 204, 42, 24, 490, 163, 999, 317, 317, 137, 615, 498, 504, 88, 157, 440, 61, 63, 20, @base + 46, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-03 08:32:00', NULL, 1, NULL, NULL, 318, 174, 542, 166, 520, 20, 62, 129, 409, 8, 26, 221, 58, 870, 263, 296, 169, 591, 190, 51, 83, 148, 44, 58, 66, 20, @base + 47, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-03 08:48:00', NULL, 1, NULL, NULL, 1711, 1292, 744, 1110, 646, 216, 126, 352, 204, 45, 26, 475, 162, 1056, 309, 296, 140, 596, 527, 469, 93, 166, 427, 61, 63, 20, @base + 48, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-04 08:36:00', NULL, 1, NULL, NULL, 313, 175, 557, 163, 515, 19, 58, 121, 380, 8, 24, 231, 59, 883, 265, 312, 165, 624, 195, 52, 84, 152, 41, 58, 64, 20, @base + 49, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-04 08:57:00', NULL, 1, NULL, NULL, 1796, 1378, 783, 1160, 658, 225, 128, 366, 207, 42, 24, 467, 162, 1055, 310, 311, 137, 585, 518, 500, 82, 158, 450, 60, 67, 20, @base + 50, N'RD-51100738');
    PRINT 'Inserted records through 50';
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-05 08:34:00', NULL, 1, NULL, NULL, 324, 174, 534, 167, 512, 19, 60, 131, 414, 8, 26, 236, 60, 873, 270, 309, 175, 603, 192, 49, 85, 148, 43, 63, 67, 20, @base + 51, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-05 08:56:00', NULL, 1, NULL, NULL, 1748, 1315, 749, 1094, 617, 221, 127, 364, 210, 44, 25, 492, 161, 1017, 319, 310, 133, 597, 543, 506, 88, 156, 424, 61, 68, 20, @base + 52, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-06 08:36:00', NULL, 1, NULL, NULL, 325, 177, 546, 171, 529, 18, 57, 125, 385, 8, 24, 226, 61, 859, 266, 321, 171, 635, 189, 50, 76, 150, 40, 61, 66, 20, @base + 53, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-06 08:53:00', NULL, 1, NULL, NULL, 1765, 1335, 759, 1137, 649, 221, 127, 360, 205, 41, 24, 486, 156, 1089, 314, 309, 141, 606, 532, 544, 83, 158, 426, 60, 67, 20, @base + 54, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-07 08:37:00', NULL, 1, NULL, NULL, 315, 178, 566, 167, 529, 20, 62, 121, 376, 8, 26, 224, 62, 881, 259, 303, 172, 582, 192, 49, 80, 149, 44, 61, 67, 20, @base + 55, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-07 08:54:00', NULL, 1, NULL, NULL, 1761, 1344, 769, 1147, 659, 217, 123, 350, 196, 46, 26, 491, 155, 1080, 311, 303, 140, 631, 500, 521, 91, 156, 417, 61, 69, 20, @base + 56, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-08 08:40:00', NULL, 1, NULL, NULL, 317, 177, 561, 168, 528, 19, 59, 125, 394, 8, 25, 218, 59, 860, 269, 298, 172, 615, 195, 52, 81, 149, 41, 63, 66, 20, @base + 57, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-08 08:48:00', NULL, 1, NULL, NULL, 1728, 1325, 767, 1121, 648, 220, 129, 355, 204, 43, 24, 474, 160, 1046, 302, 312, 144, 605, 500, 488, 89, 161, 453, 60, 65, 20, @base + 58, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-09 08:32:00', NULL, 1, NULL, NULL, 309, 169, 536, 168, 542, 20, 61, 123, 394, 8, 26, 215, 58, 873, 268, 310, 166, 601, 192, 53, 82, 155, 43, 60, 69, 20, @base + 59, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-09 08:50:00', NULL, 1, NULL, NULL, 1786, 1311, 730, 1150, 653, 219, 123, 367, 208, 45, 26, 495, 160, 999, 325, 309, 137, 620, 494, 532, 80, 162, 450, 60, 65, 20, @base + 60, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-10 08:30:00', NULL, 1, NULL, NULL, 321, 178, 557, 167, 518, 18, 58, 124, 383, 8, 24, 232, 59, 870, 267, 313, 172, 593, 197, 52, 79, 150, 41, 60, 65, 20, @base + 61, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-10 08:46:00', NULL, 1, NULL, NULL, 1757, 1322, 752, 1087, 608, 224, 130, 370, 214, 42, 24, 500, 159, 1068, 319, 304, 140, 592, 520, 506, 87, 154, 449, 60, 67, 20, @base + 62, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-11 08:44:00', NULL, 1, NULL, 1, 730, 462, 621, 424, 573, 57, 74, 231, 307, 18, 24, 399, 119, 919, 296, 313, 153, 552, 397, 244, 88, 161, 214, 60, 66, 20, @base + 63, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-11 08:50:00', NULL, 1, NULL, NULL, 1778, 1347, 765, 1171, 674, 224, 128, 348, 192, 45, 26, 493, 153, 1049, 313, 305, 142, 600, 504, 501, 87, 159, 429, 60, 66, 20, @base + 64, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-12 08:43:00', NULL, 1, NULL, NULL, 731, 467, 631, 428, 580, 55, 73, 242, 331, 17, 23, 399, 119, 920, 275, 308, 148, 591, 400, 244, 90, 161, 220, 60, 65, 20, @base + 65, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-12 08:52:00', NULL, 1, NULL, NULL, 1791, 1365, 774, 1164, 663, 223, 126, 361, 203, 43, 24, 484, 162, 1037, 334, 294, 140, 602, 515, 487, 87, 164, 421, 60, 66, 20, @base + 66, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-13 08:33:00', NULL, 1, NULL, NULL, 775, 493, 645, 427, 556, 58, 76, 251, 329, 18, 24, 395, 119, 976, 286, 315, 143, 573, 373, 248, 92, 160, 221, 61, 65, 20, @base + 67, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-13 08:45:00', NULL, 1, NULL, NULL, 1736, 1324, 762, 1117, 642, 218, 126, 355, 203, 45, 26, 514, 149, 1053, 323, 303, 135, 616, 503, 512, 87, 169, 416, 59, 70, 20, @base + 68, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-14 08:41:00', NULL, 1, NULL, NULL, 733, 476, 648, 433, 591, 54, 75, 247, 339, 17, 22, 398, 118, 938, 302, 306, 148, 603, 383, 242, 90, 153, 221, 60, 67, 20, @base + 69, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-14 08:47:00', NULL, 1, NULL, NULL, 1691, 1305, 765, 1075, 621, 214, 125, 352, 207, 42, 24, 511, 154, 1056, 317, 299, 140, 598, 515, 496, 87, 163, 431, 61, 67, 20, @base + 70, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-15 08:33:00', NULL, 1, NULL, NULL, 750, 474, 627, 433, 577, 57, 74, 245, 327, 17, 23, 398, 121, 930, 292, 312, 143, 563, 378, 250, 85, 165, 218, 60, 65, 20, @base + 71, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-15 08:45:00', NULL, 1, NULL, NULL, 1780, 1349, 765, 1134, 641, 224, 128, 364, 206, 44, 25, 496, 152, 1058, 317, 287, 140, 597, 529, 516, 92, 163, 437, 60, 65, 20, @base + 72, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-16 08:41:00', NULL, 1, NULL, NULL, 749, 472, 626, 430, 571, 54, 72, 239, 317, 16, 22, 410, 118, 992, 303, 304, 144, 565, 383, 256, 92, 154, 214, 61, 68, 20, @base + 73, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-16 08:55:00', NULL, 1, NULL, NULL, 1755, 1302, 735, 1082, 605, 222, 128, 360, 206, 41, 23, 500, 152, 1005, 308, 298, 149, 608, 515, 487, 89, 166, 423, 63, 66, 20, @base + 74, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-17 08:44:00', NULL, 1, NULL, NULL, 763, 478, 625, 441, 583, 58, 77, 249, 330, 18, 24, 405, 115, 961, 296, 316, 150, 604, 392, 253, 89, 159, 220, 61, 67, 20, @base + 75, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-17 08:53:00', NULL, 1, NULL, NULL, 1808, 1351, 755, 1144, 640, 219, 122, 376, 213, 46, 26, 481, 163, 1034, 314, 303, 143, 599, 507, 500, 91, 159, 449, 59, 66, 20, @base + 76, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-18 08:31:00', NULL, 1, NULL, NULL, 744, 485, 656, 430, 575, 55, 74, 244, 328, 17, 23, 410, 119, 991, 281, 308, 152, 577, 372, 244, 86, 156, 222, 63, 67, 20, @base + 77, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-18 08:56:00', NULL, 1, NULL, NULL, 1757, 1315, 745, 1104, 623, 214, 121, 362, 207, 43, 24, 486, 159, 1077, 318, 299, 138, 600, 532, 485, 87, 159, 457, 59, 68, 20, @base + 78, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-19 08:39:00', NULL, 1, NULL, NULL, 746, 478, 641, 436, 586, 57, 77, 240, 319, 18, 24, 387, 120, 957, 286, 313, 143, 556, 383, 259, 90, 158, 224, 61, 68, 20, @base + 79, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-19 08:52:00', NULL, 1, NULL, NULL, 1753, 1359, 786, 1106, 626, 213, 120, 359, 205, 45, 26, 490, 158, 1039, 319, 309, 134, 603, 516, 512, 82, 161, 450, 61, 64, 20, @base + 80, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-20 08:33:00', NULL, 1, NULL, NULL, 753, 478, 634, 433, 575, 54, 71, 243, 323, 16, 22, 402, 121, 962, 306, 305, 138, 573, 363, 242, 88, 161, 222, 59, 66, 20, @base + 81, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-20 08:51:00', NULL, 1, NULL, NULL, 1776, 1372, 787, 1166, 670, 218, 123, 371, 212, 42, 24, 509, 153, 1026, 323, 308, 134, 593, 530, 497, 88, 158, 431, 62, 69, 20, @base + 82, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-21 08:37:00', NULL, 1, NULL, NULL, 720, 471, 647, 421, 575, 58, 73, 241, 334, 18, 24, 411, 118, 931, 302, 314, 143, 582, 385, 259, 89, 155, 221, 60, 67, 20, @base + 83, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-21 08:53:00', NULL, 1, NULL, NULL, 1711, 1337, 785, 1118, 653, 213, 123, 355, 207, 45, 26, 484, 155, 1022, 328, 292, 141, 618, 517, 468, 89, 163, 455, 62, 67, 20, @base + 84, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-22 08:41:00', NULL, 1, NULL, NULL, 759, 489, 651, 432, 568, 55, 74, 243, 321, 17, 23, 427, 117, 949, 303, 308, 145, 591, 390, 247, 94, 163, 215, 61, 65, 20, @base + 85, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-22 08:52:00', NULL, 1, NULL, NULL, 1809, 1356, 759, 1152, 646, 217, 120, 359, 199, 43, 24, 515, 154, 1076, 315, 298, 138, 610, 531, 535, 87, 165, 438, 61, 66, 20, @base + 86, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-23 08:37:00', NULL, 1, NULL, NULL, 743, 485, 657, 431, 578, 58, 75, 241, 322, 18, 24, 396, 120, 932, 302, 315, 146, 559, 390, 256, 91, 165, 221, 62, 67, 20, @base + 87, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-23 08:59:00', NULL, 1, NULL, NULL, 1726, 1342, 783, 1113, 642, 211, 121, 357, 206, 45, 26, 515, 154, 1065, 315, 307, 135, 593, 509, 534, 85, 157, 436, 62, 65, 20, @base + 88, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-24 08:34:00', NULL, 1, NULL, NULL, 781, 487, 628, 440, 567, 54, 75, 251, 327, 17, 22, 399, 114, 946, 289, 306, 144, 572, 382, 271, 86, 160, 214, 60, 67, 20, @base + 89, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-24 08:48:00', NULL, 1, NULL, NULL, 1730, 1342, 781, 1129, 655, 220, 128, 351, 201, 42, 24, 481, 162, 1056, 322, 306, 141, 601, 515, 492, 87, 159, 437, 60, 66, 20, @base + 90, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-25 08:37:00', NULL, 1, NULL, NULL, 757, 479, 632, 442, 588, 57, 74, 243, 322, 17, 23, 407, 115, 920, 303, 311, 152, 580, 360, 243, 91, 158, 234, 61, 66, 20, @base + 91, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'NOBLE', 0, N'2026-12-25 08:48:00', NULL, 1, NULL, NULL, 1742, 1330, 765, 1143, 663, 213, 121, 357, 204, 44, 25, 513, 160, 1034, 313, 315, 146, 613, 506, 510, 87, 159, 431, 62, 66, 20, @base + 92, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-26 08:38:00', NULL, 1, NULL, 1, 320, 180, 568, 172, 544, 20, 61, 125, 388, 8, 26, 225, 61, 867, 265, 300, 173, 607, 199, 52, 81, 154, 43, 62, 67, 20, @base + 93, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-26 08:47:00', NULL, 1, NULL, NULL, 748, 492, 668, 430, 572, 53, 80, 242, 323, 16, 22, 406, 117, 923, 286, 304, 146, 608, 374, 238, 88, 153, 230, 62, 67, 20, @base + 94, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-27 08:38:00', NULL, 1, NULL, NULL, 318, 176, 555, 159, 485, 19, 59, 126, 395, 8, 25, 225, 60, 880, 274, 299, 172, 588, 186, 51, 82, 149, 41, 63, 67, 20, @base + 95, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-27 08:50:00', NULL, 1, NULL, NULL, 742, 473, 632, 434, 585, 58, 78, 242, 326, 18, 24, 412, 119, 992, 284, 316, 146, 564, 375, 254, 87, 163, 220, 60, 64, 20, @base + 96, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-28 08:44:00', NULL, 1, NULL, NULL, 326, 178, 551, 168, 515, 20, 62, 130, 404, 8, 26, 222, 60, 860, 266, 302, 181, 593, 193, 53, 81, 147, 44, 60, 68, 20, @base + 97, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-28 08:52:00', NULL, 1, NULL, NULL, 764, 483, 635, 437, 575, 55, 76, 240, 313, 17, 23, 388, 123, 930, 297, 308, 145, 573, 386, 258, 90, 156, 225, 62, 66, 20, @base + 98, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-29 08:36:00', NULL, 1, NULL, NULL, 318, 175, 547, 164, 511, 19, 58, 125, 392, 8, 24, 222, 62, 859, 270, 312, 177, 597, 197, 52, 88, 151, 41, 59, 67, 20, @base + 99, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-29 08:55:00', NULL, 1, NULL, NULL, 714, 466, 643, 419, 575, 58, 75, 235, 322, 18, 24, 389, 121, 907, 276, 314, 153, 579, 386, 243, 90, 168, 222, 60, 65, 20, @base + 100, N'RD-51100738');
    PRINT 'Inserted records through 100';
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-30 08:43:00', NULL, 1, NULL, NULL, 325, 182, 567, 171, 529, 19, 60, 125, 382, 8, 25, 226, 58, 868, 272, 308, 182, 611, 193, 46, 84, 150, 43, 62, 65, 20, @base + 101, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-30 08:56:00', NULL, 1, NULL, NULL, 731, 472, 641, 430, 584, 54, 74, 238, 323, 17, 22, 413, 120, 945, 292, 306, 149, 559, 372, 246, 89, 159, 221, 63, 70, 20, @base + 102, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2026-12-31 08:42:00', NULL, 1, NULL, NULL, 326, 173, 527, 173, 538, 18, 57, 129, 403, 8, 24, 222, 59, 867, 279, 295, 175, 622, 195, 55, 83, 151, 40, 59, 64, 20, @base + 103, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2026-12-31 08:46:00', NULL, 1, NULL, NULL, 752, 492, 664, 439, 588, 58, 73, 242, 320, 18, 24, 406, 120, 992, 296, 314, 136, 585, 368, 237, 90, 160, 221, 60, 66, 20, @base + 104, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-01 08:34:00', NULL, 1, NULL, NULL, 309, 173, 557, 164, 525, 19, 59, 127, 404, 8, 26, 225, 59, 827, 266, 308, 172, 610, 191, 51, 81, 149, 43, 58, 65, 20, @base + 105, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-01 08:56:00', NULL, 1, NULL, NULL, 750, 474, 628, 439, 589, 58, 78, 242, 322, 18, 24, 416, 119, 938, 310, 305, 147, 587, 374, 248, 87, 167, 223, 62, 65, 20, @base + 106, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-02 08:43:00', NULL, 1, NULL, NULL, 321, 182, 579, 168, 525, 19, 60, 125, 397, 8, 25, 222, 59, 866, 266, 299, 166, 604, 202, 51, 87, 149, 42, 60, 65, 20, @base + 107, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-02 08:47:00', NULL, 1, NULL, NULL, 769, 485, 634, 450, 596, 55, 72, 250, 330, 17, 22, 406, 115, 908, 291, 307, 147, 565, 388, 253, 86, 158, 222, 62, 69, 20, @base + 108, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-03 08:36:00', NULL, 1, NULL, NULL, 325, 176, 543, 167, 511, 19, 60, 128, 379, 8, 26, 220, 58, 856, 273, 318, 175, 626, 190, 52, 80, 156, 44, 61, 67, 20, @base + 109, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-03 08:48:00', NULL, 1, NULL, NULL, 761, 491, 655, 423, 548, 58, 77, 247, 327, 18, 24, 404, 118, 915, 301, 317, 145, 598, 388, 248, 92, 158, 227, 59, 65, 20, @base + 110, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-04 08:36:00', NULL, 1, NULL, NULL, 316, 174, 545, 167, 527, 19, 61, 124, 386, 8, 24, 225, 61, 865, 270, 319, 170, 613, 193, 50, 80, 149, 41, 59, 65, 20, @base + 111, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-04 08:50:00', NULL, 1, NULL, NULL, 753, 478, 635, 434, 577, 55, 73, 238, 312, 17, 22, 408, 121, 902, 277, 303, 143, 572, 400, 246, 91, 159, 215, 60, 66, 20, @base + 112, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-05 08:32:00', NULL, 1, NULL, NULL, 324, 185, 586, 169, 524, 20, 61, 126, 395, 8, 26, 226, 60, 900, 263, 309, 167, 623, 200, 50, 86, 153, 43, 63, 63, 20, @base + 113, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-05 08:59:00', NULL, 1, NULL, NULL, 757, 479, 632, 431, 568, 57, 75, 242, 318, 18, 23, 402, 124, 957, 293, 325, 144, 600, 386, 248, 91, 157, 218, 60, 66, 20, @base + 114, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-06 08:38:00', NULL, 1, NULL, NULL, 334, 180, 545, 174, 531, 20, 60, 123, 383, 8, 24, 226, 58, 847, 260, 302, 171, 603, 187, 51, 85, 148, 40, 63, 66, 20, @base + 115, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-06 08:54:00', NULL, 1, NULL, NULL, 768, 494, 654, 432, 561, 54, 74, 248, 327, 16, 22, 400, 118, 992, 305, 315, 148, 596, 393, 245, 91, 154, 208, 61, 67, 20, @base + 116, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-07 08:35:00', NULL, 1, NULL, NULL, 319, 173, 539, 165, 514, 18, 56, 128, 383, 8, 26, 225, 61, 833, 267, 300, 171, 588, 197, 51, 80, 152, 44, 58, 70, 20, @base + 117, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-07 08:57:00', NULL, 1, NULL, NULL, 733, 473, 640, 428, 579, 59, 74, 238, 322, 18, 24, 389, 119, 965, 294, 312, 149, 587, 388, 251, 87, 164, 232, 60, 67, 20, @base + 118, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-08 08:40:00', NULL, 1, NULL, NULL, 326, 174, 530, 168, 516, 20, 63, 125, 384, 8, 25, 235, 60, 857, 270, 303, 170, 626, 201, 47, 78, 148, 42, 60, 67, 20, @base + 119, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-08 08:56:00', NULL, 1, NULL, NULL, 782, 483, 620, 436, 558, 55, 76, 252, 329, 17, 23, 414, 121, 943, 283, 315, 142, 596, 372, 236, 89, 168, 224, 60, 67, 20, @base + 120, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-09 08:44:00', NULL, 1, NULL, NULL, 315, 177, 565, 166, 526, 19, 59, 127, 404, 8, 26, 224, 59, 852, 272, 307, 179, 595, 188, 49, 85, 153, 43, 61, 65, 20, @base + 121, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-09 08:46:00', NULL, 1, NULL, NULL, 741, 472, 632, 437, 592, 58, 74, 235, 311, 18, 24, 392, 119, 967, 285, 316, 147, 562, 380, 242, 89, 157, 214, 60, 65, 20, @base + 122, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'1', N'NOBLE', 0, N'2027-01-10 08:30:00', NULL, 1, NULL, NULL, 321, 175, 542, 170, 531, 19, 59, 124, 388, 8, 24, 235, 60, 854, 260, 300, 173, 603, 192, 53, 84, 150, 41, 59, 65, 20, @base + 123, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'NOBLE', 0, N'2027-01-10 08:49:00', NULL, 1, NULL, NULL, 749, 479, 639, 435, 581, 54, 72, 244, 327, 17, 22, 384, 117, 940, 292, 301, 142, 590, 378, 251, 91, 158, 215, 59, 66, 20, @base + 124, N'RD-51100738');
    PRINT 'Inserted records through 124';

    PRINT '--- SampleID = ID ---';
    UPDATE r SET SampleID = r.ID
    FROM dbo.QcLjRecord r
    WHERE RTRIM(r.FileNo) IN ('1','2','3')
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
    SELECT @nrec = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) IN ('1','2','3');
    SELECT @n1 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '1';
    SELECT @n2 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '2';
    SELECT @n3 = COUNT(*) FROM dbo.QcLjRecord WHERE RTRIM(FileNo) = '3';
    SELECT @wbc = WBC_Ref, @hgb = HGB_Ref FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '1';

    IF @lot1 <> N'BC2611BL' OR @lot2 <> N'BC2611BN' OR @lot3 <> N'BC2611BH'
    BEGIN
        RAISERROR('Lot numbers on File 1-3 are not BC2611B L/N/H', 16, 1);
    END
    IF @nrec <> 124 OR @n1 <> 47 OR @n2 <> 47 OR @n3 <> 30
    BEGIN
        RAISERROR('File 1-3 row counts failed: total=%d (1=%d 2=%d 3=%d), expected 124 (47/47/30)', 16, 1, @nrec, @n1, @n2, @n3);
    END
    IF @wbc <> 315 OR @hgb <> 62
    BEGIN
        RAISERROR('File 1 WBC/HGB Ref failed: WBC=%d HGB=%d (expected 315 / 62)', 16, 1, @wbc, @hgb);
    END

    IF EXISTS (
        SELECT e.FileNo
        FROM (SELECT '1' FileNo, 47 expected UNION ALL SELECT '2' FileNo, 47 expected UNION ALL SELECT '3' FileNo, 30 expected) e
        LEFT JOIN (
            SELECT RTRIM(FileNo) FileNo, COUNT(*) n
            FROM dbo.QcLjRecord
            WHERE RTRIM(FileNo) IN ('1','2','3')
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
WHERE RTRIM(FileNo) IN ('1','2','3')
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT RTRIM(FileNo) AS FileNo, COUNT(*) AS n, MIN(QcDateTime) AS first_run, MAX(QcDateTime) AS last_run
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ('1','2','3')
GROUP BY RTRIM(FileNo)
ORDER BY CONVERT(int, RTRIM(FileNo));

SELECT COUNT(*) AS records_1_2_3
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ('1','2','3');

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
