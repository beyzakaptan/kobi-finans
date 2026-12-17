from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

PROJE_KOKU = Path(__file__).resolve().parents[2]
VERI_KLASORU = PROJE_KOKU / "data"
engine = create_engine("postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans")

# ---------- 1) Verileri veritabanından oku ----------
banka = pd.read_sql("SELECT * FROM bank_transactions ORDER BY reference_no", engine)
defter = pd.read_sql("SELECT * FROM ledger_entries ORDER BY document_no", engine)

# Sadece gün kalsın (bankada saat var, defterde yok)
banka["tarih"] = pd.to_datetime(banka["transaction_date"]).dt.date
defter["tarih"] = pd.to_datetime(defter["entry_date"]).dt.date

# Henüz eşi bulunmamış kayıtlar ("numara -> satır" listesi)
banka_kalan = {s["reference_no"]: s for _, s in banka.iterrows()}
defter_kalan = {s["document_no"]: s for _, s in defter.iterrows()}
sonuclar = []


def eslestir(kural, durum):
    """Kalan her banka kaydı için, kurala uyan ilk defter kaydını bul ve ikisini eşleştir."""
    for b_no, b in list(banka_kalan.items()):
        for d_no, d in list(defter_kalan.items()):
            if kural(b, d):
                sonuclar.append({"durum": durum, "reference_no": b_no, "document_no": d_no,
                                 "aciklama": b["description"],
                                 "banka_tutar": b["amount"], "defter_tutar": d["amount"],
                                 "banka_tarih": b["tarih"], "defter_tarih": d["tarih"]})
                del banka_kalan[b_no]   # eşi bulundu, listeden çıkar
                del defter_kalan[d_no]
                break


# ---------- 2) Kurallar: en kesinden en gevşeğe ----------
# Kural 1: gün, tutar ve açıklama aynı
eslestir(lambda b, d: b["tarih"] == d["tarih"] and b["amount"] == d["amount"]
         and b["description"] == d["description"], "eslesti")

# Kural 2: tutar ve açıklama aynı, defter 1-3 gün geç
eslestir(lambda b, d: b["amount"] == d["amount"] and b["description"] == d["description"]
         and 0 < (d["tarih"] - b["tarih"]).days <= 3, "gec_tarih")

# Kural 3: gün ve açıklama aynı, tutar farklı
eslestir(lambda b, d: b["tarih"] == d["tarih"] and b["description"] == d["description"],
         "yanlis_tutar")

# Kural 4: bankada olup defterde eşi olmayanlar
for b_no, b in banka_kalan.items():
    sonuclar.append({"durum": "eksik_kayit", "reference_no": b_no, "aciklama": b["description"],
                     "banka_tutar": b["amount"], "banka_tarih": b["tarih"]})

# Kural 5: defterde olup bankada karşılığı olmayanlar
for d_no, d in defter_kalan.items():
    sonuclar.append({"durum": "cift_kayit", "document_no": d_no, "aciklama": d["description"],
                     "defter_tutar": d["amount"], "defter_tarih": d["tarih"]})

sonuc = pd.DataFrame(sonuclar)
sonuc.to_csv(VERI_KLASORU / "mutabakat_sonucu.csv", index=False)

# ---------- 3) Rapor ----------
print("Durumlara göre sayılar:")
print(sonuc["durum"].value_counts())
print("\nSorunlu kayıtlar:")
print(sonuc[sonuc["durum"] != "eslesti"][["durum", "reference_no", "document_no",
                                          "aciklama", "banka_tutar", "defter_tutar"]])

# ---------- 4) Puan: cevap anahtarıyla karşılaştır ----------
beklenen = pd.read_csv(VERI_KLASORU / "beklenen_hatalar.csv")


def anahtar(satir):
    # Eksik kayıtta defter numarası yok. Banka ZR0017'nin defterdeki karşılığı D0017'ydi.
    no = satir["document_no"]
    if satir["durum"] == "eksik_kayit":
        no = "D" + satir["reference_no"][2:]
    return (satir["durum"], no)


bulunan = {anahtar(s) for _, s in sonuc[sonuc["durum"] != "eslesti"].iterrows()}
olmasi_gereken = {(s["hata_turu"], s["document_no"]) for _, s in beklenen.iterrows()}
dogru = bulunan & olmasi_gereken

print(f"\nKonulan hata: {len(olmasi_gereken)} | Bulunan: {len(bulunan)} | Doğru bulunan: {len(dogru)}")
print(f"Başarı: %{100 * len(dogru) / len(olmasi_gereken):.0f}")