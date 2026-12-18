from pathlib import Path

import pandas as pd
from fastapi import FastAPI, Response
from sqlalchemy import create_engine

# Veritabanına bağlanma adresi (veri_yukle.py ile aynı)
engine = create_engine("postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans")

# Projenin ana klasörü: main.py -> app -> backend -> kobi-finans
PROJE = Path(__file__).resolve().parents[2]

app = FastAPI(title="KOBİ Finans API")
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def json_yap(df):
    # Tabloyu tarayıcının anlayacağı JSON yazısına çevirir
    metin = df.to_json(orient="records", date_format="iso", force_ascii=False)
    return Response(content=metin, media_type="application/json")


@app.get("/saglik")
def saglik():
    return {"durum": "çalışıyor"}


@app.get("/banka")
def banka():
    df = pd.read_sql("SELECT * FROM bank_transactions ORDER BY transaction_date", engine)
    return json_yap(df)


@app.get("/defter")
def defter():
    df = pd.read_sql("SELECT * FROM ledger_entries ORDER BY entry_date", engine)
    return json_yap(df)


@app.get("/mutabakat")
def mutabakat():
    df = pd.read_csv(PROJE / "data" / "mutabakat_sonucu.csv")
    return json_yap(df)