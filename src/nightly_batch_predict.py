import pandas as pd
import joblib
import os
import datetime

def nightly_job():
    """
    Gece nöbeti otomasyonu: Açık faturaları çeker, gecikme tahmini yapar ve Logo DB'ye yazar.
    PROD ortamında USR_ML_TAHSILAT_ONGORU tablosu yoksa otomatik yaratır.
    """
    env = os.getenv('APP_ENV', 'DEV')
    model_path = os.path.join('src', 'model_xgboost_v1.pkl')
    
    if not os.path.exists(model_path):
        print(f"Hata: {model_path} bulunamadı. Lütfen önce model_training.py scriptini çalıştırın.")
        return
    
    model = joblib.load(model_path)
    print(f"[{env} ORTAMI] Tahsilat Modeli başarıyla yüklendi.")
    
    # 1. Veri Çekme Adımı
    if env == 'PROD':
        print("Logo DB'den AÇIK faturalar çekiliyor...")
        # T-SQL Taslağı
        """
        import pyodbc
        conn_str = 'DRIVER={SQL Server};SERVER=YOUR_SERVER;DATABASE=YOUR_DB;UID=sa;PWD=PASS'
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        query = '''
        SELECT 
            INV.FICHENO, 
            CLC.CODE AS Cari_Kodu, 
            MONTH(INV.DATE_) AS Fatura_Ay,
            DAY(INV.DATE_) AS Fatura_Gun,
            0.0 AS Historical_Avg_Delay, -- Bu alanın ayrıca hesaplanması veya joinlenmesi gerekebilir
            INV.TOTAL AS Tutar
        FROM LG_001_01_INVOICE AS INV WITH (NOLOCK)
        INNER JOIN LG_001_CLCARD AS CLC WITH (NOLOCK) ON INV.CLIENTREF = CLC.LOGICALREF
        WHERE INV.TRCODE = 8 AND INV.CLOSED = 0 AND INV.CANCELLED = 0
        '''
        df_open = pd.read_sql(query, conn)
        """
        pass
    else:
        print("Sahte (Dummy) açık faturalar üretiliyor...")
        data = {
            'FICHENO': ['OP001', 'OP002', 'OP003', 'OP004'],
            'Cari_Kodu': ['C001', 'C002', 'C003', 'C001'],
            'Fatura_Ay': [4, 4, 4, 4],
            'Fatura_Gun': [10, 11, 12, 15],
            'Historical_Avg_Delay': [5.0, -1.0, 15.0, 5.0],
            'Tutar': [15000, 8500, 45000, 3000]
        }
        df_open = pd.DataFrame(data)

    # 2. Tahmin Adımı
    print("Tahminler yapılıyor...")
    features = ['Cari_Kodu', 'Fatura_Ay', 'Fatura_Gun', 'Historical_Avg_Delay', 'Tutar']
    X = df_open[features].copy()
    X['Cari_Kodu'] = X['Cari_Kodu'].astype('category')
    
    predictions = model.predict(X)
    df_open['ESTIMATED_DELAY'] = predictions.round(1) # Okunabilirlik için 1 ondalığa yuvarladık
    df_open['CALC_DATE'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 3. Sonuçları Kaydetme Adımı
    print("\n--- Tahmin Sonuçları Özet ---")
    print(df_open[['FICHENO', 'Cari_Kodu', 'Tutar', 'ESTIMATED_DELAY']])
    
    if env == 'PROD':
        print("\nSonuçlar USR_ML_TAHSILAT_ONGORU tablosuna yazılıyor...")
        # SQL INSERT Taslağı ve TABLO YARATMA (DDL) Mantığı
        """
        # ---------------------------------------------------------
        # SİHİRLİ DOKUNUŞ: TABLO YOKSA OTOMATİK YARAT
        # ---------------------------------------------------------
        cursor.execute('''
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[USR_ML_TAHSILAT_ONGORU]') AND type in (N'U'))
        BEGIN
            CREATE TABLE [dbo].[USR_ML_TAHSILAT_ONGORU] (
                [ID] [int] IDENTITY(1,1) NOT NULL,
                [FICHENO] [varchar](51) NOT NULL,
                [CARI_KODU] [varchar](51) NULL,
                [ESTIMATED_DELAY] [decimal](18, 2) NULL,
                [CALC_DATE] [datetime] NULL DEFAULT GETDATE(),
                CONSTRAINT [PK_USR_ML_TAHSILAT_ONGORU] PRIMARY KEY CLUSTERED ([ID] ASC)
            )
        END
        ''')
        conn.commit()
        # ---------------------------------------------------------
        
        for index, row in df_open.iterrows():
            cursor.execute('''
                INSERT INTO USR_ML_TAHSILAT_ONGORU (FICHENO, CARI_KODU, ESTIMATED_DELAY, CALC_DATE)
                VALUES (?, ?, ?, ?)
            ''', row['FICHENO'], row['Cari_Kodu'], row['ESTIMATED_DELAY'], row['CALC_DATE'])
        conn.commit()
        print("Logo veritabanına başarıyla yazıldı.")
        """
    else:
        output_csv = os.path.join('src', 'dev_tahmin_sonuclari.csv')
        df_open.to_csv(output_csv, index=False)
        print(f"\n[DEV] Veritabanı yazma işlemi atlandı.")
        print(f"[DEV] Tahmin sonuçları detaylı inceleme için başarıyla '{output_csv}' dosyasına kaydedildi!")

if __name__ == "__main__":
    nightly_job()