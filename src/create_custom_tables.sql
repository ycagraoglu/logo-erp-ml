/*
    Logo ERP Akıllı Tahmin Sistemi - Özel Tablo Oluşturma Scripti
    Bu script, yapay zeka sonuçlarının Logo SQL Server üzerinde kalıcı olarak saklanacağı
    özel (Custom) tabloları yaratır.
*/

-- ==============================================================================
-- 1. TAHSİLAT ÖNGÖRÜSÜ SONUÇ TABLOSU
-- (Gece çalışan scriptin AÇIK faturalar için tahminlerini yazacağı tablo)
-- ==============================================================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_TAHSILAT_ONGORU]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[USR_ML_TAHSILAT_ONGORU] (
        [ID] [int] IDENTITY(1,1) NOT NULL,
        [FICHENO] [varchar](51) NOT NULL,              -- Logonun Fatura Numarası
        [CARI_KODU] [varchar](51) NULL,                -- Raporlama kolaylığı için Cari Kodu
        [ESTIMATED_DELAY] [decimal](18, 2) NULL,       -- Yapay Zekanın Tahmin Ettiği Gecikme Günü
        [CALC_DATE] [datetime] NULL DEFAULT GETDATE(), -- Tahminin Yapıldığı Tarih/Saat
        
        CONSTRAINT [PK_USR_ML_TAHSILAT_ONGORU] PRIMARY KEY CLUSTERED ([ID] ASC)
    )
    PRINT 'USR_ML_TAHSILAT_ONGORU tablosu başarıyla oluşturuldu.'
END
ELSE
BEGIN
    PRINT 'USR_ML_TAHSILAT_ONGORU tablosu zaten mevcut.'
END
GO

-- ==============================================================================
-- 2. TALEP TAHMİNİ SONUÇ TABLOSU
-- (Gelecek ayın satış/üretim tahminlerinin yazılacağı tablo)
-- ==============================================================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_TALEP_TAHMIN]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[USR_ML_TALEP_TAHMIN] (
        [ID] [int] IDENTITY(1,1) NOT NULL,
        [MALZEME_KODU] [varchar](51) NOT NULL,         -- Logonun Malzeme Kodu
        [TAHMIN_YIL] [int] NOT NULL,                   -- Hangi Yıl İçin Tahmin Yapıldı
        [TAHMIN_AY] [int] NOT NULL,                    -- Hangi Ay İçin Tahmin Yapıldı
        [ONERILEN_MIKTAR] [int] NULL,                  -- Yapay Zekanın Önerdiği Satış/Üretim Adedi
        [CALC_DATE] [datetime] NULL DEFAULT GETDATE(), -- Tahminin Yapıldığı Tarih/Saat
        
        CONSTRAINT [PK_USR_ML_TALEP_TAHMIN] PRIMARY KEY CLUSTERED ([ID] ASC)
    )
    PRINT 'USR_ML_TALEP_TAHMIN tablosu başarıyla oluşturuldu.'
END
ELSE
BEGIN
    PRINT 'USR_ML_TALEP_TAHMIN tablosu zaten mevcut.'
END
GO


-- ==============================================================================
-- 3. SEPET ANALİZİ (BİRLİKTELİK KURALLARI) TABLOSU
-- ==============================================================================
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_SEPET_KURALLARI]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[USR_ML_SEPET_KURALLARI] (
        [ID] [int] IDENTITY(1,1) NOT NULL,
        [ANA_URUN] [varchar](51) NOT NULL,
        [ONERILEN_URUN] [varchar](51) NOT NULL,
        [GUVEN] [decimal](18, 4) NULL,
        [LIFT] [decimal](18, 4) NULL,
        [CALC_DATE] [datetime] DEFAULT GETDATE(),
        CONSTRAINT [PK_USR_ML_SEPET_KURALLARI] PRIMARY KEY CLUSTERED ([ID] ASC)
    )
    PRINT 'USR_ML_SEPET_KURALLARI tablosu oluşturuldu.'
END
GO


IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_NAKIT_AKIS]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[USR_ML_NAKIT_AKIS] (
        [ID] [int] IDENTITY(1,1) NOT NULL,
        [TARIH] [datetime] NOT NULL,           -- Paranın girmesi beklenen GERÇEK tarih
        [TOPLAM_GIRIS] [decimal](18, 2) NULL,  -- O gün kasaya girecek net para
        [FATURA_SAYISI] [int] NULL,            -- Kaç faturadan bu para geliyor?
        [CALC_DATE] [datetime] DEFAULT GETDATE(),
        CONSTRAINT [PK_USR_ML_NAKIT_AKIS] PRIMARY KEY CLUSTERED ([ID] ASC)
    )
END