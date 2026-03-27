/*
    Logo ERP Akıllı Talep Tahmini Modülü
    Ajan 1: Veritabanı Mühendisi - Satış Verisi Çekme Sorgusu
    
    NOT: Bu sorgudaki {period} ve {firm} alanları uygulama tarafından dinamik olarak doldurulur.
*/

SELECT 
    ITM.CODE AS [Malzeme_Kodu],
    YEAR(STL.DATE_) AS [Yil],
    MONTH(STL.DATE_) AS [Ay],
    SUM(STL.AMOUNT) AS [Toplam_Satis_Miktari]
FROM 
    LG_{period}_{firm}_STLINE AS STL WITH (NOLOCK)
INNER JOIN 
    LG_{period}_ITEMS AS ITM WITH (NOLOCK) ON STL.STOCKREF = ITM.LOGICALREF
WHERE 
    STL.TRCODE IN (7, 8) -- Perakende ve Toptan Satış
    AND STL.LINETYPE = 0 -- Malzeme Satırı
    AND STL.CANCELLED = 0 -- İptal Edilmemiş
GROUP BY 
    ITM.CODE, 
    YEAR(STL.DATE_), 
    MONTH(STL.DATE_)
ORDER BY 
    ITM.CODE, 
    YEAR(STL.DATE_), 
    MONTH(STL.DATE_);
