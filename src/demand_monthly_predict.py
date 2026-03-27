import pandas as pd
import numpy as np
import joblib
import os
import datetime

def monthly_demand_job():
    """
    Ay sonu otomasyonu: Aktif malzemeleri çeker, gelecek ay için talep tahmini yapar 
    ve sonuçları Logo DB'deki USR_ML_TALEP_TAHMIN tablosuna yazar.
    """
    env = os.getenv('APP_ENV', 'DEV')
    model_path = os.path.join('src', 'model_demand_v1.pkl')
    
    if not os.path.exists(model_path):
        print(f"Hata: {model_path} bulunamadı. Lütfen önce demand_model_training.py scriptini çalıştırın.")
        return
    
    model = joblib.load(model_path)
    print(f"[{env} ORTAMI] Talep Modeli başarıyla yüklendi.")
    
    # Gelecek ayın Yıl ve Ay bilgisini hesapla
    bugun = datetime.date.today()
    gelecek_ay = bugun.month + 1 if bugun.month < 12 else 1
    gelecek_yil = bugun.year if bugun.month < 12 else bugun.year + 1

    print(f"Hedef Tahmin Dönemi: {gelecek_yil} Yılı, {gelecek_ay}. Ay")

    # 1. Veri Çekme Adımı (Aktif Malzemeler ve Gecikme/Lag Değerleri)
    if env == 'PROD':
        print("Logo DB'den aktif malzemeler ve geçmiş satış (Lag) verileri çekiliyor...")
        # T-SQL Taslağı
        """
        import pyodbc
        conn_str = 'DRIVER={SQL Server};SERVER=YOUR_SERVER;DATABASE=YOUR_DB;UID=sa;PWD=PASS'
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        # Gelecek ayın Lag_1 (Bu ay), Lag_2 (Geçen ay), Lag_12 (Geçen sene aynı ay) 
        # değerlerini hesaplayan dinamik SQL sorgusu burada çalışacak.
        # df_items = pd.read_sql(query, conn)
        """
        pass
    else:
        print("Sahte (Dummy) malzeme ve satış verileri üretiliyor...")
        data = {
            'Malzeme_Kodu': ['ITEM-001', 'ITEM-002', 'ITEM-003', 'ITEM-004'],
            'Yil': [gelecek_yil] * 4,
            'Ay': [gelecek_ay] * 4,
            'Lag_1': [500, 120, 0, 45],     # Geçen ayki satış
            'Lag_2': [480, 150, 10, 40],    # İki ay önceki satış
            'Lag_12': [800, 110, 5, 50]     # Geçen senenin aynı ayındaki satış
        }
        df_items = pd.DataFrame(data)

    # 2. Tahmin Adımı
    print("Gelecek ayın satış tahminleri hesaplanıyor...")
    features = ['Malzeme_Kodu', 'Yil', 'Ay', 'Lag_1', 'Lag_2', 'Lag_12']
    X = df_items[features].copy()
    X['Malzeme_Kodu'] = X['Malzeme_Kodu'].astype('category')
    
    predictions = model.predict(X)
    
    # Satış adedi negatif veya küsuratlı olamaz
    df_items['ONERILEN_MIKTAR'] = np.round(predictions).astype(int)
    df_items['ONERILEN_MIKTAR'] = df_items['ONERILEN_MIKTAR'].apply(lambda x: max(0, x))
    df_items['CALC_DATE'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 3. Sonuçları Kaydetme Adımı
    print("\n--- Gelecek Ay Talep Tahminleri Özet ---")
    print(df_items[['Malzeme_Kodu', 'ONERILEN_MIKTAR']])
    
    if env == 'PROD':
        print("\nSonuçlar USR_ML_TALEP_TAHMIN tablosuna yazılıyor...")
        # SQL INSERT Taslağı ve TABLO YARATMA (DDL) Mantığı
        """
        # ---------------------------------------------------------
        # SİHİRLİ DOKUNUŞ: TABLO YOKSA OTOMATİK YARAT
        # ---------------------------------------------------------
        cursor.execute('''
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_TALEP_TAHMIN]') AND type in (N'U'))
        BEGIN
            CREATE TABLE [dbo].[USR_ML_TALEP_TAHMIN] (
                [ID] [int] IDENTITY(1,1) NOT NULL,
                [MALZEME_KODU] [varchar](51) NOT NULL,
                [TAHMIN_YIL] [int] NOT NULL,
                [TAHMIN_AY] [int] NOT NULL,
                [ONERILEN_MIKTAR] [int] NULL,
                [CALC_DATE] [datetime] NULL DEFAULT GETDATE(),
                CONSTRAINT [PK_USR_ML_TALEP_TAHMIN] PRIMARY KEY CLUSTERED ([ID] ASC)
            )
        END
        ''')
        conn.commit()
        # ---------------------------------------------------------
        
        for index, row in df_items.iterrows():
            cursor.execute('''
                INSERT INTO USR_ML_TALEP_TAHMIN (MALZEME_KODU, TAHMIN_YIL, TAHMIN_AY, ONERILEN_MIKTAR, CALC_DATE)
                VALUES (?, ?, ?, ?, ?)
            ''', row['Malzeme_Kodu'], row['Yil'], row['Ay'], row['ONERILEN_MIKTAR'], row['CALC_DATE'])
        conn.commit()
        print("Logo veritabanına başarıyla yazıldı.")
        """
    else:
        output_csv = os.path.join('src', 'dev_demand_monthly_predictions.csv')
        df_items.to_csv(output_csv, index=False)
        print(f"\n[DEV] Veritabanı yazma işlemi atlandı.")
        print(f"[DEV] Gelecek ayın sipariş listesi başarıyla '{output_csv}' dosyasına kaydedildi!")

if __name__ == "__main__":
    monthly_demand_job()