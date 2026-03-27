import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os

def train_model():
    """
    processed_features.csv dosyasını okuyarak XGBoost modelini eğitir.
    """
    file_path = os.path.join('src', 'processed_features.csv')
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found. Please run feature_engineering.py first.")
        return

    # 1. Veriyi Yükle
    df = pd.read_csv(file_path)
    print(f"Data loaded: {df.shape}")

    # 2. Özellikleri ve Hedefi Belirle
    # Kategorik sütunlar: Cari_Kodu
    # Sayısal özellikler: Fatura_Ay, Fatura_Gun, Historical_Avg_Delay, Tutar
    target = 'Gecikme_Gunu'
    features = ['Cari_Kodu', 'Fatura_Ay', 'Fatura_Gun', 'Historical_Avg_Delay', 'Tutar']
    
    # Cari_Kodu'nu 'category' tipine dönüştür (XGBoost enable_categorical=True için)
    df['Cari_Kodu'] = df['Cari_Kodu'].astype('category')

    X = df[features]
    y = df[target]

    # 3. Veriyi Train/Test Olarak Ayır (%80 - %20)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    print(f"Train set: {X_train.shape}, Test set: {X_test.shape}")

    # 4. XGBoost Modelini Kur ve Eğit
    # Regresyon modeli (XGBRegressor)
    model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=5,
        enable_categorical=True, # Kategorik değişken desteği aktif
        tree_method='hist',      # Kategorik veri için tavsiye edilen yöntem
        random_state=42
    )

    print("Training XGBoost model...")
    model.fit(X_train, y_train)

    # 5. Model Performansını Ölç
    y_pred = model.predict(X_test)
    
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print("\n--- Model Performans Metrikleri ---")
    print(f"RMSE (Root Mean Squared Error): {rmse:.4f}")
    print(f"MAE (Mean Absolute Error): {mae:.4f}")
    print(f"R2 Score: {r2:.4f}")
    print("----------------------------------\n")

    # 6. Modeli Kaydet
    model_path = os.path.join('src', 'model_xgboost_v1.pkl')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
