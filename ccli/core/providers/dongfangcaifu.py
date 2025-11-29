from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry

class DongfangcaifuProvider(ProviderInterface):
    """
    Mock provider for DongfangCaifu (东方财富).
    """
    def __init__(self, username, password, **kwargs):
        self.username = username
        self.password = password
        # In a real scenario, login would happen here.

    @retry()
    def get_price(self, symbol):
        """Returns a mock price for a given stock symbol."""
        # Simulate different prices for different stocks
        if "600519" in symbol:
            return 1750.50
        elif "00700" in symbol:
            return 380.00
        else:
            return 100.00

    @retry()
    def get_quote(self, symbol):
        """Returns a mock quote for a given stock symbol."""
        price = self.get_price(symbol)
        return {
            "Last Price": f"{price:.2f} CNY",
            "Change": f"+{price * 0.01:.2f}",
            "Change (%)": "+1.00%",
            "Open": f"{price * 0.99:.2f}",
            "High": f"{price * 1.02:.2f}",
            "Low": f"{price * 0.98:.2f}",
            "Volume": "1.2M"
        }
    
    @retry()
    def get_historical_data(self, symbol, period="1y", interval="1d"):
        """Returns mock historical data."""
        # In a real implementation, this would return a pandas DataFrame
        return [
            {"date": "2023-11-20", "open": 1700, "high": 1750, "low": 1690, "close": 1750, "volume": 10000},
            {"date": "2023-11-21", "open": 1750, "high": 1780, "low": 1740, "close": 1770, "volume": 12000},
        ]

    # --- Methods to satisfy ProviderInterface ---
    
    def get_account_summary(self):
        """Returns a mock account summary."""
        return {
            "Net Liquidation": "100,000.00 CNY",
            "Total Cash": "25,000.00 CNY",
            "Unrealized P/L": "+5,000.00 CNY",
            "Realized P/L": "+1,200.00 CNY"
        }

    def get_positions(self):
        """Returns mock positions."""
        return [
            {
                "Symbol": "600519",
                "Quantity": 100,
                "Avg Cost": 1500.00,
                "Last Price": 1750.50,
                "P/L": "+25,050.00",
                "P/L (%)": "+16.70%"
            }
        ]

    def get_orders(self):
        """Returns mock orders."""
        return [] # No open orders for this mock

    # --- Fundamental & News Methods ---

    def get_corp_info(self, symbol):
        raise NotImplementedError("This provider does not support fetching corporate info.")

    def get_financial_info(self, symbol):
        raise NotImplementedError("This provider does not support fetching financial info.")

    def get_corp_news(self, symbol):
        raise NotImplementedError("This provider does not support fetching corporate news.")

    def query_all_stock(self, day=None):
        raise NotImplementedError("This provider does not support querying all stocks.")

    def discover_swaps(self, sort_by="vol", order="asc", limit=10): raise NotImplementedError("This provider does not support SWAP discovery.")

    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")
