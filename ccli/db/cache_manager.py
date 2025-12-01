import sqlite3
import json
import pandas as pd
from datetime import datetime, timedelta

def get_kline_from_cache(db_path, symbol, provider, interval, limit):
    """
    Retrieves the most recent 'limit' number of cached K-line data points.
    """
    conn = sqlite3.connect(db_path)
    try:
        # Select the most recent 'limit' records for the given combination
        query = """
            SELECT date, open, high, low, close, volume FROM (
                SELECT * FROM kline 
                WHERE symbol = ? AND provider = ? AND interval = ?
                ORDER BY date DESC
                LIMIT ?
            )
            ORDER BY date ASC;
        """
        params = (symbol, provider, interval, limit)
        df = pd.read_sql_query(query, conn, params=params, parse_dates=['date'])
        return df if not df.empty else None
    finally:
        conn.close()

def save_kline_to_cache(db_path, symbol, provider, interval, df):
    """
    Saves a DataFrame of K-line data to the cache.
    Removes all existing data for the same symbol, provider, and interval before appending.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor() # Get a cursor to execute and check rowcount
        # Delete all existing data for the same symbol, provider, and interval
        delete_query = """
            DELETE FROM kline
            WHERE symbol = ? AND provider = ? AND interval = ?
        """
        cursor.execute(delete_query, (symbol, provider, interval))
        
        # Add provider, symbol, and interval columns for storage
        df_to_save = df.copy()
        df_to_save['provider'] = provider
        df_to_save['symbol'] = symbol
        df_to_save['interval'] = interval
        
        df_to_save.to_sql('kline', conn, if_exists='append', index=False)
        conn.commit()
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
    Extracts the base symbol (e.g., BTC from BTC-USDT) before lookup.
    Prioritizes specific IDs for common symbols, then shorter names.
    Returns the ID string if a unique match is found, otherwise None.
    """
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        
        # Extract base symbol from potentially normalized input like BTC-USDT
        base_symbol = symbol.split('-')[0].lower()
        
        # More robust query to handle 'btc' specifically
        if base_symbol == 'btc':
            query = "SELECT id FROM coingecko_coins WHERE symbol = 'btc' ORDER BY CASE WHEN id = 'bitcoin' THEN 0 ELSE 1 END, LENGTH(name) LIMIT 1"
            cursor.execute(query)
        elif base_symbol == 'eth':
            query = "SELECT id FROM coingecko_coins WHERE symbol = 'eth' ORDER BY CASE WHEN id = 'ethereum' THEN 0 ELSE 1 END, LENGTH(name) LIMIT 1"
            cursor.execute(query)
        else:
             query = "SELECT id FROM coingecko_coins WHERE symbol = ? ORDER BY CASE WHEN id = ? THEN 0 ELSE 1 END, LENGTH(name) LIMIT 1"
             cursor.execute(query, (base_symbol, base_symbol))

        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        conn.close()
