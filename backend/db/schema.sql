-- Tabloları sıfırdan kurar. Tekrar çalıştırılırsa eskileri silip yeniden oluşturur.
DROP TABLE IF EXISTS bank_transactions;
DROP TABLE IF EXISTS pos_transactions;
DROP TABLE IF EXISTS ledger_entries;

-- Banka hareketleri
CREATE TABLE bank_transactions (
    id SERIAL PRIMARY KEY,
    bank_name TEXT NOT NULL,
    reference_no TEXT UNIQUE NOT NULL,
    transaction_date TIMESTAMP NOT NULL,
    description TEXT,
    counterparty TEXT,
    amount NUMERIC(14, 2) NOT NULL,
    balance NUMERIC(14, 2)
);

-- POS satışları
CREATE TABLE pos_transactions (
    id SERIAL PRIMARY KEY,
    terminal_id TEXT NOT NULL,
    reference_no TEXT UNIQUE NOT NULL,
    transaction_date TIMESTAMP NOT NULL,
    settlement_date DATE NOT NULL,
    gross_amount NUMERIC(14, 2) NOT NULL,
    commission_amount NUMERIC(14, 2) NOT NULL,
    net_amount NUMERIC(14, 2) NOT NULL
);

-- Şirket defteri
CREATE TABLE ledger_entries (
    id SERIAL PRIMARY KEY,
    entry_date DATE NOT NULL,
    document_no TEXT NOT NULL,
    description TEXT,
    category TEXT,
    account TEXT,
    amount NUMERIC(14, 2) NOT NULL
);