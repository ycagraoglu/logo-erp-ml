import subprocess
import os
import sys

def run_script(script_name):
    """Scriptleri calistirir ve hata kontrolu yapar."""
    print(f"\n🚀 Calistiriliyor: {script_name}...")
    try:
        # Mevcut python yorumlayıcısını kullanarak scripti calistir
        result = subprocess.run([sys.executable, script_name], check=True)
        if result.returncode == 0:
            print(f"✅ {script_name} basariyla tamamlandi.")
    except Exception as e:
        print(f"❌ {script_name} calisirken kritik hata olustu: {e}")
        # Bir script hata verirse tum sureci durdur ki hatalı veriyle devam etmeyelim
        sys.exit(1)

def start_pipeline():
    print("==============================================")
    print("📊 LOGO ERP AI MASTER CONTROLLER (V2.0) BASLADI")
    print("==============================================")
    
    # 1. VERI HAZIRLIGI (Tahsilat ve Talep)
    run_script('src/feature_engineering.py')
    run_script('src/demand_feature_engineering.py')
    
    # 2. MODEL EGITIMI (Zekayi Guncelleme)
    run_script('src/model_training.py')
    run_script('src/demand_model_training.py')
    
    # 3. YENI MODUL: SEPET ANALIZI (Birliktelik Kuralları)
    # Bu script 'market_basket_rules.csv' dosyasını olusturur
    run_script('src/basket_analysis.py')
    
    # 4. TOPLU TAHMINLER VE LOGO'YA YAZIM
    run_script('src/nightly_batch_predict.py')
    run_script('src/demand_monthly_predict.py')
    
    # 5. GUVEN RAPORLARI (Performans Olcumu)
    run_script('src/generate_trust_report.py')
    run_script('src/demand_generate_trust_report.py')

    print("\n==============================================")
    print("🎉 TUM SISTEM VE SEPET ANALIZI BASARIYLA GUNCELLENDI!")
    print("Simdi API servisini baslatip sonuclari izleyebilirsin.")
    print("==============================================\n")

if __name__ == "__main__":
    start_pipeline()