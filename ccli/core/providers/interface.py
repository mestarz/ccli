# This file will define the provider interface.
from abc import ABC, abstractmethod

class ProviderInterface(ABC):
    
    # --- Account Methods ---
    @abstractmethod
    def get_account_summary(self):
        pass

    @abstractmethod
    def get_positions(self):
        pass

    @abstractmethod
    def get_orders(self):
        pass

    # --- Market Data Methods ---
    @abstractmethod
    def get_price(self, symbol):
        pass
    
    @abstractmethod
    def get_quote(self, symbol):
        pass

    @abstractmethod
    def get_historical_data(self, symbol: str, interval: str = "1d", start_date: str = None, end_date: str = None, limit: int = None):
        pass

    # --- Fundamental & News Methods ---
    @abstractmethod
    def get_corp_info(self, symbol):
        pass

    @abstractmethod
    def get_financial_info(self, symbol):
        pass

    @abstractmethod
    def get_corp_news(self, symbol):
        pass

    @abstractmethod
    def query_all_stock(self, day=None):
        pass

    @abstractmethod
    def discover_swaps(self, sort_by='vol', order='asc', limit=10):
        pass

    @abstractmethod
    def get_market_caps(self, coin_ids: list):
        pass
