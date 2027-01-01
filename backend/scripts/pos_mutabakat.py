import pandas as pd
from sqlalchemy import create_engine
 
KOMISYON_ORANI = 0.025   # anlasmadaki komisyon orani (%2,5)
TOLERANS = 0.05          # kurus yuvarlamasi icin kucuk pay (TL)
 
 
def verileri_oku():
    engine = create_engine("postgresql+psycopg://kobi:kobi_gelistirme@localhost:5432/kobi_finans")
    pos = pd.read_sql("SELECT * FROM pos_transactions", engine)
    banka = pd.read_sql("SELECT * FROM bank_transactions", engine)
    return pos, banka
 
 
def pos_mutabakat(pos, banka, ekstre_bitis=None):
    # ekstre_bitis: banka ekstresinin kapsadigi son gun (verilmezse en son hareket gunu)
    pos = pos.copy()
    banka = banka.copy()
 
    # 1) KOMISYON KONTROLU: her satista kesilen komisyon dogru mu?
    pos["beklenen_komisyon"] = (pos["gross_amount"] * KOMISYON_ORANI).round(2)
    pos["komisyon_farki"] = (pos["commission_amount"] - pos["beklenen_komisyon"]).round(2)
    yanlis_komisyon = pos[pos["komisyon_farki"].abs() > 0.01]
 
    # 2) GUNLUK KONTROL: bankaya yatan POS parasi = o gunun POS net toplami mi?
    pos["gun"] = pd.to_datetime(pos["settlement_date"]).dt.date
    pos_gunluk = pos.groupby("gun")["net_amount"].sum().round(2)
 
    banka["gun"] = pd.to_datetime(banka["transaction_date"]).dt.date
    son_banka_gunu = ekstre_bitis or banka["gun"].max()
    banka_pos = banka[banka["description"].str.contains("POS", case=False, na=False)]
    banka_gunluk = banka_pos.groupby("gun")["amount"].sum().round(2)
 
    gunler = pd.DataFrame({"pos_net_toplam": pos_gunluk, "bankaya_yatan": banka_gunluk}).fillna(0)
    gunler["fark"] = (gunler["bankaya_yatan"] - gunler["pos_net_toplam"]).round(2)
 
    def durum_bul(satir):
        if satir.name > son_banka_gunu:
            return "bekleniyor"      # banka ekstresi o gune henuz gelmedi
        if satir["bankaya_yatan"] == 0:
            return "yatmadi"         # para hic gelmemis
        if abs(satir["fark"]) <= TOLERANS:
            return "tamam"
        return "fark_var"            # eksik ya da fazla yatmis
 
    gunler["durum"] = gunler.apply(durum_bul, axis=1)
    return yanlis_komisyon, gunler
 
 
if __name__ == "__main__":
    pos, banka = verileri_oku()
    yanlis_komisyon, gunler = pos_mutabakat(pos, banka)
    gunler.to_csv("data/pos_mutabakat_sonucu.csv")
 
    print("Komisyonu yanlış kesilen satış sayısı:", len(yanlis_komisyon))
    print(gunler["durum"].value_counts())
    print()
    print("Sorunlu günler:")
    print(gunler[gunler["durum"] != "tamam"])
 