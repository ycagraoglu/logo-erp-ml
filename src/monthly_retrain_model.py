import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import joblib
import os
import datetime

def retrain_and_compare():
    """
    Yeni veriyle modeli tekrar eğitir ve mevcut modelle karşılaştırır.
    Daha başarılı ise mevcut modeli günceller.
    """
    processed_data_path = os.path.join('src', 'processed_features.csv')
    model_path = os.path.join('src', 'model_xgboost_v1.pkl')
    
    if not os.path.exists(processed_data_path):
        print(f"Error: {processed_data_path} bulunamadı.")
        return

    # 1. Yeni Veriyi Yükle ve Hazırla
    df = pd.read_csv(processed_data_path)
    df['Cari_Kodu'] = df['Cari_Kodu'].astype('category')
    
    features = ['Cari_Kodu', 'Fatura_Ay', 'Fatura_Gun', 'Historical_Avg_Delay', 'Tutar']
    target = 'Gecikme_Gunu'
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

    # 2. Mevcut Modeli (v1) Yükle ve Değerlendir
    old_r2 = -np.inf
    if os.path.exists(model_path):
        try:
            old_model = joblib.load(model_path)
            y_pred_old = old_model.predict(X_test)
            old_r2 = r2_score(y_test, y_pred_old)
            print(f"Mevcut Model (v1) R2 Skoru: {old_r2:.4f}")
        except Exception as e:
            print(f"Mevcut model yüklenirken/test edilirken hata: {e}")
    else:
        print("Mevcut model bulunamadı. Yeni model direkt kaydedilecek.")

    # 3. Yeni Modeli (v2) Eğit
    new_model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        enable_categorical=True,
        tree_method='hist',
        random_state=datetime.datetime.now().second # Farklılık olması için
    )
    
    print("Yeni Model (v2) eğitiliyor...")
    new_model.fit(X_train, y_train)
    
    y_pred_new = new_model.predict(X_test)
    new_r2 = r2_score(y_test, y_pred_new)
    print(f"Yeni Model (v2) R2 Skoru: {new_r2:.4f}")

    # 4. Karşılaştırma ve Karar
    if new_r2 > old_r2:
        print(f"BAŞARI: Yeni model daha iyi performans gösterdi ({new_r2:.4f} > {old_r2:.4f}).")
        joblib.dump(new_model, model_path)
        print(f"Model {model_path} olarak güncellendi.")
    else:
        print(f"BİLGİ: Mevcut model daha başarılı veya eşit ({old_r2:.4f} >= {new_r2:.4f}).")
        print("Eski model korundu. Üzerine yazma işlemi yapılmadı.")

if __name__ == "__main__":
    print(f"--- Aylık Model Yeniden Eğitim Süreci ({datetime.date.today()}) ---")
    retrain_and_compare()
