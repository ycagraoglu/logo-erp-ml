import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split

def generate_report():
    print("📊 Yöneticiler İçin Güven Raporu (Trust Report) hazırlanıyor...")
    
    data_path = os.path.join('src', 'processed_features.csv')
    model_path = os.path.join('src', 'model_xgboost_v1.pkl')
    
    if not os.path.exists(data_path) or not os.path.exists(model_path):
        print("Hata: processed_features.csv veya model_xgboost_v1.pkl bulunamadı.")
        print("Lütfen önce veriyi hazırlayıp (feature_engineering.py) modeli eğitin (model_training.py).")
        return
        
    # 1. Veriyi ve Modeli Yükle
    df = pd.read_csv(data_path)
    model = joblib.load(model_path)
    
    # 2. Test Setini Ayırma (Bilimsel İspat Adımı)
    # Eğitimdeki random_state=42 ile birebir aynı ayrımı yapıyoruz ki 
    # modelin "kopya çekmediği" tamamen yabancı faturaları test edelim.
    features = ['Cari_Kodu', 'Fatura_Ay', 'Fatura_Gun', 'Historical_Avg_Delay', 'Tutar']
    target = 'Gecikme_Gunu'
    
    df['Cari_Kodu'] = df['Cari_Kodu'].astype('category')
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    
    # 3. Yabancı (Test) verisi üzerinde tahmin yap
    predictions = model.predict(X_test)
    
    # 4. Excel/CSV Raporu İçin DataFrame Oluştur
    report_df = X_test.copy()
    report_df['Gercek_Gecikme'] = y_test.values
    report_df['Yapay_Zeka_Tahmini'] = np.round(predictions, 1)
    
    # Sapma (Hata Payı) = |Gerçek - Tahmin| (Mutlak değer kullanıyoruz)
    report_df['Sapma_Gunu'] = np.abs(report_df['Gercek_Gecikme'] - report_df['Yapay_Zeka_Tahmini']).round(1)
    
    # Finansçılar için sadece okunabilir kolonları bırak
    report_df = report_df[['Cari_Kodu', 'Tutar', 'Gercek_Gecikme', 'Yapay_Zeka_Tahmini', 'Sapma_Gunu']]
    
    # 5. Dosyaya Kaydet
    output_path = os.path.join('src', 'trust_report.csv')
    report_df.to_csv(output_path, index=False)
    
    # 6. Ekrana Vurucu Bir Özet Bas
    print("\n==================================================")
    print("📈 YÖNETİM SUNUMU İÇİN PERFORMANS ÖZETİ")
    print("==================================================")
    print(f"Toplam Test Edilen Fatura Sayısı : {len(report_df)}")
    print(f"Sistemin Ortalama Yanılma Payı   : Sadece {report_df['Sapma_Gunu'].mean():.1f} Gün")
    print("==================================================")
    print(f"Rapor dosyası kaydedildi: {output_path}")
    print("Bu dosyayı Excel'de açıp yan yana karşılaştırmaları patronlara sunabilirsiniz!\n")

if __name__ == "__main__":
    generate_report()