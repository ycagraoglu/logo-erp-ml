import pandas as pd
import numpy as np
import os
from datetime import datetime

def load_data():
    """
    APP_ENV kontrolü yaparak veriyi yükler.
    DEV: Lokal CSV okur.
    PROD: SQL bağlantı bilgilerini env'den alarak bağlanır.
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
        print(f"[{env}] Veri yükleniyor... Logo Firma: {firm}, Dönem: {period}")
        file_path = os.path.join('src', 'raw_invoice_data.csv')
        if not os.path.exists(file_path):
            data = {
                'Fatura_No': ['FT001', 'FT002', 'FT003', 'FT004', 'FT005'],
                'Cari_Kodu': ['C001', 'C002', 'C001', 'C003', 'C002'],
                'Cari_Unvani': ['Müşteri A', 'Müşteri B', 'Müşteri A', 'Müşteri C', 'Müşteri B'],
                'Fatura_Tarihi': ['2023-01-10', '2023-01-12', '2023-02-15', '2023-02-20', '2023-03-05'],
                'Vade_Tarihi': ['2023-02-10', '2023-02-12', '2023-03-15', '2023-03-20', '2023-04-05'],
                'Tahsilat_Tarihi': ['2023-02-15', '2023-02-10', '2023-03-25', '2023-03-22', '2023-04-10'],
                'Tutar': [1000, 2000, 1500, 3000, 2500],
                'Gecikme_Gunu': [5, -2, 10, 2, 5]
            }
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False)
        return pd.read_csv(file_path)
    
    elif env == 'PROD':
        print(f"[{env}] SQL Bağlantısı kuruluyor... Server: {db_host}, DB: {db_name}")
        # pyodbc bağlantısı (Örnek)
        """
        import pyodbc
        conn_str = f'DRIVER={db_driver};SERVER={db_host};DATABASE={db_name};UID={db_user};PWD={db_pass}'
        conn = pyodbc.connect(conn_str)
        
        # SQL Sorgusu (Dinamik Tablo İsimleri ile)
        query = f'''
        SELECT 
            INV.FICHENO AS [Fatura_No],
            CLC.CODE AS [Cari_Kodu],
            CLC.DEFINITION_ AS [Cari_Unvani],
            INV.DATE_ AS [Fatura_Tarihi],
            PAY.DUEDATE AS [Vade_Tarihi],
            PAY.PROCDATE AS [Tahsilat_Tarihi],
            PAY.TOTAL AS [Tutar],
            DATEDIFF(DAY, PAY.DUEDATE, PAY.PROCDATE) AS [Gecikme_Gunu]
        FROM LG_{period}_{firm}_INVOICE AS INV WITH (NOLOCK)
        INNER JOIN LG_{period}_CLCARD AS CLC WITH (NOLOCK) ON INV.CLIENTREF = CLC.LOGICALREF
        INNER JOIN LG_{period}_{firm}_PAYTRANS AS PAY WITH (NOLOCK) ON INV.LOGICALREF = PAY.FICHEREF
        WHERE INV.TRCODE = 8 AND PAY.MODULENR = 4 AND PAY.CLOSED = 1 AND INV.CANCELLED = 0
        '''
        return pd.read_sql(query, conn)
        """
        raise NotImplementedError("PROD SQL bağlantısı için pyodbc yapılandırması gereklidir.")

def feature_engineering(df):
    df['Fatura_Tarihi'] = pd.to_datetime(df['Fatura_Tarihi'])
    df['Fatura_Ay'] = df['Fatura_Tarihi'].dt.month
    df['Fatura_Gun'] = df['Fatura_Tarihi'].dt.day
    df = df.sort_values(by=['Cari_Kodu', 'Fatura_Tarihi'])
    df['Historical_Avg_Delay'] = df.groupby('Cari_Kodu')['Gecikme_Gunu'].shift(1).groupby(df['Cari_Kodu']).expanding().mean().reset_index(0, drop=True)
    df['Historical_Avg_Delay'] = df['Historical_Avg_Delay'].fillna(0)
    
    Q1 = df['Gecikme_Gunu'].quantile(0.25)
    Q3 = df['Gecikme_Gunu'].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    df = df[(df['Gecikme_Gunu'] >= lower_bound) & (df['Gecikme_Gunu'] <= upper_bound)]
    return df

if __name__ == "__main__":
    df_raw = load_data()
    df_processed = feature_engineering(df_raw)
    output_path = os.path.join('src', 'processed_features.csv')
    df_processed.to_csv(output_path, index=False)
    print(f"Feature engineering bitti. Veri: {output_path}")
