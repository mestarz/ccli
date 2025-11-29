import click
from ccli.core.providers.interface import ProviderInterface
from ccli.core.retry import retry
import baostock as bs
import pandas as pd
from datetime import datetime, timedelta

class BaostockProvider(ProviderInterface):
    """
    Provider for A-Share market data using BaoStock.
    """
    def __init__(self, **kwargs):
        self.trade_dates = []
        self.login()

    def __del__(self):
        self.logout()

    def login(self):
        lg = bs.login()
        if lg.error_code != '0':
            raise ConnectionError(f"BaoStock login failed: {lg.error_msg}")
        # Cache trade dates for the current year
        year = datetime.now().year
        rs = bs.query_trade_dates(start_date=f"{year}-01-01", end_date=f"{year}-12-31")
        if rs.error_code == '0':
            while (rs.error_code == '0') & rs.next():
                row = rs.get_row_data()
                if row[1] == '1': # Check if it's a trading day
                    self.trade_dates.append(row[0])

    def logout(self):
        bs.logout()

    def _get_latest_trade_date(self, date_obj):
        """
        Finds the most recent valid trading day on or before the given date.
        """
        if not self.trade_dates:
            return date_obj.strftime('%Y-%m-%d') # Fallback if trade_dates aren't loaded

        current_date = date_obj
        while True:
            date_str = current_date.strftime('%Y-%m-%d')
            if date_str in self.trade_dates:
                return date_str
            current_date -= timedelta(days=1)


    @retry()
    def get_price(self, symbol):
        # Fetch a few days of historical data and get the latest close
        # Reusing get_historical_data which handles date ranges and conversion
        history_list = self.get_historical_data(symbol, limit=5, interval='d') # Fetch last 5 days
        
        if not history_list:
            return 0.0
        
        # history_list is a list of dicts, find the last one with a valid close price
        for data_row in reversed(history_list):
            if 'close' in data_row and data_row['close'] != '':
                return float(data_row['close'])
        
        return 0.0





    @retry()
    def get_quote(self, symbol):
        # This is a simplified version based on daily data for the last trading day.
        latest_trade_day = self._get_latest_trade_date(datetime.now())
        
        # To get preclose, we need the day before the latest_trade_day
        latest_trade_day_obj = datetime.strptime(latest_trade_day, '%Y-%m-%d')
        previous_day = (latest_trade_day_obj - timedelta(days=1)).strftime('%Y-%m-%d')

        rs = bs.query_history_k_data_plus(
            symbol,
            "date,code,open,high,low,close,preclose,volume,amount,turn,pctChg,isST",
            start_date=previous_day, # Query a range to ensure we get the preclose
            end_date=latest_trade_day,
            frequency="d",
            adjustflag="3" # No adjustment
        )
        if rs.error_code != '0':
            return {}
        
        # Find the data for the latest trade day
        data = None
        while (rs.error_code == '0') & rs.next():
            row = rs.get_row_data()
            if row[0] == latest_trade_day:
                data = row
                break
        
        if data is None:
            return {}
        
        return {
            "Last Price": f"{data[5]} CNY",
            "Change (%)": f"{data[10]}%",
            "Open": data[2],
            "High": data[3],
            "Low": data[4],
            "Prev. Close": data[6],
            "Volume": data[7],
            "Amount": data[8],
        }
    
    def get_historical_data(self, symbol, start_date=None, end_date=None, period="1y", interval="d", limit=300):
        """
        Fetches historical K-line data.
        BaoStock uses start and end dates instead of a period.
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            # If a large limit is requested, fetch a wide range to be safe.
            if limit > 252: # More than a year of trading days
                start_date = (datetime.now() - timedelta(days=3*365)).strftime('%Y-%m-%d')
            else:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

        bs_freq_map = {'d': 'd', '1d': 'd', 'w': 'w', '1w': 'w', 'm': 'm', '1m': 'm', '5m': '5', '15m': '15', '30m': '30', '1h': '60', '4h': '60'}
        frequency = bs_freq_map.get(interval.lower(), 'd')

        rs = bs.query_history_k_data_plus(
            symbol, "date,open,high,low,close,volume",
            start_date=start_date, end_date=end_date,
            frequency=frequency, adjustflag="2"
        )
        if rs.error_code != '0':
            raise ConnectionError(f"BaoStock API error: {rs.error_msg}")

        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        
        if not data_list:
            return []

        df = pd.DataFrame(data_list, columns=rs.fields)
        # Trim to the requested limit if necessary
        if limit and len(df) > limit:
            df = df.tail(limit)

        return df.to_dict('records')

    # --- Inapplicable Methods ---

    def get_account_summary(self): raise NotImplementedError("BaoStock is a market data provider.")
    def get_positions(self): raise NotImplementedError("BaoStock is a market data provider.")
    def get_orders(self): raise NotImplementedError("BaoStock is a market data provider.")
    def get_corp_info(self, symbol): raise NotImplementedError("BaoStock does not provide fundamental data.")
    def get_financial_info(self, symbol): raise NotImplementedError("BaoStock does not provide fundamental data.")
    def get_corp_news(self, symbol): raise NotImplementedError("BaoStock does not provide news.")

    @retry()
    def query_all_stock(self, day=None):
        if day is None:
            day = self._get_latest_trade_date(datetime.now())

        rs = bs.query_all_stock(day=day)
        if rs.error_code != '0':
            raise ConnectionError(f"BaoStock API error for query_all_stock: {rs.error_msg}")
        
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
            
        df = pd.DataFrame(data_list, columns=rs.fields)
        return df.to_dict('records')

    def discover_swaps(self, sort_by="vol", order="asc", limit=10): raise NotImplementedError("This provider does not support SWAP discovery.")

    def get_market_caps(self, coin_ids: list): raise NotImplementedError("This provider does not support market cap data.")
