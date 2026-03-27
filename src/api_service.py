from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import os

app = FastAPI(title="Logo ERP Akıllı Tahmin API")

# 1. Modelleri Yükle
MODEL_COLLECTION_PATH = os.path.join('src', 'model_xgboost_v1.pkl')
MODEL_DEMAND_PATH = os.path.join('src', 'model_demand_v1.pkl')

if os.path.exists(MODEL_COLLECTION_PATH):
    model_collection = joblib.load(MODEL_COLLECTION_PATH)
    print("Tahsilat Modeli Yüklendi.")
else:
    model_collection = None
    print("UYARI: Tahsilat Modeli Bulunamadı!")

if os.path.exists(MODEL_DEMAND_PATH):
    model_demand = joblib.load(MODEL_DEMAND_PATH)
    print("Talep Modeli Yüklendi.")
else:
    model_demand = None
    print("UYARI: Talep Modeli Bulunamadı!")


# 2. Veri Şemaları (Pydantic)

class CollectionPredictionInput(BaseModel):
    Cari_Kodu: str
    Fatura_Ay: int
    Fatura_Gun: int
    Historical_Avg_Delay: float
    Tutar: float

class DemandPredictionInput(BaseModel):
    Malzeme_Kodu: str
    Yil: int
    Ay: int
    Lag_1: float
    Lag_2: float
    Lag_12: float


# 3. Endpointler

@app.get("/")
def read_root():
    return {"message": "Logo ERP Tahmin Servisi Çalışıyor.", "modules": ["Collection", "Demand"]}

@app.post("/predict-delay")
def predict_delay(data: CollectionPredictionInput):
    """
    Tahsilat Gecikme Tahmini Endpoint'i.
    """
    if model_collection is None:
        raise HTTPException(status_code=500, detail="Tahsilat modeli sistemde yüklü değil.")
    
    try:
        # Girdiyi DataFrame'e çevir
        X = pd.DataFrame([data.dict()])
        
        # Cari_Kodu kategorik tipte olmalı
        X['Cari_Kodu'] = X['Cari_Kodu'].astype('category')
        
        # Tahmin yap
        prediction = model_collection.predict(X)[0]
        
        return {
            "Cari_Kodu": data.Cari_Kodu,
            "Tahmini_Gecikme_Gunu": round(float(prediction), 1)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict-demand")
def predict_demand(data: DemandPredictionInput):
    """
    Talep (Satış Miktarı) Tahmini Endpoint'i.
    """
    if model_demand is None:
        raise HTTPException(status_code=500, detail="Talep modeli sistemde yüklü değil.")
    
    try:
        # Girdiyi DataFrame'e çevir
        X = pd.DataFrame([data.dict()])
        
        # Malzeme_Kodu kategorik tipte olmalı
        X['Malzeme_Kodu'] = X['Malzeme_Kodu'].astype('category')
        
        # Tahmin yap
        prediction = model_demand.predict(X)[0]
        
        return {
            "Malzeme_Kodu": data.Malzeme_Kodu,
            "Tahmini_Satis_Miktari": round(float(prediction), 2)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
