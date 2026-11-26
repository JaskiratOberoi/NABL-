/*
Noble Diagnostic Centre - Mindray BC-5380 (BC5300DataBase)
Change HGB target/limit on File 1 and File 3 only.

  File 1 Low  BC2611BL  HGB 59 +/- 5   (Settings 5.9 +/- 0.5 g/dL)
  File 3 High BC2611BH  HGB 154 +/- 8  (Settings 15.4 +/- 0.8 g/dL)

File 2 is not changed. QcLjRecord runs are not changed.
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

    UPDATE dbo.QcLjRefLimit
    SET [HGB_Ref] = 59,
        [HGB_Limit] = 5,
        [ModifiedDataTime] = GETDATE()
    WHERE RTRIM(FileNo) = '1';
    IF @@ROWCOUNT <> 1
    BEGIN
        RAISERROR('File 1 HGB update touched the wrong number of rows', 16, 1);
    END
    PRINT 'File 1 HGB -> 59 +/- 5';

    UPDATE dbo.QcLjRefLimit
    SET [HGB_Ref] = 154,
        [HGB_Limit] = 8,
        [ModifiedDataTime] = GETDATE()
    WHERE RTRIM(FileNo) = '3';
    IF @@ROWCOUNT <> 1
    BEGIN
        RAISERROR('File 3 HGB update touched the wrong number of rows', 16, 1);
    END
    PRINT 'File 3 HGB -> 154 +/- 8';

    DECLARE @h1 int;
    DECLARE @l1 int;
    DECLARE @h3 int;
    DECLARE @l3 int;
    DECLARE @h2 int;
    DECLARE @l2 int;
    SELECT @h1 = HGB_Ref, @l1 = HGB_Limit FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '1';
    SELECT @h3 = HGB_Ref, @l3 = HGB_Limit FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '3';
    SELECT @h2 = HGB_Ref, @l2 = HGB_Limit FROM dbo.QcLjRefLimit WHERE RTRIM(FileNo) = '2';

    IF @h1 <> 59 OR @l1 <> 5 OR @h3 <> 154 OR @l3 <> 8
    BEGIN
        RAISERROR('HGB check failed: File1=%d+/-%d File3=%d+/-%d', 16, 1, @h1, @l1, @h3, @l3);
    END
    IF @h2 <> 120 OR @l2 <> 6
    BEGIN
        RAISERROR('File 2 HGB was changed: %d +/- %d (expected 120 +/- 6)', 16, 1, @h2, @l2);
    END

    COMMIT TRANSACTION;
    PRINT 'COMMITTED - File 1 HGB 59+/-5, File 3 HGB 154+/-8, File 2 unchanged.';
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    PRINT 'ROLLED BACK - HGB ranges unchanged.';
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
SELECT RTRIM(FileNo) AS FileNo, RTRIM(LotNo) AS LotNo,
       HGB_Ref, HGB_Limit
FROM dbo.QcLjRefLimit
WHERE RTRIM(FileNo) IN ('1','2','3')
ORDER BY CONVERT(int, RTRIM(FileNo));
