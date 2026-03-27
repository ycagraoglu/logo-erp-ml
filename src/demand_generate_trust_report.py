import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split

def generate_demand_report():
    print("📊 Üretim/Satınalma Yöneticileri İçin Talep Güven Raporu hazırlanıyor...")
    
    data_path = os.path.join('src', 'demand_processed_features.csv')
    model_path = os.path.join('src', 'model_demand_v1.pkl')
    
    if not os.path.exists(data_path) or not os.path.exists(model_path):
        print("Hata: demand_processed_features.csv veya model_demand_v1.pkl bulunamadı.")
        print("Lütfen önce veriyi hazırlayıp modeli eğitin.")
        return
        
    # 1. Veriyi ve Modeli Yükle
    df = pd.read_csv(data_path)
    model = joblib.load(model_path)
    
    # 2. Test Setini Ayırma (ZAMAN SERİSİ İSPAT ADIMI)
    # Eğitirken yaptığımız gibi shuffle=False kullanıyoruz. 
    # Yani modelin hiç görmediği "kronolojik olarak en son %20'lik" veriyi test ediyoruz.
    features = ['Malzeme_Kodu', 'Yil', 'Ay', 'Lag_1', 'Lag_2', 'Lag_12']
    target = 'Toplam_Satis_Miktari'
    
    df['Malzeme_Kodu'] = df['Malzeme_Kodu'].astype('category')
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, shuffle=False)
    
    # 3. Gelecek (Test) verisi üzerinde tahmin yap
    predictions = model.predict(X_test)
    
    # 4. Excel/CSV Raporu İçin DataFrame Oluştur
    report_df = X_test[['Malzeme_Kodu', 'Yil', 'Ay']].copy()
    report_df['Gercek_Satis_Adedi'] = y_test.values
    
    # Satış miktarı küsuratlı (0.5 çanta) olmaz, bu yüzden yuvarlayıp integer (tam sayı) yapıyoruz.
    # Negatif bir tahmin gelirse diye (istisnai durumlar) minimum 0 olacak şekilde kırpıyoruz.
    report_df['Yapay_Zeka_Tahmini'] = np.round(predictions).astype(int)
    report_df['Yapay_Zeka_Tahmini'] = report_df['Yapay_Zeka_Tahmini'].apply(lambda x: max(0, x))
    
    # Sapma (Hata Payı) = |Gerçek - Tahmin|
    report_df['Sapma_Adedi'] = np.abs(report_df['Gercek_Satis_Adedi'] - report_df['Yapay_Zeka_Tahmini'])
    
    # 5. Dosyaya Kaydet
    output_path = os.path.join('src', 'demand_trust_report.csv')
    report_df.to_csv(output_path, index=False)
    
    # 6. Ekrana Vurucu Bir Özet Bas
    print("\n==================================================")
    print("📦 TALEP TAHMİNİ PERFORMANS ÖZETİ (YÖNETİM SUNUMU)")
    print("==================================================")
    print(f"Test Edilen Gelecek Ay Sayısı (Satır) : {len(report_df)}")
    print(f"Sistemin Ortalama Yanılma Payı        : Sadece {report_df['Sapma_Adedi'].mean():.1f} Adet")
    print("==================================================")
    print(f"Rapor dosyası kaydedildi: {output_path}")
    print("Bu dosyayı Excel'de açıp Gerçek vs Tahmin kıyaslamasını patronlara sunabilirsiniz!\n")

if __name__ == "__main__":
    generate_demand_report()