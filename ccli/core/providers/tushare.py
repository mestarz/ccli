from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry

class TushareProvider(ProviderInterface):
    """
    Mock provider for A-Share market data using Tushare.
    """
    def __init__(self, token, **kwargs):
        self.token = token
        # In a real implementation, you would initialize the tushare client here.
        # import tushare as ts
        # self.pro = ts.pro_api(self.token)

    @retry()
    def get_price(self, symbol):
        # Tushare might return a slightly different price
        return 999.99

    @retry()
    def get_quote(self, symbol):
        price = self.get_price(symbol)
        return {
            "Last Price": f"{price:.2f} CNY",
            "Source": "Tushare Mock",
        }
    
    @retry()
    def get_historical_data(self, symbol, period="1y", interval="1d"):
        return [{"date": "2025-11-26", "open": 990, "high": 1000, "low": 980, "close": 999.99, "volume": 50000}]

    # --- Inapplicable Methods ---
    def get_account_summary(self): raise NotImplementedError()
    def get_positions(self): raise NotImplementedError()
    def get_orders(self): raise NotImplementedError()
    def get_corp_info(self, symbol): raise NotImplementedError()
    def get_financial_info(self, symbol): raise NotImplementedError()
    def get_corp_news(self, symbol): raise NotImplementedError()

    def query_all_stock(self, day=None):
        raise NotImplementedError("This provider does not support querying all stocks.")

    def discover_swaps(self, sort_by="vol", order="asc", limit=10): raise NotImplementedError("This provider does not support SWAP discovery.")

    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")
