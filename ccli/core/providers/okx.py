from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry
import okx.Account
import okx.Trade
import okx.PublicData
import okx.MarketData
import pandas as pd
import requests # Added for direct API calls
import time # Added for rate limiting
from datetime import datetime # Added for timestamp conversion

class OkxProvider(ProviderInterface):
    """
    Real provider for OKX, using the official python-okx SDK.
    Handles both public (market data) and private (account data) API calls.
    """
    def __init__(self, api_key=None, secret_key=None, passphrase=None, proxy=None, flag='1', **kwargs): # Default to '1' (demo) for safety if not in config
        # 'flag' can be "0" for live, "1" for demo.
        is_demo = flag 
        
        self.proxy = proxy
        self.proxies = {"http": proxy, "https": proxy} if proxy else None
        
        self.api_key = api_key
        self.has_credentials = all([api_key, secret_key, passphrase])

        # Get proxy string for OKX SDK
        sdk_proxy = proxy.split('//')[1] if proxy and '//' in proxy else proxy

        # Public APIs can be used without credentials
        self.marketAPI = okx.MarketData.MarketAPI(flag=is_demo, debug=False, proxy=sdk_proxy)
        self.publicAPI = okx.PublicData.PublicAPI(flag=is_demo, debug=False, proxy=sdk_proxy)
        
        # Private APIs require credentials
        self.accountAPI = None
        self.tradeAPI = None
        if self.has_credentials:
            self.accountAPI = okx.Account.AccountAPI(api_key, secret_key, passphrase, False, is_demo, debug=False, proxy=sdk_proxy)
            self.tradeAPI = okx.Trade.TradeAPI(api_key, secret_key, passphrase, False, is_demo, debug=False, proxy=sdk_proxy)

    def _ensure_private_api(self):
        """Checks if credentials are available before making a private API call."""
        if not self.has_credentials:
            raise PermissionError("This operation requires API credentials for OKX to be configured.")

    @retry()
    def get_price(self, symbol):
        """Gets the latest traded price for a symbol."""
        result = self.marketAPI.get_ticker(instId=symbol)
        if result['code'] != '0':
            raise ConnectionError(f"OKX API Error: {result['msg']}")
        return float(result['data'][0]['last'])

    @retry()
    def get_quotes(self, symbols: list):
        """Gets raw ticker data for a list of symbols in a single batch request."""
        if not symbols:
            return {}

        BASE_URL = "https://www.okx.com/api/v5/market/tickers"
        instIds = ",".join(symbols)
        # We can query multiple instrument types here, but for now we assume a single type is passed in a batch
        instType = "SWAP" if "-SWAP" in symbols[0] else "SPOT"
        params = {"instType": instType, "instId": instIds}
        
        try:
            resp = requests.get(BASE_URL, params=params, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()

            if data['code'] != '0':
                raise ConnectionError(f"OKX API Error (get_tickers): {data['msg']}")
            
            return {ticker_data['instId']: ticker_data for ticker_data in data['data']}

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Network error fetching OKX tickers: {e}")

    @retry()
    def get_quote(self, symbol):
        """Gets a detailed quote for a single symbol."""
        result = self.marketAPI.get_ticker(instId=symbol)
        if result['code'] != '0':
            raise ConnectionError(f"OKX API Error (get_ticker): {result['msg']}")
        
        ticker_data = result['data'][0]
        last_price = float(ticker_data['last'])
        open_24h = float(ticker_data['open24h'])
        change_1d = ((last_price - open_24h) / open_24h) * 100 if open_24h != 0 else 0

        # 4h change calculation is now done in the command layer
        return {
            "last_price": last_price,
            "change_1d_pct": change_1d,
            "open_24h": float(ticker_data['open24h']),
            "high_24h": float(ticker_data['high24h']),
            "low_24h": float(ticker_data['low24h']),
        }

    @retry()
    def get_historical_data(self, symbol, period="1y", interval="1d", limit=300):
        """Gets historical K-line data, handling pagination to fetch more than 100 candles."""
        BASE_URL = "https://www.okx.com/api/v5/market/history-candles"
        
        okx_bar_map = {'d': '1D', 'w': '1W', 'm': '1M', 'h': '1H', '4h': '4H'}
        bar = okx_bar_map.get(interval.lower(), '1D')
        
        all_data = []
        after = ""
        
        while len(all_data) < limit:
            params = {"instId": symbol, "bar": bar, "limit": "100"}
            if after:
                params["after"] = after

            try:
                time.sleep(0.2) # Rate limit
                resp = requests.get(BASE_URL, params=params, proxies=self.proxies)
                resp.raise_for_status()
                data = resp.json()

                if data["code"] != "0":
                    raise ConnectionError(f"OKX API Error: {data['msg']}")

                candles = data["data"]
                if not candles:
                    break # No more data to fetch

                all_data.extend(candles)
                after = candles[-1][0] # Timestamp of the last candle for the next request

            except requests.exceptions.RequestException as e:
                raise ConnectionError(f"Network error fetching OKX historical data: {e}")

        if not all_data:
            return []

        df = pd.DataFrame(all_data, columns=["ts", "o", "h", "l", "c", "vol", "volCcy", "volCcyQuote", "confirm"])
        df = df.rename(columns={'ts': 'date', 'o': 'open', 'h': 'high', 'l': 'low', 'c': 'close'})
        df['date'] = pd.to_datetime(pd.to_numeric(df['date']), unit='ms', errors='coerce')
        
        df = df.iloc[::-1].reset_index(drop=True)
        # Trim to the exact limit required
        df = df.tail(limit)

        return df.to_dict('records')

    @retry()
    def get_account_summary(self):
        self._ensure_private_api()
        result = self.accountAPI.get_account_balance()
        if result['code'] != '0':
            raise ConnectionError(f"OKX API Error: {result['msg']}")
        
        data = result['data'][0]
        return {
            "Total Equity (USD)": data['totalEq'],
            "Unrealized P/L": data['unrealPnl'],
            "Margin Ratio": data.get('mgnRatio', 'N/A'),
        }

    @retry()
    def get_positions(self):
        self._ensure_private_api()
        result = self.accountAPI.get_positions()
        if result['code'] != '0':
            raise ConnectionError(f"OKX API Error: {result['msg']}")
        
        positions = []
        for pos in result['data']:
            positions.append({
                "Symbol": pos['instId'],
                "Quantity": pos['pos'],
                "Avg Cost": pos['avgPx'],
                "Unrealized P/L": pos['upl'],
                "Leverage": pos['lever'],
            })
        return positions

    @retry()
    def get_orders(self):
        self._ensure_private_api()
        # Get open orders for all instrument types
        result = self.tradeAPI.get_order_list()
        if result['code'] != '0':
            raise ConnectionError(f"OKX API Error: {result['msg']}")
            
        orders = []
        for o in result['data']:
            orders.append({
                "Symbol": o['instId'],
                "Side": o['side'],
                "Quantity": o['sz'],
                "Price": o['px'],
                "Type": o['ordType'],
                "Submit Time": pd.to_datetime(o['cTime'], unit='ms'),
            })
        return orders

    # --- Inapplicable Methods ---
    def get_corp_info(self, symbol): raise NotImplementedError("OKX does not provide corporate info.")
    def get_financial_info(self, symbol): raise NotImplementedError("OKX does not provide financial info.")
    def get_corp_news(self, symbol): raise NotImplementedError("OKX does not provide news.")
    def query_all_stock(self, day=None): raise NotImplementedError("OKX does not provide a list of all stocks.")

    @retry()
    def get_all_swap_tickers(self):
        """Gets all SWAP instruments and their ticker data."""
        BASE_URL = "https://www.okx.com/api/v5/market/tickers"
        params = {"instType": "SWAP"}
        
        try:
            resp = requests.get(BASE_URL, params=params, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()

            if data['code'] != '0':
                raise ConnectionError(f"OKX API Error (tickers): {data['msg']}")
            
            return data['data'] # Return the list of ticker dicts

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Network error during SWAP discovery: {e}")

    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")

    def discover_swaps(self, sort_by='vol', order='asc', limit=10):
        # This is now implemented at the command level, combining multiple providers.
        raise NotImplementedError("Discovery is handled by the 'discover' command, not directly by the provider.")
