import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
import os

def train_demand_model():
    """
    Talep tahmini için XGBoost modelini eğitir (Zaman serisi kurallarına uygun).
    """
    file_path = os.path.join('src', 'demand_processed_features.csv')
    if not os.path.exists(file_path):
        print(f"Hata: {file_path} bulunamadı. Lütfen önce demand_feature_engineering.py scriptini çalıştırın.")
        return

    # 1. Veriyi Yükle
    df = pd.read_csv(file_path)
    print(f"Veri yüklendi: {df.shape}")

    # 2. Özellikleri ve Hedefi Belirle
    target = 'Toplam_Satis_Miktari'
    features = ['Malzeme_Kodu', 'Yil', 'Ay', 'Lag_1', 'Lag_2', 'Lag_12']
    
    # Malzeme_Kodu'nu kategorik tipe dönüştür
    df['Malzeme_Kodu'] = df['Malzeme_Kodu'].astype('category')

    X = df[features]
    y = df[target]

    # 3. Veriyi Böl (ZAMAN SERİSİ KRİTİK: shuffle=False)
    # Verinin geçmiş kısmıyla öğrenip, gelecek kısmıyla test ediyoruz.
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, shuffle=False)
    print(f"Eğitim seti: {X_train.shape}, Test seti: {X_test.shape} (Shuffle kapatıldı)")

    # 4. Modeli Kur ve Eğit
    model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=6,
        enable_categorical=True,
        tree_method='hist',
        random_state=42
    )

    print("Talep Tahmini XGBoost modeli eğitiliyor...")
    model.fit(X_train, y_train)

    # 5. Performans Ölçümü
    y_pred = model.predict(X_test)
    
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)

    print("\n--- Talep Modeli Performans Metrikleri ---")
    print(f"RMSE (Root Mean Squared Error): {rmse:.4f}")
    print(f"MAE (Mean Absolute Error): {mae:.4f}")
    print("----------------------------------------\n")

    # 6. Modeli Kaydet
    model_path = os.path.join('src', 'model_demand_v1.pkl')
    joblib.dump(model, model_path)
    print(f"Model kaydedildi: {model_path}")

if __name__ == "__main__":
    train_demand_model()
