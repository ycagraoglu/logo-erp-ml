# 🚀 LOGO ERP AI: KURULUM VE ÇALIŞTIRMA REHBERİ

Bu proje, Logo ERP verilerini kullanarak **Tahsilat Gecikmesi** ve **Talep Tahmini** yapan çift modüllü bir yapay zeka sistemidir.

### 1. Kütüphaneleri Kur
Terminali aç ve proje klasöründe şu komutu çalıştır:
```bash
pip install pandas numpy xgboost scikit-learn fastapi uvicorn pydantic joblib


2. Ortam Değişkenini Ayarla (DEV Modu)
Mac üzerinde SQL bağlantısı olmadan test yapmak için:

export APP_ENV=DEV

3. Tüm Sistemi Tek Komutla Ateşle (Eğitim + Tahmin + Rapor)
Aşağıdaki komut tüm akışı (veri hazırlama, model eğitme, toplu tahmin ve güven raporları) sırasıyla çalıştırır:

python run_all.py


4. API Servisini Başlat
Anlık tahmin sorguları için servisi ayağa kaldır:

uvicorn src.api_service:app --reload

Swagger Test Paneli: http://127.0.0.1:8000/docs


5. Otomatik Gece Nöbetini Kur (Crontab)
Her gece 03:00'te sistemin kendi kendini güncellemesi için terminale crontab -e yaz ve şu satırı ekle:

0 3 * * * /usr/bin/python3 /Users/KULLANICI_ADIN/PROJE_KLASORUN/run_all.py >> /Users/KULLANICI_ADIN/PROJE_KLASORUN/cron_log.txt 2>&1


📂 Dosya Yapısı Kontrol Listesi
Sistemin çalışması için proje yapısı şu şekilde olmalıdır:

Ana Dizin: * run_all.py

README.md

src/ (Klasör):

Tahsilat Modülü: feature_engineering.py, model_training.py, nightly_batch_predict.py, generate_trust_report.py, data_extraction.sql

Talep Modülü: demand_feature_engineering.py, demand_model_training.py, demand_monthly_predict.py, demand_generate_trust_report.py, demand_data_extraction.sql

Servis: api_service.py

Bu dosya artık tek parça. Mac'te GitHub'dan clone edip bu listeyi yardırabilirsin. B