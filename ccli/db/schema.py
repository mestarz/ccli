# This file will define the database schema.
DB_SCHEMA = """
-- A table for caching historical K-line data
CREATE TABLE IF NOT EXISTS kline (
    symbol      TEXT NOT NULL,
    provider    TEXT NOT NULL,
    interval    TEXT NOT NULL,
    date        TEXT NOT NULL,
    open        REAL NOT NULL,
    high        REAL NOT NULL,
    low         REAL NOT NULL,
    close       REAL NOT NULL,
    volume      INTEGER NOT NULL,
    cached_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (symbol, provider, interval, date)
);

CREATE INDEX IF NOT EXISTS idx_kline_symbol_provider ON kline (symbol, provider);

-- A generic key-value cache for other data types like quotes, info, news, etc.
-- The value will be stored as a JSON string.
CREATE TABLE IF NOT EXISTS kv_cache (
    cache_key   TEXT PRIMARY KEY, -- e.g., "quote:600519.SH:baostock"
    value       TEXT NOT NULL,
    cached_at   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- A table for caching all available stock codes for validation
CREATE TABLE IF NOT EXISTS stock_codes (
    code        TEXT PRIMARY KEY,
    name        TEXT
);

-- A table for caching the entire coingecko coin list for id lookups
CREATE TABLE IF NOT EXISTS coingecko_coins (
    id          TEXT PRIMARY KEY,
    symbol      TEXT NOT NULL,
    name        TEXT NOT NULL
);
"""
