import sqlite3
import json
import pandas as pd
from datetime import datetime, timedelta

def get_kline_from_cache(db_path, symbol, provider, start_date, end_date):
    """
    Retrieves cached K-line data for a given symbol and date range.
    Returns a pandas DataFrame if data is found, otherwise None.
    """
    conn = sqlite3.connect(db_path)
    try:
        query = """
            SELECT date, open, high, low, close, volume 
            FROM kline 
            WHERE symbol = ? AND provider = ? AND date BETWEEN ? AND ?
            ORDER BY date
        """
        df = pd.read_sql_query(query, conn, params=(symbol, provider, start_date, end_date))
        return df if not df.empty else None
    finally:
        conn.close()

def save_kline_to_cache(db_path, symbol, provider, df):
    """
    Saves a DataFrame of K-line data to the cache.
    """
    conn = sqlite3.connect(db_path)
    try:
        # Add provider and symbol columns for storage
        df_to_save = df.copy()
        df_to_save['provider'] = provider
        df_to_save['symbol'] = symbol
        df_to_save.to_sql('kline', conn, if_exists='append', index=False)
    finally:
        conn.close()


def get_kv_from_cache(db_path, key, max_age_seconds=300):
    """
    Retrieves a value from the key-value cache if it's not stale.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        query = "SELECT value, cached_at FROM kv_cache WHERE cache_key = ?"
        cursor.execute(query, (key,))
        result = cursor.fetchone()
        
        if result:
            value_json, cached_at_str = result
            cached_at = datetime.fromisoformat(cached_at_str)
            if datetime.now() - cached_at < timedelta(seconds=max_age_seconds):
                return json.loads(value_json)
        return None
    finally:
        conn.close()


def save_kv_to_cache(db_path, key, value):
    """
    Saves a key-value pair to the cache, storing the value as a JSON string.
    """
    conn = sqlite3.connect(db_path)
    try:
        value_json = json.dumps(value)
        query = "INSERT OR REPLACE INTO kv_cache (cache_key, value, cached_at) VALUES (?, ?, ?)"
        conn.execute(query, (key, value_json, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()

def save_stock_codes(db_path, codes_df):
    """
    Saves a DataFrame of stock codes to the cache, replacing existing data.
    """
    conn = sqlite3.connect(db_path)
    try:
        # Clear existing data first
        conn.execute("DELETE FROM stock_codes")
        
        # Keep only 'code' and 'code_name', and rename 'code_name' to 'name' for the DB
        df_to_save = codes_df[['code', 'code_name']].copy()
        df_to_save.rename(columns={'code_name': 'name'}, inplace=True)
        
        df_to_save.to_sql('stock_codes', conn, if_exists='append', index=False)
        conn.commit()
    finally:
        conn.close()

def is_stock_code_valid(db_path, code):
    """
    Checks if a stock code is valid by checking against the cached list.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        query = "SELECT 1 FROM stock_codes WHERE code = ? LIMIT 1"
        cursor.execute(query, (code,))
        return cursor.fetchone() is not None
    finally:
        conn.close()

def get_stock_name(db_path, code):
    """
    Retrieves the name of a stock from the cached list.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        query = "SELECT name FROM stock_codes WHERE code = ? LIMIT 1"
        cursor.execute(query, (code,))
        result = cursor.fetchone()
        return result[0] if result else ""
    finally:
        conn.close()

def save_coin_list(db_path, coin_list):
    """
    Saves the entire CoinGecko coin list to the cache.
    """
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("DELETE FROM coingecko_coins")
        df = pd.DataFrame(coin_list)
        df.to_sql('coingecko_coins', conn, if_exists='append', index=False)
        conn.commit()
    finally:
        conn.close()

def get_coingecko_id_from_symbol(db_path, symbol):
    """
    Finds a CoinGecko ID for a given symbol (case-insensitive).
    Returns the ID string if a unique match is found, otherwise None.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        # This is a simple lookup. A real implementation might need to handle
        # multiple coins with the same symbol (e.g., 'CAT').
        query = "SELECT id FROM coingecko_coins WHERE symbol = ? LIMIT 1"
        cursor.execute(query, (symbol.lower(),))
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        conn.close()
