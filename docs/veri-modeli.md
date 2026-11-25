# Veri Modeli (ilk taslak)

Tutarlar ondalıklı sayı (NUMERIC) olarak tutulur, float değil.
Çünkü float 0.1 + 0.2 = 0.30000000000000004 gibi küçük hatalar yapar; parada kabul edilemez.

## bank_transactions (Banka hareketleri)
| Sütun | Açıklama | Neden |
|---|---|---|
| id | Veritabanının verdiği numara | Her satırı kesin ayırmak için |
| bank_name | Banka adı | Birden fazla banka eklenince ayırmak için |
| reference_no | Bankanın işlem numarası | Aynı ekstre iki kez yüklenirse çift kaydı önlemek için |
| transaction_date | İşlem tarihi ve saati | Defterle tarih karşılaştırması için |
| description | Bankanın yazdığı açıklama | POS ve fatura eşleştirmesinde ipucu |
| counterparty | Karşı taraf (kime/kimden) | Kimle işlem yapıldığını görmek için |
| amount | Tutar (+ giriş, − çıkış) | Asıl karşılaştırılan değer |
| balance | İşlem sonrası bakiye | Nakit akışı modülünde başlangıç bakiyesi |

## pos_transactions (POS satışları)
| Sütun | Açıklama | Neden |
|---|---|---|
| id | Veritabanının verdiği numara | Her satırı kesin ayırmak için |
| terminal_id | POS cihazının numarası | Hangi cihazdan satış yapıldığı |
| reference_no | Provizyon / işlem numarası | Çift kaydı önlemek için |
| transaction_date | Satışın yapıldığı an | Defterdeki satış kaydıyla eşleşir |
| settlement_date | Paranın hesaba geçeceği gün | Bankadaki girişle eşleşir (genelde 1-2 gün sonra) |
| gross_amount | Müşterinin ödediği tutar | Örn. 1.000 TL |
| commission_amount | Bankanın kestiği komisyon | Örn. 25 TL |
| net_amount | Hesaba geçen tutar | Örn. 975 TL (brüt − komisyon) |

## ledger_entries (Şirket defteri)
| Sütun | Açıklama | Neden |
|---|---|---|
| id | Veritabanının verdiği numara | Her satırı kesin ayırmak için |
| entry_date | Kaydın tarihi | Bankayla tarih karşılaştırması için |
| document_no | Fatura / belge numarası | Kaydın kaynağını bulmak için |
| description | Muhasebecinin yazdığı açıklama | İnsan okuması ve eşleştirme ipucu |
| category | satış, kira, maaş, fatura... | Nakit akışı modülünde gider türlerini ayırmak için |
| account | banka / kasa / pos | Hangi hesapla ilgili olduğu |
| amount | Tutar (+ giriş, − çıkış) | Asıl karşılaştırılan değer |

## Sonra eklenecek
- reconciliation_matches: Hangi kayıt hangisiyle eşleşti
- discrepancies: Eşleşmeyen kayıtlar ve nedeni
- scheduled_payments: Kira, maaş gibi planlı ödemeler