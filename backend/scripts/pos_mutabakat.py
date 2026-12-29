import pandas as pd
from sqlalchemy import create_engine

# Her ay belli gunlerde odenen sabit giderler (yaklasan odemeler)
AYLIK_ODEMELER = [
    {"ad": "Kira", "gun": 1, "tutar": 15000},
    {"ad": "Maaş", "gun": 5, "tutar": 12000},
    {"ad": "Elektrik", "gun": 15, "tutar": 2350},
]
TEDARIKCI_GUNU = 0  # 0 = Pazartesi

# Bir kereye mahsus bilinen buyuk odemeler (vergi, ekipman taksiti vb.)
TEK_SEFERLIK_ODEMELER = [
    {"ad": "Kasa/ekipman alımı", "tarih": "2026-12-08", "tutar": 70000},
    {"ad": "KDV ödemesi", "tarih": "2026-12-28", "tutar": 45000},
]


def verileri_oku():
    engine = create_engine("postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans")
    banka = pd.read_sql("SELECT * FROM bank_transactions ORDER BY transaction_date", engine)
    pos = pd.read_sql("SELECT * FROM pos_transactions", engine)
    return banka, pos


def nakit_tahmini(banka, pos, gun_sayisi=30, esik=20000, gelir_yuzdesi=100):
    """Gecmise bakip onumuzdeki gunlerin bakiyesini tahmin eder.
    esik: bakiye bunun altina inerse uyari ver (TL)
    gelir_yuzdesi: 'ne olur?' icin; 70 = gelirler %30 duserse"""
    banka = banka.copy()
    banka["gun"] = pd.to_datetime(banka["transaction_date"]).dt.date
    son_gun = banka["gun"].max()
    baslangic_bakiye = float(banka["balance"].iloc[-1])
    carpan = gelir_yuzdesi / 100

    # --- GECMISTEN OGRENILENLER ---
    pos_mu = banka["description"].str.contains("POS", case=False, na=False)
    # 1) Haftanin her gunu icin ortalama POS yatisi (Pazartesi, Sali... ayri ayri)
    pos_gunluk = banka[pos_mu].groupby("gun")["amount"].sum()
    pos_gun_ort = pos_gunluk.groupby(pd.to_datetime(pos_gunluk.index).day_of_week).mean()
    # 2) POS disindaki girisler (EFT vb.): gunluk ortalama
    gecmis_gun_sayisi = banka["gun"].nunique()
    diger_giris_ort = banka[(~pos_mu) & (banka["amount"] > 0)]["amount"].sum() / gecmis_gun_sayisi
    # 3) Tedarikci odemesi: gecmis Pazartesilerdeki buyuk cikislarin ortalamasi
    pazartesi = pd.to_datetime(banka["gun"]).dt.day_of_week == TEDARIKCI_GUNU
    tedarikci_ort = -banka[pazartesi & (banka["amount"] < -30000)]["amount"].mean()

    # Zaten satilmis ama parasi henuz gelmemis POS (kesin bilinen giris)
    pos = pos.copy()
    pos["gun"] = pd.to_datetime(pos["settlement_date"]).dt.date
    bekleyen_pos = pos[pos["gun"] > son_gun].groupby("gun")["net_amount"].sum()

    # --- GUN GUN TAHMIN ---
    satirlar = []
    bakiye = baslangic_bakiye
    for t in pd.date_range(son_gun + pd.Timedelta(days=1), periods=gun_sayisi):
        gun = t.date()
        notlar = []

        if gun in bekleyen_pos.index:
            pos_giris = float(bekleyen_pos[gun])
            notlar.append("bekleyen POS tahsilatı")
        else:
            pos_giris = float(pos_gun_ort.get(t.day_of_week, pos_gun_ort.mean())) * carpan
        giris = pos_giris + diger_giris_ort * carpan

        cikis = 0
        for odeme in AYLIK_ODEMELER:
            if t.day == odeme["gun"]:
                cikis += odeme["tutar"]
                notlar.append(odeme["ad"])
        for odeme in TEK_SEFERLIK_ODEMELER:
            if str(gun) == odeme["tarih"]:
                cikis += odeme["tutar"]
                notlar.append(odeme["ad"])
        if t.day_of_week == TEDARIKCI_GUNU:
            cikis += tedarikci_ort
            notlar.append("Tedarikçi")

        bakiye = bakiye + giris - cikis
        if bakiye < 0:
            uyari = "nakit_acigi"
        elif bakiye < esik:
            uyari = "dusuk_bakiye"
        else:
            uyari = ""

        satirlar.append({"tarih": gun, "giris": round(giris, 2), "cikis": round(cikis, 2),
                         "bakiye": round(bakiye, 2), "uyari": uyari, "not": ", ".join(notlar)})

    return pd.DataFrame(satirlar)


if __name__ == "__main__":
    banka, pos = verileri_oku()

    for yuzde in [100, 80, 60]:
        tahmin = nakit_tahmini(banka, pos, gelir_yuzdesi=yuzde)
        print(f"\n=== Senaryo: gelirler normalin %{yuzde}'i ===")
        en_dusuk = tahmin.loc[tahmin["bakiye"].idxmin()]
        print(f"Ay sonu tahmini bakiye: {tahmin['bakiye'].iloc[-1]:,.2f} TL")
        print(f"En düşük bakiye: {en_dusuk['bakiye']:,.2f} TL ({en_dusuk['tarih']}, {en_dusuk['not']})")
        uyarilar = tahmin[tahmin["uyari"] != ""]
        if len(uyarilar) == 0:
            print("Uyarı yok, nakit durumu güvende.")
        else:
            print(f"UYARI: {len(uyarilar)} gün bakiye eşiğin altında! İlk tarih: {uyarilar['tarih'].iloc[0]}")
            print(uyarilar[["tarih", "bakiye", "uyari", "not"]].to_string(index=False))

    nakit_tahmini(banka, pos).to_csv("data/nakit_tahmini.csv", index=False)
