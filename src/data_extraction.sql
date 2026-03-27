/*
    Logo ERP Akıllı Tahsilat Öngörü Sistemi
    Ajan 1: Veritabanı Mühendisi - Geçmiş Eğitim Verisi Çekme Sorgusu
    
    NOT: Bu sorgudaki {period} ve {firm} alanları uygulama tarafından dinamik olarak doldurulur.
    Örn: LG_001_01_INVOICE
*/

SELECT 
    INV.FICHENO AS [Fatura_No],
    CLC.CODE AS [Cari_Kodu],
    CLC.DEFINITION_ AS [Cari_Unvani],
    INV.DATE_ AS [Fatura_Tarihi],
    PAY.DUEDATE AS [Vade_Tarihi],
    PAY.PROCDATE AS [Tahsilat_Tarihi],
    PAY.TOTAL AS [Tutar],
    DATEDIFF(DAY, PAY.DUEDATE, PAY.PROCDATE) AS [Gecikme_Gunu]
FROM 
    LG_{period}_{firm}_INVOICE AS INV WITH (NOLOCK)
INNER JOIN 
    LG_{period}_CLCARD AS CLC WITH (NOLOCK) ON INV.CLIENTREF = CLC.LOGICALREF
INNER JOIN 
    LG_{period}_{firm}_PAYTRANS AS PAY WITH (NOLOCK) ON INV.LOGICALREF = PAY.FICHEREF
WHERE 
    INV.TRCODE = 8 -- Satış Faturası
    AND PAY.MODULENR = 4 -- Fatura Modülü
    AND PAY.CLOSED = 1 -- Tahsilatı Tamamlanmış / Kapatılmış
    AND INV.CANCELLED = 0 -- İptal Edilmemiş
ORDER BY 
    INV.DATE_ DESC;
