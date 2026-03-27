/* Ajan 1: Birliktelik Analizi İçin Sepet Verisi
   Her bir faturayı (INVOICE) bir sepet olarak kabul ediyoruz.
*/
SELECT 
    STL.INVOICEREF AS [Sepet_ID],
    ITM.CODE AS [Malzeme_Kodu]
FROM 
    LG_{period}_{firm}_STLINE AS STL WITH (NOLOCK)
INNER JOIN 
    LG_{period}_ITEMS AS ITM WITH (NOLOCK) ON STL.STOCKREF = ITM.LOGICALREF
WHERE 
    STL.TRCODE IN (7, 8) -- Satış Faturaları
    AND STL.LINETYPE = 0 -- Sadece Malzeme Satırları
    AND STL.CANCELLED = 0
ORDER BY 
    STL.INVOICEREF;