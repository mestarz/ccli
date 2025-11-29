from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry
from pycoingecko import CoinGeckoAPI

class CoingeckoProvider(ProviderInterface):
    """
    Provider for supplemental crypto data like market caps, using CoinGecko.
    """
    def __init__(self, proxy=None, **kwargs):
        # The pycoingecko library does not directly support the 'proxies' dict format.
        # It expects proxy to be set via environment variables `HTTP_PROXY` and `HTTPS_PROXY`.
        # We will rely on that standard mechanism for now.
        self.cg = CoinGeckoAPI()

    @retry()
    def get_market_caps(self, coin_ids: list):
        """
        Gets market caps for a list of coinGecko coin IDs.
        Returns a dictionary mapping coin_id to market_cap.
        """
        if not coin_ids:
            return {}
        
        # CoinGecko's /coins/markets endpoint can take multiple IDs
        market_data = self.cg.get_coins_markets(
            ids=coin_ids,
            vs_currency='usd'
        )
        
        market_caps = {
            item['id']: item.get('market_cap', 0)
            for item in market_data
        }
        return market_caps

    @retry()
    def get_coins_list(self):
        """
        Gets the full list of all supported coins from CoinGecko.
        """
        return self.cg.get_coins_list()

    # --- Other Methods (Not Applicable) ---
    def get_price(self, symbol): raise NotImplementedError()
    def get_quote(self, symbol): raise NotImplementedError()
    def get_historical_data(self, symbol, **kwargs): raise NotImplementedError()
    def get_account_summary(self): raise NotImplementedError()
    def get_positions(self): raise NotImplementedError()
    def get_orders(self): raise NotImplementedError()
    def get_corp_info(self, symbol): raise NotImplementedError()
    def get_financial_info(self, symbol): raise NotImplementedError()
    def get_corp_news(self, symbol): raise NotImplementedError()
    def query_all_stock(self, day=None): raise NotImplementedError()
    def discover_swaps(self, **kwargs): raise NotImplementedError()
