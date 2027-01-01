import sys
from pathlib import Path
 
import pandas as pd
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine
 
# Projenin ana klasoru: main.py -> app -> backend -> kobi-finans
PROJE = Path(__file__).resolve().parents[2]
 
# scripts klasorundeki motorlari (POS mutabakati, nakit akisi) kullanabilmek icin
sys.path.append(str(PROJE / "backend" / "scripts"))
from nakit_akisi import nakit_tahmini, verileri_oku as nakit_verileri  # noqa: E402
from pos_mutabakat import pos_mutabakat, verileri_oku as pos_verileri  # noqa: E402
 
# Veritabanina baglanma adresi (veri_yukle.py ile ayni)
engine = create_engine("postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans")
 
app = FastAPI(title="KOBİ Finans API")
 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
 
 
def json_metni(df):
    # Tabloyu tarayicinin anlayacagi JSON yazisina cevirir
    return df.to_json(orient="records", date_format="iso", force_ascii=False)
 
 
def json_yap(df):
    return Response(content=json_metni(df), media_type="application/json")
 
 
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
 
 
@app.get("/pos-mutabakat")
def pos_mutabakat_sonucu():
    pos, banka_df = pos_verileri()
    yanlis_komisyon, gunler = pos_mutabakat(pos, banka_df)
 
    gunler = gunler.reset_index().rename(columns={"index": "gun"})
    gunler["gun"] = gunler["gun"].astype(str)
    yanlis_komisyon = yanlis_komisyon.astype(str)  # tarihler dahil her seyi yaziya cevir
 
    metin = '{"gunler": ' + json_metni(gunler) + ', "yanlis_komisyon": ' + json_metni(yanlis_komisyon) + "}"
    return Response(content=metin, media_type="application/json")
 
 
@app.get("/nakit-akisi")
def nakit_akisi(gelir_yuzdesi: int = 100, esik: float = 20000):
    banka_df, pos = nakit_verileri()
    tahmin = nakit_tahmini(banka_df, pos, esik=esik, gelir_yuzdesi=gelir_yuzdesi)
    tahmin["tarih"] = tahmin["tarih"].astype(str)
    return json_yap(tahmin)
 