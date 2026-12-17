from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

PROJE_KOKU = Path(__file__).resolve().parents[2]
VERI_KLASORU = PROJE_KOKU / "data"

# Veritabanının adresi: kullanıcı:şifre@bilgisayar:kapı/veritabanı_adı
# (docker-compose.yml'de yazdığımız bilgilerin aynısı)
DB_ADRESI = "postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans"
engine = create_engine(DB_ADRESI)

# Hangi CSV dosyası hangi tabloya gidecek
ESLESMELER = {
    "banka_hareketleri.csv": "bank_transactions",
    "pos_satislari.csv": "pos_transactions",
    "defter.csv": "ledger_entries",
}

with engine.begin() as baglanti:
    # Önce tabloları boşalt: program tekrar çalışınca aynı kayıtlar iki kez eklenmesin
    baglanti.execute(text(
        "TRUNCATE bank_transactions, pos_transactions, ledger_entries RESTART IDENTITY"
    ))

    for dosya, tablo in ESLESMELER.items():
        df = pd.read_csv(VERI_KLASORU / dosya)

        # Adı _date ile biten sütunları gerçek tarihe çevir (CSV'de düz yazı olarak duruyorlar)
        for sutun in df.columns:
            if sutun.endswith("_date"):
                df[sutun] = pd.to_datetime(df[sutun])

        # Tabloyu veritabanındaki tabloya ekle
        df.to_sql(tablo, baglanti, if_exists="append", index=False)
        print(f"{dosya} -> {tablo}: {len(df)} satır yüklendi")
        