import subprocess
import os
import sys

def run_script(script_name):
    print(f"\n🚀 Çalıştırılıyor: {script_name}...")
    try:
        # Mevcut python yorumlayıcısını kullanarak scripti çalıştır
        result = subprocess.run([sys.executable, script_name], check=True)
        if result.returncode == 0:
            print(f"✅ {script_name} başarıyla tamamlandı.")
    except Exception as e:
        print(f"❌ {script_name} çalışırken hata oluştu: {e}")
        sys.exit(1)

def start_pipeline():
    print("=== LOGO ERP AI MASTER CONTROLLER BAŞLADI ===")
    
    # 1. VERİ HAZIRLIĞI (Tahsilat ve Talep)
    run_script('src/feature_engineering.py')
    run_script('src/demand_feature_engineering.py')
    
    # 2. MODEL EĞİTİMİ (Zekayı Güncelleme)
    run_script('src/model_training.py')
    run_script('src/demand_model_training.py')
    
    # 3. TOPLU TAHMİNLER VE LOGO'YA YAZIM (Operasyon)
    # Gece nöbeti ve Ay sonu tahmini burada devreye giriyor
    run_script('src/nightly_batch_predict.py')
    run_script('src/demand_monthly_predict.py')
    
    # 4. GÜVEN RAPORLARI (Patronlara verilecek kanıtlar)
    run_script('src/generate_trust_report.py')
    run_script('src/demand_generate_trust_report.py')

    print("\n==============================================")
    print("🎉 TÜM SİSTEM BAŞARIYLA ÇALIŞTI VE LOGO GÜNCELLENDİ!")
    print("Artık API servisini başlatıp sonuçları izleyebilirsin.")
    print("==============================================\n")

if __name__ == "__main__":
    start_pipeline()