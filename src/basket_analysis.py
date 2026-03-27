# import pandas as pd
# import os
# from mlxtend.frequent_patterns import apriori, association_rules

# def run_basket_analysis():
#     print("🛒 Sepet Analizi (Market Basket Analysis) başlatılıyor...")
    
#     # 1. Veriyi Yükle (Eğitim verisi veya dummy)
#     # Gerçek hayatta SQL'den gelen Sepet_ID ve Malzeme_Kodu ikilisini okur.
#     env = os.getenv('APP_ENV', 'DEV')
    
#     if env == 'DEV':
#         # Dummy Veri: 100 farklı fatura (sepet) simülasyonu
#         data = {
#             'Sepet_ID': [i for i in range(1, 101) for _ in range(2)],
#             'Malzeme_Kodu': ['ITEM-A', 'ITEM-B'] * 50 # A alan B de alıyor senaryosu
#         }
#         df = pd.DataFrame(data)
#     else:
#         # PROD: SQL'den çekilen veriyi oku
#         # df = pd.read_sql(query, conn)
#         pass

#     # 2. Veriyi One-Hot Encoding Formatına Çevir (Sepet Matrisi)
#     basket = (df.groupby(['Sepet_ID', 'Malzeme_odu'])['Malzeme_Kodu']
#               .count().unstack().reset_index().fillna(0)
#               .set_index('Sepet_ID'))
    
#     # 0 ve 1'e çevir (Vardır/Yoktur)
#     basket_sets = basket.applymap(lambda x: 1 if x > 0 else 0)

#     # 3. Apriori Algoritmasını Çalıştır
#     # min_support: Bir ürün ikilisinin tüm satışların en az %5'inde beraber olması lazım
#     frequent_itemsets = apriori(basket_sets, min_support=0.05, use_colnames=True)

#     # 4. Kuralları Oluştur
#     # lift: A'nın alınması B'nin alınma ihtimalini kaç kat artırıyor?
#     rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
    
#     # Sonuçları Temizle ve Kaydet
#     rules = rules[['antecedents', 'consequents', 'support', 'confidence', 'lift']]
#     rules = rules.sort_values(by='lift', ascending=False)
    
#     output_path = os.path.join('src', 'market_basket_rules.csv')
#     rules.to_csv(output_path, index=False)
    
#     print(f"✅ Birliktelik kuralları oluşturuldu: {output_path}")
#     print(rules.head())

# if __name__ == "__main__":
#     run_basket_analysis()


import pandas as pd
import os
from mlxtend.frequent_patterns import apriori, association_rules

def run_basket_analysis():
    print("🛒 Sepet Analizi başlatılıyor...")
    env = os.getenv('APP_ENV', 'DEV')
    
    # 1. Veri Hazırlığı (Burayı zaten biliyorsun)
    if env == 'DEV':
        data = {'Sepet_ID': [i for i in range(1, 101) for _ in range(2)],
                'Malzeme_Kodu': ['ITEM-A', 'ITEM-B'] * 50}
        df = pd.DataFrame(data)
    else:
        # PROD SQL çekme kodları burada olacak
        pass

    # 2. ML İşlemleri (Apriori & Rules)
    basket = df.groupby(['Sepet_ID', 'Malzeme_Kodu'])['Malzeme_Kodu'].count().unstack().reset_index().fillna(0).set_index('Sepet_ID')
    basket_sets = basket.applymap(lambda x: 1 if x > 0 else 0)
    
    frequent_itemsets = apriori(basket_sets, min_support=0.05, use_colnames=True)
    rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
    
    # Veriyi Temizle (frozenset'ten kurtar)
    rules['antecedents'] = rules['antecedents'].apply(lambda x: list(x)[0])
    rules['consequents'] = rules['consequents'].apply(lambda x: list(x)[0])

    # 3. VERİTABANINA YAZMA VE OTOMATİK TABLO OLUŞTURMA
    if env == 'PROD':
        print("Logo DB'ye kurallar yazılıyor...")
        """
        import pyodbc
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=...;DATABASE=...')
        cursor = conn.cursor()
        
        # TABLO YOKSA YARAT (İşte burayı unutmuştum!)
        cursor.execute('''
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
        END
        ''')
        
        # Eskileri temizle ki her gece güncel kurallar gelsin
        cursor.execute('TRUNCATE TABLE USR_ML_SEPET_KURALLARI')
        
        for _, row in rules.iterrows():
            cursor.execute('''
                INSERT INTO USR_ML_SEPET_KURALLARI (ANA_URUN, ONERILEN_URUN, GUVEN, LIFT)
                VALUES (?, ?, ?, ?)
            ''', row['antecedents'], row['consequents'], row['confidence'], row['lift'])
        conn.commit()
        """
    else:
        rules.to_csv('src/market_basket_rules.csv', index=False)
        print("[DEV] Kurallar CSV olarak kaydedildi.")

if __name__ == "__main__":
    run_basket_analysis()