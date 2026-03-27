import pandas as pd
import joblib
import os
import datetime
import sys

def run_cashflow_projection():
    print("💰 Akilli Nakit Akis Projeksiyonu baslatiliyor...")
    env = os.getenv('APP_ENV', 'DEV')
    model_path = os.path.join('src', 'model_xgboost_v1.pkl')
    
    if not os.path.exists(model_path):
        print("❌ Hata: Tahsilat modeli (model_xgboost_v1.pkl) bulunamadi. Once egitim yapilmali.")
        return

    model = joblib.load(model_path)

    # 1. Veri Hazirligi
    if env == 'DEV':
        # Simulasyon: 5 adet odenmemis fatura
        data = {
            'FICHENO': ['FT001', 'FT002', 'FT003', 'FT004', 'FT005'],
            'Cari_Kodu': ['C001', 'C002', 'C001', 'C003', 'C002'],
            'Fatura_Ay': [4, 4, 4, 5, 5],
            'Fatura_Gun': [10, 12, 15, 2, 5],
            'Vade_Tarihi': ['2024-04-30', '2024-05-05', '2024-05-10', '2024-06-01', '2024-06-05'],
            'Historical_Avg_Delay': [5.2, 12.0, 4.8, 20.5, 11.0],
            'Tutar': [25000, 50000, 15000, 100000, 45000]
        }
        df_open = pd.DataFrame(data)
    else:
        # PROD: SQL'den acik PAYTRANS kayitlarini cekme blogu buraya gelecek
        df_open = pd.DataFrame() # Placeholder

    # 2. AI Tahmini ile Gercek Tahsilat Tarihini Hesapla
    X = df_open[['Cari_Kodu', 'Fatura_Ay', 'Fatura_Gun', 'Historical_Avg_Delay', 'Tutar']].copy()
    X['Cari_Kodu'] = X['Cari_Kodu'].astype('category')
    
    # Gecikme gununu tahmin et (Yuvarlayarak)
    df_open['PREDICTED_DELAY'] = model.predict(X)
    df_open['Vade_Tarihi'] = pd.to_datetime(df_open['Vade_Tarihi'])
    
    # Beklenen Tarih = Vade + Tahmini Gecikme
    df_open['EXPECTED_DATE'] = df_open.apply(
        lambda x: x['Vade_Tarihi'] + datetime.timedelta(days=max(0, int(round(x['PREDICTED_DELAY'])))), axis=1
    )

    # Gunluk bazda parayi topla
    cashflow_results = df_open.groupby('EXPECTED_DATE').agg({
        'Tutar': 'sum',
        'FICHENO': 'count'
    }).reset_index()
    cashflow_results.columns = ['TARIH', 'TOPLAM_GIRIS', 'FATURA_SAYISI']

    # 3. VERITABANI ISLEMLERI (OTOMATIK TABLO)
    if env == 'PROD':
        import pyodbc
        # Conn string bilgilerini buraya gir
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=...;DATABASE=...')
        cursor = conn.cursor()

        # TABLO YOKSA OLUSTUR (Burayi unutmustuk!)
        cursor.execute('''
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_NAKIT_AKIS]') AND type in (N'U'))
        BEGIN
            CREATE TABLE [dbo].[USR_ML_NAKIT_AKIS] (
                [ID] [int] IDENTITY(1,1) NOT NULL,
                [TARIH] [datetime] NOT NULL,
                [TOPLAM_GIRIS] [decimal](18, 2) NULL,
                [FATURA_SAYISI] [int] NULL,
                [CALC_DATE] [datetime] DEFAULT GETDATE(),
                CONSTRAINT [PK_USR_ML_NAKIT_AKIS] PRIMARY KEY CLUSTERED ([ID] ASC)
            )
        END
        ''')
        
        # Eski projeksiyonu temizle
        cursor.execute('TRUNCATE TABLE USR_ML_NAKIT_AKIS')
        
        # Yeni tahminleri bas
        for _, row in cashflow_results.iterrows():
            cursor.execute('''
                INSERT INTO USR_ML_NAKIT_AKIS (TARIH, TOPLAM_GIRIS, FATURA_SAYISI)
                VALUES (?, ?, ?)
            ''', row['TARIH'], row['TOPLAM_GIRIS'], row['FATURA_SAYISI'])
        
        conn.commit()
        print("✅ Nakit akis veritabanina yazildi.")
    else:
        cashflow_results.to_csv('src/dev_cashflow_results.csv', index=False)
        print(f"✅ [DEV] Nakit akis sonuclari 'src/dev_cashflow_results.csv' dosyasina yazildi.")

if __name__ == "__main__":
    run_cashflow_projection()