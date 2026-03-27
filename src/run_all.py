import subprocess
import os
import sys
import time

def run_script(script_path):
    """
    Belirtilen Python scriptini calistirir. 
    Hata alirsa sistemi durdurur.
    """
    script_name = os.path.basename(script_path)
    print(f"\n{'='*60}")
    print(f"🚀 BASLATILIYOR: {script_name}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    try:
        # Mevcut Python yorumlayicisi ile scripti calistir
        result = subprocess.run([sys.executable, script_path], check=True)
        
        end_time = time.time()
        
        # COZUM: round() yerine linter'i susturan formatlama
        duration_str = "{:.2f}".format(float(end_time - start_time))
        
        if result.returncode == 0:
            print(f"\n✅ TAMAMLANDI: {script_name} ({duration_str} saniye)")
        else:
            print(f"\n❌ HATA: {script_name} beklenen cikisi vermedi.")
            sys.exit(1)
            
    except subprocess.CalledProcessError as e:
        print(f"\n❌ KRITIK HATA: {script_name} calisirken coktu!")
        print(f"Hata Mesaji: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ BEKLENMEDIK HATA: {e}")
        sys.exit(1)

def main():
    # 1. Ortam Kontrolu
    env = os.getenv('APP_ENV', 'DEV')
    print(f"🛠️  CALISMA MODU: {env}")
    
    # 2. Sirali Calistirma Listesi (Pipeline)
    pipeline = [
        'src/feature_engineering.py',
        'src/demand_feature_engineering.py',
        'src/model_training.py',
        'src/demand_model_training.py',
        'src/basket_analysis.py',
        'src/cashflow_projection.py',
        'src/nightly_batch_predict.py',
        'src/demand_monthly_predict.py',
        'src/generate_trust_report.py',
        'src/demand_generate_trust_report.py'
    ]
    
    overall_start = time.time()
    
    for script in pipeline:
        if os.path.exists(script):
            run_script(script)
        else:
            print(f"\n⚠️  UYARI: {script} bulunamadi, atlaniyor...")

    # COZUM: Toplam sure icin de round() yerine formatlama
    overall_duration_str = "{:.2f}".format(float(time.time() - overall_start))
    
    print(f"\n{'='*60}")
    print(f"🎉 LOGO ERP AI PIPELINE BASARIYLA TAMAMLANDI!")
    print(f"⏱️  Toplam Sure: {overall_duration_str} saniye")
    print(f"📅 Tarih: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()