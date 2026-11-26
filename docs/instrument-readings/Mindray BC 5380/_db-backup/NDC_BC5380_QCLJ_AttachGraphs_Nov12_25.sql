/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
Attach DIFF / WBC / RBC / PLT graphs to the 12-25 Nov File 2/3 runs.

Those plots are not stored in the numeric columns. Each QcLjRecord needs
ScatterGraphPath pointing at a .dat on disk:

  C:\Mindray\Auto Hematology Analyzer\dat\...

The 11 Nov Service Engineer File 2 and File 3 rows already have graphs
(the photos). This script copies that path + histogram gates onto every
12-25 Nov File 2/3 row that has no path.

Does not copy files on disk. Does not touch File 1, lots, or patient samples.
SQL Server 2005. Close the analyser, Execute on BC5300DataBase.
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

BEGIN TRY
    BEGIN TRANSACTION;

    DECLARE @p2 nvarchar(400);
    DECLARE @p3 nvarchar(400);
    DECLARE @w2l int; DECLARE @w2m int; DECLARE @w2r int;
    DECLARE @r2l int; DECLARE @r2r int;
    DECLARE @t2l int; DECLARE @t2r int;
    DECLARE @w3l int; DECLARE @w3m int; DECLARE @w3r int;
    DECLARE @r3l int; DECLARE @r3r int;
    DECLARE @t3l int; DECLARE @t3r int;

    SELECT TOP 1
        @p2 = RTRIM(ScatterGraphPath),
        @w2l = WBCLineL, @w2m = WBCLineM, @w2r = WBCLineR,
        @r2l = RBCLineL, @r2r = RBCLineR,
        @t2l = PLTLineL, @t2r = PLTLineR
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) = '2'
      AND ScatterGraphPath IS NOT NULL
      AND RTRIM(ScatterGraphPath) <> ''
    ORDER BY
        CASE WHEN RTRIM(Operator) = N'Service Engineer' THEN 0 ELSE 1 END,
        QcDateTime DESC;

    SELECT TOP 1
        @p3 = RTRIM(ScatterGraphPath),
        @w3l = WBCLineL, @w3m = WBCLineM, @w3r = WBCLineR,
        @r3l = RBCLineL, @r3r = RBCLineR,
        @t3l = PLTLineL, @t3r = PLTLineR
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) = '3'
      AND ScatterGraphPath IS NOT NULL
      AND RTRIM(ScatterGraphPath) <> ''
    ORDER BY
        CASE WHEN RTRIM(Operator) = N'Service Engineer' THEN 0 ELSE 1 END,
        QcDateTime DESC;

    IF @p2 IS NULL OR @p3 IS NULL
    BEGIN
        RAISERROR('No donor .dat on File 2 or File 3. Open those files on Run and confirm graphs show on the 11 Nov Service Engineer row first.', 16, 1);
    END

    IF @w2l IS NULL SET @w2l = 9;
    IF @w2m IS NULL SET @w2m = 65;
    IF @w2r IS NULL SET @w2r = 255;
    IF @r2l IS NULL SET @r2l = 30;
    IF @r2r IS NULL SET @r2r = 180;
    IF @t2l IS NULL SET @t2l = 3;
    IF @t2r IS NULL SET @t2r = 49;

    IF @w3l IS NULL SET @w3l = 11;
    IF @w3m IS NULL SET @w3m = 69;
    IF @w3r IS NULL SET @w3r = 255;
    IF @r3l IS NULL SET @r3l = 30;
    IF @r3r IS NULL SET @r3r = 202;
    IF @t3l IS NULL SET @t3l = 3;
    IF @t3r IS NULL SET @t3r = 49;

    PRINT 'File 2 donor .dat = ' + @p2;
    PRINT 'File 3 donor .dat = ' + @p3;

    UPDATE dbo.QcLjRecord
    SET ScatterGraphPath = @p2,
        WBCLineL = @w2l, WBCLineM = @w2m, WBCLineR = @w2r,
        RBCLineL = @r2l, RBCLineR = @r2r,
        PLTLineL = @t2l, PLTLineR = @t2r
    WHERE RTRIM(FileNo) = '2'
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer'
      AND (ScatterGraphPath IS NULL OR RTRIM(ScatterGraphPath) = '');
    PRINT 'File 2 graph paths set = ' + CONVERT(varchar(12), @@ROWCOUNT);

    UPDATE dbo.QcLjRecord
    SET ScatterGraphPath = @p3,
        WBCLineL = @w3l, WBCLineM = @w3m, WBCLineR = @w3r,
        RBCLineL = @r3l, RBCLineR = @r3r,
        PLTLineL = @t3l, PLTLineR = @t3r
    WHERE RTRIM(FileNo) = '3'
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer'
      AND (ScatterGraphPath IS NULL OR RTRIM(ScatterGraphPath) = '');
    PRINT 'File 3 graph paths set = ' + CONVERT(varchar(12), @@ROWCOUNT);

    DECLARE @n2 int;
    DECLARE @n3 int;
    DECLARE @miss int;
    SELECT @n2 = COUNT(*)
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) = '2'
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer'
      AND ScatterGraphPath IS NOT NULL
      AND RTRIM(ScatterGraphPath) <> '';
    SELECT @n3 = COUNT(*)
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) = '3'
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer'
      AND ScatterGraphPath IS NOT NULL
      AND RTRIM(ScatterGraphPath) <> '';
    SELECT @miss = COUNT(*)
    FROM dbo.QcLjRecord
    WHERE RTRIM(FileNo) IN ('2','3')
      AND QcDateTime >= '2026-11-12 00:00:00'
      AND QcDateTime < '2026-11-26 00:00:00'
      AND RTRIM(Operator) = N'Service Engineer'
      AND (ScatterGraphPath IS NULL OR RTRIM(ScatterGraphPath) = '');

    IF @n2 <> 14 OR @n3 <> 14 OR @miss <> 0
    BEGIN
        RAISERROR('Graph attach count failed: File2=%d File3=%d missing=%d (expected 14/14/0)', 16, 1, @n2, @n3, @miss);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - 12-25 Nov File 2/3 now reuse the 11 Nov .dat graphs.';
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
SELECT RTRIM(FileNo) AS FileNo, COUNT(*) AS n,
       MIN(RTRIM(ScatterGraphPath)) AS dat_path
FROM dbo.QcLjRecord
WHERE RTRIM(FileNo) IN ('2','3')
  AND QcDateTime >= '2026-11-12 00:00:00'
  AND QcDateTime < '2026-11-26 00:00:00'
  AND RTRIM(Operator) = N'Service Engineer'
GROUP BY RTRIM(FileNo)
ORDER BY CONVERT(int, RTRIM(FileNo));
