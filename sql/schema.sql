CREATE TABLE fact_nav (
    amfi_code INTEGER,
    nav REAL,
    date DATE
);

CREATE TABLE fact_transactions (
    investor_id INTEGER,
    transaction_type TEXT,
    amount REAL,
    transaction_date DATE
);

CREATE TABLE fact_performance (
    amfi_code INTEGER,
    return_1y REAL,
    return_3y REAL,
    return_5y REAL
);
