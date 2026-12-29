import random

import pandas as pd

from pos_mutabakat import verileri_oku, pos_mutabakat


def pos_satirlari(banka):
    return banka[banka["description"].str.contains("POS", case=False, na=False)].index.tolist()


def hata_ekle(pos, banka, seed):
    """Temiz verinin bir kopyasina bilerek hata koyar, cevap anahtarini da dondurur."""
    rnd = random.Random(seed)
    pos = pos.copy()
    banka = banka.copy()
    banka["gun"] = pd.to_datetime(banka["transaction_date"]).dt.date
    banka_pos = pos_satirlari(banka)
    cevap = set()

    # a) 5 satista banka komisyonu fazla kessin (bankaya da o kadar az yatsin)
    for i in rnd.sample(list(pos.index), 5):
        fazla = round(rnd.uniform(0.5, 5), 2)
        pos.loc[i, "commission_amount"] += fazla
        pos.loc[i, "net_amount"] -= fazla
        gun = pd.to_datetime(pos.loc[i, "settlement_date"]).date()
        ayni_gun = [b for b in banka_pos if banka.loc[b, "gun"] == gun]
        banka.loc[ayni_gun, "amount"] -= fazla
        cevap.add(("komisyon", pos.loc[i, "reference_no"]))

    # b) 3 gun banka eksik yatirsin, c) 1 gun hic yatirmasin
    secilen = rnd.sample(banka_pos, 4)
    for b in secilen[:3]:
        banka.loc[b, "amount"] -= round(rnd.uniform(50, 500), 2)
        cevap.add(("gun", banka.loc[b, "gun"]))
    cevap.add(("gun", banka.loc[secilen[3], "gun"]))
    banka = banka.drop(index=secilen[3])

    return pos, banka.drop(columns="gun"), cevap


def bulunanlar(yanlis_komisyon, gunler):
    bulunan = {("komisyon", r) for r in yanlis_komisyon["reference_no"]}
    sorunlu = gunler[gunler["durum"].isin(["fark_var", "yatmadi"])]
    bulunan |= {("gun", g) for g in sorunlu.index}
    return bulunan


temiz_pos, temiz_banka = verileri_oku()
ekstre_bitis = pd.to_datetime(temiz_banka["transaction_date"]).dt.date.max()
sonuclar = []

for seed in range(1, 11):
    pos, banka, cevap = hata_ekle(temiz_pos, temiz_banka, seed)
    yanlis_komisyon, gunler = pos_mutabakat(pos, banka, ekstre_bitis)
    bulunan = bulunanlar(yanlis_komisyon, gunler)

    dogru = len(bulunan & cevap)
    precision = dogru / len(bulunan) if bulunan else 0
    recall = dogru / len(cevap)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0

    sonuclar.append({"seed": seed, "konulan": len(cevap), "bulunan": len(bulunan),
                     "dogru": dogru, "precision": precision, "recall": recall, "f1": f1})

tablo = pd.DataFrame(sonuclar)
tablo.to_csv("data/pos_dogruluk.csv", index=False)
print(tablo.round(3).to_string(index=False))
print()
print(f"Ortalama precision: %{tablo['precision'].mean() * 100:.1f}")
print(f"Ortalama recall:    %{tablo['recall'].mean() * 100:.1f}")
print(f"Ortalama F1:        %{tablo['f1'].mean() * 100:.1f}")
