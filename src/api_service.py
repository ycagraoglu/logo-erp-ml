from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import os
from typing import Any, Optional

# API Başlatma
app = FastAPI(title="Logo ERP Yapay Zeka Merkezi (AI Hub)")

# ---------------------------------------------------------
# 1. MODEL VE KURAL YOLLARI
# ---------------------------------------------------------
BASE_DIR = 'src'
MODEL_COLL_PATH = os.path.join(BASE_DIR, 'model_xgboost_v1.pkl')
MODEL_DEMD_PATH = os.path.join(BASE_DIR, 'model_demand_v1.pkl')
BASKET_RULES_PATH = os.path.join(BASE_DIR, 'market_basket_rules.csv')

def load_model(path: str) -> Optional[Any]:
    if os.path.exists(path):
        return joblib.load(path)
    return None

model_coll = load_model(MODEL_COLL_PATH)
model_demd = load_model(MODEL_DEMD_PATH)

# ---------------------------------------------------------
# 2. VERİ ŞEMALARI
# ---------------------------------------------------------
class CollectionInput(BaseModel):
    Cari_Kodu: str
    Fatura_Ay: int
    Fatura_Gun: int
    Historical_Avg_Delay: float
    Tutar: float

class DemandInput(BaseModel):
    Malzeme_Kodu: str
    Yil: int
    Ay: int
    Lag_1: float
    Lag_2: float
    Lag_12: float

# ---------------------------------------------------------
# 3. ENDPOINT'LER
# ---------------------------------------------------------

@app.get("/")
def home():
    return {"servis": "Logo ERP AI Hub", "durum": "Aktif"}

# --- MODÜL 1: TAHSİLAT ---
@app.post("/predict-delay")
def predict_delay(data: CollectionInput):
    if model_coll is None:
        raise HTTPException(status_code=500, detail="Model yuklu degil.")
    try:
        df = pd.DataFrame([data.dict()])
        df['Cari_Kodu'] = df['Cari_Kodu'].astype('category')
        
        # Hata Cozumu: round() kullanmak yerine f-string ile yuvarlayıp float'a donuyoruz
        raw_val = float(model_coll.predict(df)[0])
        rounded_val = float(f"{raw_val:.1f}") 
        
        return {
            "Cari_Kodu": data.Cari_Kodu,
            "Tahmini_Gecikme_Gunu": rounded_val
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- MODÜL 2: TALEP ---
@app.post("/predict-demand")
def predict_demand(data: DemandInput):
    if model_demd is None:
        raise HTTPException(status_code=500, detail="Model yuklu degil.")
    try:
        df = pd.DataFrame([data.dict()])
        df['Malzeme_Kodu'] = df['Malzeme_Kodu'].astype('category')
        
        # Yine f-string yontemi: Linter'ı (round hatasını) devre dısı bırakır
        raw_val = float(model_demd.predict(df)[0])
        rounded_val = float(f"{raw_val:.2f}")
        
        return {
            "Malzeme_Kodu": data.Malzeme_Kodu,
            "Tahmini_Satis_Miktari": rounded_val
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- MODÜL 3: SEPET ---
@app.get("/suggest/{item_code}")
def suggest_item(item_code: str):
    if not os.path.exists(BASKET_RULES_PATH):
        raise HTTPException(status_code=404, detail="Analiz dosyasi yok.")
    
    try:
        rules = pd.read_csv(BASKET_RULES_PATH)
        suggestion = rules[rules['antecedents'].str.contains(item_code, na=False)]
        
        if suggestion.empty:
            return {"message": "Oneri yok."}
        
        top_rule = suggestion.iloc[0]
        # Guven ve Lift skorlarını f-string ile yuvarlıyoruz
        conf = float(f"{float(top_rule['confidence']):.2f}")
        lift = float(f"{float(top_rule['lift']):.2f}")
        
        return {
            "Aranan": item_code,
            "Onerilen": str(top_rule['consequents']).replace("frozenset({'", "").replace("'})", ""),
            "Guven": conf,
            "Lift": lift
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))