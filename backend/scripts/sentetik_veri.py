from datetime import date, timedelta
from pathlib import Path
import random

import pandas as pd

PROJE_KOKU = Path(__file__).resolve().parents[2]
VERI_KLASORU = PROJE_KOKU / "data"

# her çalıştırmada aynı rastgele sayıları üretmek için seed belirliyoruz
random.seed(42)

BASLANGIC_TARIHI = date(2026, 11, 1)
GUN_SAYISI = 30
BASLANGIC_BAKIYESI = 50000.00

#tek bir banka hareketini sözlük olarak döndüren fonksiyon tanımlıyoruz
def hareket(gun, saat, aciklama, karsi_taraf, tutar):
    return{"transaction_date": f"{gun} {saat}", "description": aciklama, "counterparty": karsi_taraf, "amount": tutar}

    # ---------- POS SATIŞLARI ----------
KOMISYON_ORANI = 0.025  # %2,5

pos_satislari = []

for i in range(GUN_SAYISI):
    gun = BASLANGIC_TARIHI + timedelta(days=i)
    satis_sayisi = random.randint(15, 40)

    # İç döngü: o günün her satışı için. "_" = "sayacı kullanmayacağım" demek.
    for _ in range(satis_sayisi):
        # :02d -> sayıyı 2 haneye tamamla (9 -> "09")
        saat = f"{random.randint(9, 19):02d}:{random.randint(0, 59):02d}"
        brut = round(random.uniform(20, 800), 2)
        komisyon = round(brut * KOMISYON_ORANI, 2)

        pos_satislari.append({
            "terminal_id": "T0123",
            "transaction_date": f"{gun} {saat}",
            "settlement_date": gun + timedelta(days=1),  # para ertesi gün geçer
            "gross_amount": brut,
            "commission_amount": komisyon,
            "net_amount": round(brut - komisyon, 2),
        })

pos_df = pd.DataFrame(pos_satislari)
pos_df = pos_df.sort_values("transaction_date").reset_index(drop=True)
pos_df["reference_no"] = [f"POS{n:05d}" for n in range(1, len(pos_df) + 1)]

pos_df.to_csv(VERI_KLASORU / "pos_satislari.csv", index=False)
print(pos_df.head())
print(f"Toplam {len(pos_df)} POS satışı, toplam komisyon: {pos_df['commission_amount'].sum():,.2f} TL")

# Her ödeme gününe düşecek net POS tutarı 
gunluk_pos = pos_df.groupby("settlement_date")["net_amount"].sum().round(2)
print(gunluk_pos.head())
# ---------- POS SATIŞLARI BİTTİ ----------

hareketler = []
    
    
for i in range(GUN_SAYISI):
    gun = BASLANGIC_TARIHI + timedelta(days = i)
    # her gün dünkü kartlı satışların parası POS tan gelir.
        # O güne POS'tan para düşüyorsa, net toplamı bankaya giriş olarak yaz.
    if gun in gunluk_pos.index:
        hareketler.append(hareket(gun, "09:00", "POS UYE ISYERI 0123 NET TUTAR", "POS", gunluk_pos[gun]))
    
#bazı günler müşteri EFT ile fatura öder. random.random() 0 ile 1 arasında sayı verir
# 0.3 ten küçükse yani %30 ihtimalle bu blok çalışır.
    if random.random() < 0.3:
        eft_tutari = round(random.uniform(1000, 8000), 2)
        hareketler.append(hareket(gun, "14:30", "EFT FATURA ODEMESI", "Müşteri", eft_tutari))

    #ayın belli günlerinde sabit giderler vardır 

    if gun.day == 1:
        hareketler.append(hareket(gun, "10:15", "KIRA ODEMESI", "Ev Sahibi", -15000.00))

    if gun.day == 5:
        hareketler.append(hareket(gun, "17:00", "MAAS ODEMESI", "Ahmet Yılmaz", -12000.00))
        
    if gun.day == 15:
        hareketler.append(hareket(gun, "11:30", "ELEKTRIK FATURASI", "CK Enerji", -2350.00))

    if gun.weekday() == 0:
        tedarikci_odemesi = round(random.uniform(40000, 70000), 2)
        hareketler.append(hareket(gun, "15:45", "TEDARIKCI ODEMESI", "Toptancı A.Ş.", -tedarikci_odemesi))


df = pd.DataFrame(hareketler)


# Tarihine göre sırala (aynı gün içinde saat sırasına da uyar).
df = df.sort_values(by="transaction_date").reset_index(drop=True)

# Sabit ve sıra numarası olan sütunlar.
df["bank_name"] = "Ziraat"
df["reference_no"] = [f"ZR{n:04d}" for n in range(1, len(df) + 1)]

# bakiye : başlangıç + o satıra kadarki tüm tutarların toplamı 
#cumsum kümülatif toplamdır.
df["balance"] = (BASLANGIC_BAKIYESI + df["amount"].cumsum()).round(2)


# Sütunları veri modelindeki sıraya koy.
df = df[["bank_name", "reference_no", "transaction_date", "description",
         "counterparty", "amount", "balance"]]

print(df.head(10))
print(f"Toplam {len(df)} hareket, ay sonu bakiyesi: {df['balance'].iloc[-1]:,.2f} TL")

df.to_csv(VERI_KLASORU / "banka_hareketleri.csv", index=False)


# ---------- ŞİRKET DEFTERİ ----------
# Açıklamada hangi kelime geçiyorsa hangi kategori olduğu
KATEGORILER = {
    "POS": "satis",
    "EFT FATURA": "tahsilat",
    "KIRA": "kira",
    "MAAS": "maas",
    "ELEKTRIK": "fatura",
    "TEDARIKCI": "tedarikci",
}


def kategori_bul(aciklama):
    for anahtar, kategori in KATEGORILER.items():
        if anahtar in aciklama:
            return kategori
    return "diger"


defter = pd.DataFrame({
    "entry_date": pd.to_datetime(df["transaction_date"]).dt.date,
    "document_no": [f"D{n:04d}" for n in range(1, len(df) + 1)],
    "description": df["description"],
    "category": df["description"].apply(kategori_bul),
    "account": "banka",
    "amount": df["amount"],
})

defter.to_csv(VERI_KLASORU / "defter_temiz.csv", index=False)
print(defter.head(10))
print(defter.groupby("category")["amount"].sum().round(2))

# ---------- KONTROL: Banka ve defter tutuyor mu? ----------
banka_toplam = df["amount"].sum()
defter_toplam = defter["amount"].sum()
print("Banka toplamı:", round(banka_toplam, 2))
print("Defter toplamı:", round(defter_toplam, 2))
print("Tutuyor mu?", round(banka_toplam, 2) == round(defter_toplam, 2))


# ---------- KASITLI HATALAR ----------
# Muhasebecinin yapabileceği hataları deftere bilerek koyuyoruz.
# Neyi nereye koyduğumuzu "cevap anahtarı"na yazıyoruz.
# Temiz defterin bir kopyasını alıyor ve rastgele seçtiği 10 satıra 4 çeşit "muhasebeci hatası" yapıyor

hatali_defter = defter.copy()
cevap_anahtari = []

# 10 farklı satır seç, her hata türüne birkaç tane ayır
secilenler = random.sample(list(hatali_defter.index), 10)
eksik = secilenler[0:3]
yanlis_tutar = secilenler[3:6]
gec_tarih = secilenler[6:8]
cift = secilenler[8:10]

# 1) Yanlış tutar: muhasebeci tutarı yanlış yazmış
for i in yanlis_tutar:
    dogru = hatali_defter.loc[i, "amount"]
    yanlis = round(dogru + random.choice([-100, -10, 10, 100]), 2)
    hatali_defter.loc[i, "amount"] = yanlis
    cevap_anahtari.append({"hata_turu": "yanlis_tutar",
                           "document_no": hatali_defter.loc[i, "document_no"],
                           "aciklama": hatali_defter.loc[i, "description"],
                           "dogru_tutar": dogru, "deftere_yazilan": yanlis})

# 2) Geç tarih: muhasebeci kaydı 2 gün geç girmiş
for i in gec_tarih:
    hatali_defter.loc[i, "entry_date"] = hatali_defter.loc[i, "entry_date"] + timedelta(days=2)
    cevap_anahtari.append({"hata_turu": "gec_tarih",
                           "document_no": hatali_defter.loc[i, "document_no"],
                           "aciklama": hatali_defter.loc[i, "description"],
                           "dogru_tutar": hatali_defter.loc[i, "amount"], "deftere_yazilan": None})

# 3) Çift kayıt: aynı hareket deftere iki kez girilmiş
kopyalar = hatali_defter.loc[cift].copy()
kopyalar["document_no"] = [f"D9{n:03d}" for n in range(1, len(kopyalar) + 1)]
for _, satir in kopyalar.iterrows():
    cevap_anahtari.append({"hata_turu": "cift_kayit",
                           "document_no": satir["document_no"],
                           "aciklama": satir["description"],
                           "dogru_tutar": None, "deftere_yazilan": satir["amount"]})

# 4) Eksik kayıt: muhasebeci bu hareketleri hiç yazmamış
for i in eksik:
    cevap_anahtari.append({"hata_turu": "eksik_kayit",
                           "document_no": hatali_defter.loc[i, "document_no"],
                           "aciklama": hatali_defter.loc[i, "description"],
                           "dogru_tutar": hatali_defter.loc[i, "amount"], "deftere_yazilan": None})
hatali_defter = hatali_defter.drop(eksik)

# Kopyaları ekle, tarihe göre sırala, kaydet
hatali_defter = pd.concat([hatali_defter, kopyalar])
hatali_defter = hatali_defter.sort_values("entry_date").reset_index(drop=True)
hatali_defter.to_csv(VERI_KLASORU / "defter.csv", index=False)

cevap_df = pd.DataFrame(cevap_anahtari)
cevap_df.to_csv(VERI_KLASORU / "beklenen_hatalar.csv", index=False)

# Karşılaştırma: artık tutmamalı
print("\n--- HATALI DEFTER ---")
print("Banka satır sayısı:", len(df), "| Defter satır sayısı:", len(hatali_defter))
print("Banka toplamı:", round(df["amount"].sum(), 2))
print("Defter toplamı:", round(hatali_defter["amount"].sum(), 2))
print("\nCevap anahtarı:")
print(cevap_df)

