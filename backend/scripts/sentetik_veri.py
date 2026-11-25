from pathlib import Path
import pandas as pd

# Bu dosya backend/scripts/içinde. İki üst klasör çıkınca proje köküne (kobi-finans)ulaşırız.
PROJE_KOKU = Path(__file__).resolve().parents[2]
VERI_KLASORU = PROJE_KOKU / "data"

banka_hareketleri = [
    {"bank_name": "Ziraat", "reference_no": "ZR0001", "transaction_date": "2026-11-01 10:15",
     "description": "KIRA ODEMESI KASIM", "counterparty": "Ev Sahibi",
     "amount": -15000.00, "balance": 35000.00},
    {"bank_name": "Ziraat", "reference_no": "ZR0002", "transaction_date": "2026-11-02 09:00",
     "description": "POS UYE ISYERI 0123 NET TUTAR", "counterparty": "POS",
     "amount": 9750.00, "balance": 44750.00},
    {"bank_name": "Ziraat", "reference_no": "ZR0003", "transaction_date": "2026-11-03 14:32",
     "description": "EFT FATURA ODEMESI F-1001", "counterparty": "Müşteri A",
     "amount": 4200.00, "balance": 48950.00},
         {"bank_name": "Ziraat", "reference_no": "ZR0004", "transaction_date": "2026-11-04 17:00",
     "description": "MAAS ODEMESI KASIM", "counterparty": "Ahmet Yılmaz",
     "amount": -12000, "balance": 36950.00},
     
]

#Listeyi pandas tablosuna çevir.Excel sayfasının pythondaki hali.
df = pd.DataFrame(banka_hareketleri)
print(df)

#Tabloyu CSV olarak kaydet. Pandasın satır numaaralarını dosyaya yazmamak için inex=False yazıyoruz.
df.to_csv(VERI_KLASORU / "banka_hareketleri.csv", index=False)
print("Kaydedildi:", VERI_KLASORU / "banka_hareketleri.csv")



