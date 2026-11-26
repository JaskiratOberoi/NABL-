/*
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
  Inserted: 14 days x File 2+3 = 28 Service Engineer rows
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
      AND RTRIM(FileNo) IN ('1','2','3','67','68','69')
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
      AND RTRIM(FileNo) IN ('1','2','3','67','68','69')
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2027-02-01 00:00:00';
    PRINT 'Deleted ' + CONVERT(varchar(12), @@ROWCOUNT) + ' NOBLE row(s)';

    PRINT '--- insert 12-25 Nov 2026 File 2 Normal + File 3 High ---';
    DECLARE @base int;
    SELECT @base = ISNULL(MAX(TestSeq), 0) FROM dbo.QcLjRecord;
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-12 08:20:00', NULL, 1, NULL, NULL, 809, 507, 635, 515, 640, 27, 33, 249, 307, 10, 13, 417, 118, 972, 273, 281, 140, 548, 399, 269, 89, 169, 251, 45, 52, 20, @base + 1, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-12 08:32:00', NULL, 1, NULL, NULL, 1790, 1321, 722, 1207, 671, 193, 106, 372, 203, 37, 21, 491, 152, 1034, 296, 283, 133, 581, 510, 532, 91, 159, 476, 50, 67, 20, @base + 2, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-13 08:22:00', NULL, 1, NULL, NULL, 813, 493, 604, 515, 638, 28, 34, 253, 313, 10, 13, 427, 121, 932, 281, 303, 135, 550, 393, 281, 87, 163, 254, 46, 52, 20, @base + 3, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-13 08:35:00', NULL, 1, NULL, NULL, 1853, 1390, 755, 1237, 674, 198, 108, 396, 216, 37, 20, 493, 147, 1051, 300, 286, 134, 573, 535, 544, 92, 170, 486, 51, 64, 20, @base + 4, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-14 08:25:00', NULL, 1, NULL, NULL, 809, 494, 609, 517, 643, 28, 34, 257, 322, 10, 13, 416, 116, 946, 277, 292, 139, 556, 397, 281, 87, 167, 251, 46, 54, 20, @base + 5, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-14 08:31:00', NULL, 1, NULL, NULL, 1755, 1345, 758, 1162, 645, 191, 107, 380, 214, 37, 21, 509, 147, 1026, 296, 281, 142, 569, 540, 513, 94, 178, 524, 50, 66, 20, @base + 6, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-15 08:22:00', NULL, 1, NULL, NULL, 800, 492, 613, 519, 655, 27, 34, 253, 318, 10, 12, 415, 116, 944, 274, 293, 139, 547, 385, 281, 91, 161, 245, 44, 55, 20, @base + 7, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-15 08:35:00', NULL, 1, NULL, NULL, 1927, 1459, 781, 1254, 661, 201, 105, 401, 211, 37, 20, 501, 147, 1008, 296, 288, 134, 574, 514, 529, 94, 172, 480, 51, 66, 20, @base + 8, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-16 08:26:00', NULL, 1, NULL, NULL, 789, 492, 621, 507, 641, 27, 34, 247, 310, 10, 13, 414, 117, 924, 275, 281, 139, 552, 411, 277, 89, 166, 249, 45, 53, 20, @base + 9, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-16 08:34:00', NULL, 1, NULL, NULL, 1891, 1387, 737, 1216, 642, 203, 109, 395, 211, 39, 21, 508, 151, 1047, 301, 281, 136, 572, 506, 531, 92, 163, 498, 49, 68, 20, @base + 10, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-17 08:24:00', NULL, 1, NULL, NULL, 818, 513, 639, 514, 631, 28, 35, 260, 323, 10, 13, 420, 125, 990, 273, 289, 138, 584, 376, 281, 87, 161, 245, 45, 53, 20, @base + 11, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-17 08:29:00', NULL, 1, NULL, NULL, 1838, 1394, 764, 1228, 671, 198, 108, 395, 217, 38, 21, 514, 149, 1049, 296, 290, 132, 584, 516, 534, 93, 178, 475, 51, 67, 20, @base + 12, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-18 08:26:00', NULL, 1, NULL, NULL, 808, 506, 633, 514, 638, 27, 33, 254, 317, 10, 13, 412, 122, 948, 279, 283, 142, 550, 395, 281, 86, 162, 244, 45, 53, 20, @base + 13, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-18 08:33:00', NULL, 1, NULL, NULL, 1865, 1417, 772, 1235, 667, 197, 106, 392, 211, 37, 20, 506, 149, 1043, 296, 283, 137, 567, 528, 538, 93, 165, 495, 50, 66, 20, @base + 14, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-19 08:26:00', NULL, 1, NULL, NULL, 779, 480, 605, 513, 662, 27, 35, 247, 315, 10, 13, 425, 115, 953, 272, 286, 133, 558, 395, 277, 83, 163, 233, 45, 52, 20, @base + 15, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-19 08:27:00', NULL, 1, NULL, NULL, 1752, 1321, 737, 1177, 659, 197, 112, 380, 214, 36, 20, 525, 148, 1024, 299, 288, 133, 563, 524, 527, 96, 158, 478, 49, 65, 20, @base + 16, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-20 08:25:00', NULL, 1, NULL, NULL, 778, 474, 594, 487, 611, 27, 34, 244, 309, 10, 13, 407, 122, 991, 272, 281, 144, 578, 406, 281, 89, 160, 247, 45, 54, 20, @base + 17, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-20 08:29:00', NULL, 1, NULL, NULL, 1812, 1336, 726, 1214, 669, 189, 102, 391, 217, 36, 20, 483, 156, 1020, 296, 294, 131, 573, 529, 512, 93, 163, 492, 49, 63, 20, @base + 18, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-21 08:24:00', NULL, 1, NULL, NULL, 797, 495, 620, 505, 631, 26, 33, 257, 326, 11, 14, 423, 116, 959, 280, 290, 139, 567, 404, 281, 87, 161, 245, 45, 55, 20, @base + 19, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-21 08:31:00', NULL, 1, NULL, NULL, 1837, 1360, 736, 1218, 663, 196, 106, 382, 206, 37, 20, 513, 147, 1044, 296, 295, 137, 574, 522, 525, 90, 160, 484, 50, 67, 20, @base + 20, N'RD-51100738');
    PRINT 'Inserted records through 20';
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-22 08:25:00', NULL, 1, NULL, NULL, 812, 512, 641, 523, 653, 27, 33, 260, 325, 11, 13, 410, 120, 952, 273, 281, 142, 561, 399, 281, 86, 159, 242, 43, 54, 20, @base + 21, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-22 08:31:00', NULL, 1, NULL, NULL, 1779, 1332, 736, 1174, 647, 194, 108, 379, 210, 35, 19, 505, 150, 1026, 296, 295, 141, 572, 515, 515, 93, 165, 451, 50, 66, 20, @base + 22, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-23 08:22:00', NULL, 1, NULL, NULL, 772, 492, 635, 493, 626, 26, 34, 244, 311, 10, 13, 408, 122, 940, 272, 284, 143, 555, 384, 275, 89, 167, 237, 45, 54, 20, @base + 23, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-23 08:28:00', NULL, 1, NULL, NULL, 1753, 1300, 719, 1182, 663, 185, 102, 381, 215, 36, 20, 527, 149, 1045, 304, 281, 135, 593, 505, 528, 94, 164, 496, 50, 67, 20, @base + 24, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-24 08:21:00', NULL, 1, NULL, NULL, 821, 498, 608, 524, 647, 28, 34, 249, 302, 11, 13, 426, 120, 963, 280, 299, 138, 558, 413, 281, 88, 164, 253, 44, 56, 20, @base + 25, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-24 08:33:00', NULL, 1, NULL, NULL, 1850, 1385, 752, 1207, 650, 199, 108, 386, 208, 37, 20, 527, 147, 990, 296, 291, 131, 555, 488, 541, 93, 171, 499, 51, 66, 20, @base + 26, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'2', N'Service Engineer', 0, N'2026-11-25 08:20:00', NULL, 1, NULL, NULL, 782, 498, 638, 496, 625, 27, 34, 254, 327, 10, 13, 428, 115, 973, 274, 298, 142, 562, 402, 281, 86, 163, 243, 46, 53, 20, @base + 27, N'RD-51100738');
    INSERT INTO dbo.QcLjRecord ([FileNo], [Operator], [IsCounting], [QcDateTime], [QcTime], [LoseCtrlCode], [LoseCtrlReason], [NewBottle], [WBC], [Bas#], [Bas_Percent], [Neu#], [Neu_Percent], [Eos#], [Eos_Percent], [Lym#], [Lym_Percent], [Mon#], [Mon_Percent], [RBC], [HGB], [MCV], [MCH], [MCHC], [RDW_CV], [RDW_SD], [HCT], [PLT], [MPV], [PDW], [PCT], [GRAN_X], [GRAN_Y], [GRAN_YW], [TestSeq], [InstrumentSN]) VALUES (N'3', N'Service Engineer', 0, N'2026-11-25 08:28:00', NULL, 1, NULL, NULL, 1784, 1352, 751, 1199, 666, 194, 107, 387, 216, 37, 20, 488, 147, 1020, 302, 287, 132, 577, 547, 548, 91, 165, 486, 50, 65, 20, @base + 28, N'RD-51100738');
    PRINT 'Inserted records through 28';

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
      AND RTRIM(FileNo) IN ('1','2','3','67','68','69')
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2027-02-01 00:00:00';

    IF @n12 <> 28
    BEGIN
        RAISERROR('12-25 Nov insert count failed: got %d, expected 28', 16, 1, @n12);
    END
    IF @nnoble <> 0
    BEGIN
        RAISERROR('NOBLE rows still present in 12 Nov-Jan window: %d', 16, 1, @nnoble);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - trimmed NOBLE 12 Nov-Jan; added 28 photo-seeded runs 12-25 Nov.';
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
