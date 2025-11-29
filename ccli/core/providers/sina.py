from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry
from bs4 import BeautifulSoup
import requests
import time
import random

class SinaProvider(ProviderInterface):
    """
    Provider for A-Share fundamental and news data using Sina Finance.
    """
    def __init__(self, proxy=None, **kwargs):
        self.proxy = proxy
        self.proxies = {"http": proxy, "https": proxy} if proxy else None

    def _get_content(self, url):
        """Helper to get content from a URL with headers and proxy."""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        }
        time.sleep(random.uniform(0.2, 0.5)) # Be a good citizen
        response = requests.get(url, headers=headers, proxies=self.proxies, timeout=10)
        response.raise_for_status()
        # Sina uses 'gbk' or 'gb18030' encoding
        response.encoding = 'gb18030'
        return BeautifulSoup(response.text, "html.parser")

    @retry()
    def get_corp_info(self, symbol):
        # Sina uses a different symbol format, e.g., sh600000
        code = symbol.replace('.', '')
        url = f"https://vip.stock.finance.sina.com.cn/corp/go.php/vCI_CorpInfo/stockid/{code[2:]}.phtml"
        
        soup = self._get_content(url)
        
        info_dict = {}
        table = soup.find("table", id="comInfo1")

        if not table:
            return {}

        fields = {
            "Company Name": "公司名称：",
            "English Name": "公司英文名称：",
            "Listing Date": "上市日期：",
            "Main Business": "主营业务：",
            "Company Profile": "公司简介：",
        }

        for key, text in fields.items():
            found_td = table.find("td", string=text)
            if found_td and found_td.find_next_sibling("td"):
                info_dict[key] = found_td.find_next_sibling("td").get_text(strip=True)
        
        return info_dict

    # --- Methods to be implemented ---

    def get_financial_info(self, symbol): raise NotImplementedError()
    def get_corp_news(self, symbol): raise NotImplementedError()

    # --- Inapplicable Methods ---

    def get_price(self, symbol): raise NotImplementedError("Sina provider does not support live price data.")
    def get_quote(self, symbol): raise NotImplementedError("Sina provider does not support live quote data.")
    def get_historical_data(self, symbol, period="1y", interval="1d"): raise NotImplementedError("Sina provider does not support historical k-line data.")
    def get_account_summary(self): raise NotImplementedError("Sina is a data provider, not a trading venue.")
    def get_positions(self): raise NotImplementedError("Sina is a data provider, not a trading venue.")
    def get_orders(self): raise NotImplementedError("Sina is a data provider, not a trading venue.")
    def query_all_stock(self, day=None): raise NotImplementedError("Sina provider does not support querying all stocks.")


    

    def discover_swaps(self, sort_by="vol", order="asc", limit=10): raise NotImplementedError("This provider does not support SWAP discovery.")

    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")
