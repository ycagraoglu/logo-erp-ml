import pandas as pd
import numpy as np
import os
from datetime import datetime

def load_demand_data():
    """
    APP_ENV kontrolü yaparak ham satış verisini yükler.
    """
    env = os.getenv('APP_ENV', 'DEV')
    
    # Logo Parametreleri
    firm = os.getenv('LOGO_FIRM', '01')
    period = os.getenv('LOGO_PERIOD', '001')
    
    # DB Bağlantı Bilgileri
    db_host = os.getenv('DB_HOST', 'localhost')
    db_name = os.getenv('DB_NAME', 'LOGO_DB')
    db_user = os.getenv('DB_USER', 'sa')
    db_pass = os.getenv('DB_PASS', '')
    db_driver = os.getenv('DB_DRIVER', '{SQL Server}')

    if env == 'DEV':
        print(f"[{env}] Talep verisi yükleniyor (Dummy generation)...")
        file_path = os.path.join('src', 'demand_raw_data.csv')
        
        if not os.path.exists(file_path):
            # 24 aylık dummy verisi oluştur (Lag_12 için en az 13-14 ay lazım)
            data = []
            items = ['ITEM-001', 'ITEM-002']
            for item in items:
                base_sales = np.random.randint(50, 200)
                for year in [2022, 2023]:
                    for month in range(1, 13):
                        # Mevsimsel rastgelelik ekle
                        seasonal_factor = 1.2 if month in [11, 12] else 1.0
                        sales = int(base_sales * seasonal_factor + np.random.randint(-20, 20))
                        data.append([item, year, month, max(0, sales)])
            
            df = pd.DataFrame(data, columns=['Malzeme_Kodu', 'Yil', 'Ay', 'Toplam_Satis_Miktari'])
            df.to_csv(file_path, index=False)
            print(f"Dummy demand data created at {file_path}")
            
        return pd.read_csv(file_path)
    
    elif env == 'PROD':
        print(f"[{env}] Logo DB'den satış verileri çekiliyor...")
        # pyodbc bağlantı taslağı
        """
        import pyodbc
        conn_str = f'DRIVER={db_driver};SERVER={db_host};DATABASE={db_name};UID={db_user};PWD={db_pass}'
        conn = pyodbc.connect(conn_str)
        
        # SQL sorgusunu oku ve doldur
        with open('src/demand_data_extraction.sql', 'r') as f:
            query_template = f.read()
            query = query_template.replace('{period}', period).replace('{firm}', firm)
            
        return pd.read_sql(query, conn)
        """
        raise NotImplementedError("PROD SQL bağlantısı için pyodbc yapılandırması gereklidir.")

def feature_engineering_demand(df):
    """
    Zaman serisi özellikleri (Lag_1, Lag_2, Lag_12) üretir.
    """
    # 1. Sıralama (Zaman serisi için kritik)
    df = df.sort_values(by=['Malzeme_Kodu', 'Yil', 'Ay']).reset_index(drop=True)
    
    # 2. Lag Özellikleri (Her malzeme için kendi içinde)
    print("Zaman serisi öznitelikleri (Lag_1, Lag_2, Lag_12) hesaplanıyor...")
    
    # Lag_1: Bir önceki ay
    df['Lag_1'] = df.groupby('Malzeme_Kodu')['Toplam_Satis_Miktari'].shift(1)
    
    # Lag_2: İki ay önceki
    df['Lag_2'] = df.groupby('Malzeme_Kodu')['Toplam_Satis_Miktari'].shift(2)
    
    # Lag_12: Geçen senenin aynı ayı (Mevsimsellik)
    df['Lag_12'] = df.groupby('Malzeme_Kodu')['Toplam_Satis_Miktari'].shift(12)
    
    # 3. NaN Değerleri Temizle (Lag verisi olmayan ilk aylar model eğitimi için kullanılamaz)
    initial_len = len(df)
    df = df.dropna(subset=['Lag_1', 'Lag_12'])
    print(f"Yeterli geçmiş verisi olmayan {initial_len - len(df)} satır temizlendi.")
    
    return df

if __name__ == "__main__":
    # Veriyi yükle
    df_raw = load_demand_data()
    
    # Öznitelik mühendisliği
    df_processed = feature_engineering_demand(df_raw)
    
    # Kaydet
    output_path = os.path.join('src', 'demand_processed_features.csv')
    df_processed.to_csv(output_path, index=False)
    print(f"Talep tahmini öznitelikleri hazır: {output_path}")
    print(df_processed.head())
