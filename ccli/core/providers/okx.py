from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry
import pandas as pd
import requests
import time
from datetime import datetime
from urllib.parse import urljoin

class OkxProvider(ProviderInterface):
    BASE_URL = "https://www.okx.com/"

    def __init__(self, api_key: str = None, secret_key: str = None, passphrase: str = None, flag: str = '0', proxy=None):
        self.api_key = api_key
        self.secret_key = secret_key
        self.passphrase = passphrase
        self.flag = flag
        self.proxies = {"http": proxy, "https": proxy} if proxy else None
        self.session = requests.Session()

    def _ensure_private_api(self):
        if not self.api_key or not self.secret_key or not self.passphrase:
            raise PermissionError("This operation requires API credentials for OKX to be configured.")

    @retry()
    def get_price(self, symbol):
        inst_id = self.normalize_symbol(symbol)
        url = urljoin(self.BASE_URL, "api/v5/market/ticker")
        params = {"instId": inst_id}
        resp = self.session.get(url, params=params, proxies=self.proxies)
        resp.raise_for_status()
        data = resp.json()
        if data['code'] != '0':
            raise ConnectionError(f"OKX API Error: {data['msg']}")
        return {"symbol": data['data'][0]['instId'], "price": float(data['data'][0]['last']), "currency": "USD"}

    @retry()
    def get_quotes(self, symbols: list):
        if not symbols: return {}
        url = urljoin(self.BASE_URL, "api/v5/market/tickers")
        instIds = ",".join(symbols)
        instType = "SWAP" if symbols and "-SWAP" in symbols[0] else "SPOT"
        params = {"instType": instType, "instId": instIds}
        try:
            resp = self.session.get(url, params=params, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            if data['code'] != '0':
                raise ConnectionError(f"OKX API Error (get_tickers): {data['msg']}")
            return {ticker_data['instId']: ticker_data for ticker_data in data['data']}
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Network error fetching OKX tickers: {e}")

    @retry()
    def get_quote(self, symbol):
        inst_id = self.normalize_symbol(symbol)
        url = urljoin(self.BASE_URL, "api/v5/market/ticker")
        params = {"instId": inst_id}
        resp = self.session.get(url, params=params, proxies=self.proxies)
        resp.raise_for_status()
        data = resp.json()
        if data['code'] != '0': raise ConnectionError(f"OKX API Error (get_ticker): {data['msg']}")
        ticker_data = data['data'][0]
        return {"last_price": float(ticker_data['last']), "open_24h": float(ticker_data['open24h']), "high_24h": float(ticker_data['high24h']), "low_24h": float(ticker_data['low24h']), "vol_24h": float(ticker_data['vol24h'])}

    @retry(tries=2)
    def get_historical_data(self, symbol: str, interval: str = "1d", start_date: str = None, end_date: str = None, limit: int = None):
        if limit is None:
            raise ValueError("The 'limit' parameter is required for the OKX provider.")
            
        inst_id = self.normalize_symbol(symbol)
        url = urljoin(self.BASE_URL, "api/v5/market/history-candles")
        interval_map = { '1d': '1D', '4h': '4H', '1h': '1H' }
        okx_interval = interval_map.get(interval.lower(), '1D')

        all_data = []
        current_before_ts = None
        fetch_limit_per_request = 100

        while len(all_data) < limit:
            remaining = limit - len(all_data)
            current_fetch_limit = min(remaining, fetch_limit_per_request)
            
            params = {"instId": inst_id, "bar": okx_interval, "limit": str(current_fetch_limit)}
            if current_before_ts:
                params["before"] = str(current_before_ts)
            
            try:
                time.sleep(0.2)
                resp = self.session.get(url, params=params, proxies=self.proxies)
                resp.raise_for_status()
                data = resp.json()

                if data["code"] != "0":
                    break 

                candles = data.get("data", [])
                if not candles:
                    break

                all_data.extend(candles)
                current_before_ts = int(candles[-1][0]) - 1

            except Exception:
                break
        
        if not all_data: return []

        df = pd.DataFrame(all_data, columns=["ts", "o", "h", "l", "c", "vol", "volCcy", "volCcyQuote", "confirm"])
        df = df.rename(columns={'ts': 'date', 'o': 'open', 'h': 'high', 'l': 'low', 'c': 'close', 'vol': 'volume'})
        df['date'] = pd.to_datetime(pd.to_numeric(df['date']), unit='ms')
        df = df.sort_values(by='date').reset_index(drop=True)
        df.drop_duplicates(subset=['date'], keep='first', inplace=True)
        df['date'] = df['date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        return df[['date', 'open', 'high', 'low', 'close', 'volume']].to_dict('records')

    def get_all_swap_tickers(self):
        url = urljoin(self.BASE_URL, "api/v5/market/tickers")
        params = {"instType": "SWAP"}
        try:
            resp = self.session.get(url, params=params, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            if data['code'] != '0': raise ConnectionError(f"OKX API Error (tickers): {data['msg']}")
            return data['data']
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Network error during SWAP discovery: {e}")

    def normalize_symbol(self, symbol: str) -> str:
        symbol = symbol.strip().upper()
        if symbol.endswith('-SWAP'):
            parts = symbol.split('-')
            if len(parts) == 2: return f"{parts[0]}-USDT-SWAP"
            return symbol
        if '-' not in symbol: return f"{symbol}-USDT"
        return symbol

    # Inapplicable methods
    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")
    def discover_swaps(self, sort_by='vol', order='asc', limit=10): raise NotImplementedError("Discovery is handled by the 'discover' command.")
    def get_account_summary(self): raise NotImplementedError("This provider does not support account summary.")
    def get_positions(self): raise NotImplementedError("This provider does not support positions.")
    def get_orders(self): raise NotImplementedError("This provider does not support orders.")
    def get_corp_info(self, symbol): raise NotImplementedError("OKX does not provide corporate info.")
    def get_financial_info(self, symbol): raise NotImplementedError("OKX does not provide financial info.")
    def get_corp_news(self, symbol): raise NotImplementedError("OKX does not provide news.")
    def query_all_stock(self, day=None): raise NotImplementedError("OKX does not provide a list of all stocks.")
