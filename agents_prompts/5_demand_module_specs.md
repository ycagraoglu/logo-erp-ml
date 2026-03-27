# Expansion Pack: Demand Forecasting Module (Talep Tahmini)

Bu proje artık iki modüllüdür:
1. Tahsilat Öngörüsü (Collection Prediction) - Tamamlandı.
2. Talep Tahmini (Demand Forecasting) - Yeni Başlıyor.

Tüm ajanlar, "Talep Tahmini" ile ilgili bir görev aldıklarında aşağıdaki kurallara uymak zorundadır:

## 1. Veritabanı Mühendisi Kuralları
- Toptan (8) ve Perakende (7) satış fişlerinin satırlarını (`LG_XXX_XX_STLINE`) kullanarak aylık satış hacimlerini çekeceksin.
- `LG_001_ITEMS` tablosu ile JOIN yaparak `Malzeme_Kodu`, `Yil`, `Ay`, `Toplam_Satis_Miktari` kolonlarını GROUP BY ile hesaplayan `demand_data_extraction.sql` dosyasını yazacaksın.

## 2. Veri Bilimci Kuralları
- Zaman serisi (Time-Series) kuralları geçerlidir. Her malzeme için "Bir önceki ayın satışı (Lag_1)" ve "Geçen senenin aynı ayının satışı (Lag_12)" gibi özellikleri `.shift()` ile hesaplayacaksın. Data leakage olmamasına dikkat et.
- Hedef değişkenimiz o ayki `Toplam_Satis_Miktari`'dır. Çıktıyı `demand_processed_features.csv` olarak kaydeden `demand_feature_engineering.py` scriptini yazacaksın. `APP_ENV` mantığını koru.

## 3. ML Mühendisi Kuralları
- Zaman serisi olduğu için rastgele `train_test_split` YAPILMAZ. Verinin en eski %80'i Train, en yeni %20'si Test olacak şekilde `shuffle=False` ile ayır.
- XGBoost Regresyon modelini `model_demand_v1.pkl` adıyla kaydeden `demand_model_training.py` scriptini yazacaksın.

## 4. Backend Uzmanı Kuralları
- Eski `api_service.py` dosyamıza yeni bir endpoint (`/predict-demand`) ekleyeceksin.