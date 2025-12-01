import click
from tabulate import tabulate
from datetime import datetime, timedelta
import pandas as pd
from ccli.workspace.manager import Workspace
from ccli.core.providers.factory import get_provider
from ccli.cli.utils import normalize_stock_code, complete_watchlist_stock

@click.group()
@click.pass_context
def stock(ctx):
    """Manages and queries stock information."""
    try:
        ctx.obj = Workspace()
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg="red")
        ctx.exit()

# Reusable provider option
provider_option = click.option('--provider', required=False, default=None, help='Specify a non-default data provider to use.')

@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@provider_option
@click.pass_obj
def price(workspace, ticker, provider):
    """Gets the latest price for a stock."""
    ticker = normalize_stock_code(ticker)
    try:
        provider_instance = get_provider(workspace, 'ashare', 'market', provider_override=provider)
        price_val = provider_instance.get_price(ticker)
        click.echo(f"{ticker}  |  {price_val:.2f} CNY")
    except Exception as e:
        click.secho(f"❌ Error fetching price for {ticker}: {e}", fg="red")


@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@provider_option
@click.pass_obj
def quote(workspace, ticker, provider):
    """Gets a detailed quote for a stock."""
    ticker = normalize_stock_code(ticker)
    try:
        provider_instance = get_provider(workspace, 'ashare', 'market', provider_override=provider)
        quote_data = provider_instance.get_quote(ticker)
        click.echo(tabulate(list(quote_data.items()), headers=["Field", "Value"], tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching quote for {ticker}: {e}", fg="red")

@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@click.option('--start', default=None, help='Start date in YYYY-MM-DD format.')
@click.option('--end', default=None, help='End date in YYYY-MM-DD format.')
@provider_option
@click.pass_obj
def history(workspace, ticker, start, end, provider):
    """Gets historical K-line data for a stock, using cache."""
    ticker = normalize_stock_code(ticker)
    from ccli.db.cache_manager import get_kline_from_cache, save_kline_to_cache
    
    if end is None:
        end = datetime.now().strftime('%Y-%m-%d')
    if start is None:
        start = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    provider_name_to_use = provider if provider else workspace.config.get('data_sources', {}).get('ashare', {}).get('market', {}).get('default')

    try:
        cached_data = get_kline_from_cache(workspace.db_path, ticker, provider_name_to_use, start, end)
        if cached_data is not None and not cached_data.empty:
            click.secho(f"✅ Displaying cached history for {ticker} from {provider_name_to_use}.", fg="green")
            click.echo(tabulate(cached_data, headers="keys", tablefmt="grid"))
            return

        click.echo(f"ℹ️ No cache found. Fetching live data for {ticker} from {provider_name_to_use}...")
        provider_instance = get_provider(workspace, 'ashare', 'market', provider_override=provider)
        history_data_list = provider_instance.get_historical_data(ticker, start_date=start, end_date=end)
        
        if not history_data_list:
            click.echo(f"ℹ️ No historical data found for '{ticker}'.")
            return
        
        history_df = pd.DataFrame(history_data_list)
        save_kline_to_cache(workspace.db_path, ticker, provider_name_to_use, history_df)
        click.secho(f"✅ Cached new data.", fg="green")
        click.echo(tabulate(history_df, headers="keys", tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching history for {ticker}: {e}", fg="red")

@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@provider_option
@click.pass_obj
def info(workspace, ticker, provider):
    """Gets corporate information for a stock."""
    ticker = normalize_stock_code(ticker)
    try:
        provider_instance = get_provider(workspace, 'ashare', 'fundamentals', provider_override=provider)
        info_data = provider_instance.get_corp_info(ticker)
        click.echo(tabulate(list(info_data.items()), headers=["Field", "Value"], tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching info for {ticker}: {e}", fg="red")

@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@provider_option
@click.pass_obj
def financials(workspace, ticker, provider):
    """Gets financial statements for a stock."""
    ticker = normalize_stock_code(ticker)
    try:
        provider_instance = get_provider(workspace, 'ashare', 'fundamentals', provider_override=provider)
        fin_data = provider_instance.get_financial_info(ticker)
        click.echo(tabulate(fin_data, headers="keys", tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching financials for {ticker}: {e}", fg="red")

@stock.command()
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@provider_option
@click.pass_obj
def news(workspace, ticker, provider):
    """Gets latest news for a stock."""
    ticker = normalize_stock_code(ticker)
    try:
        provider_instance = get_provider(workspace, 'ashare', 'news', provider_override=provider)
        news_data = provider_instance.get_corp_news(ticker)
        for item in news_data:
            click.secho(f"📰 {item['title']}", fg="yellow")
            click.echo(f"   Source: {item['source']} | Date: {item['date']}")
            click.echo(f"   Summary: {item['summary']}")
            click.echo("-" * 20)
    except Exception as e:
        click.secho(f"❌ Error fetching news for {ticker}: {e}", fg="red")

@stock.command(name="refresh-codes")
@provider_option
@click.pass_obj
def refresh_codes(workspace, provider):
    """Refreshes and caches the list of all stock codes."""
    from ccli.db.cache_manager import save_stock_codes
    import pandas as pd

    try:
        click.echo(f"ℹ️ Refreshing stock codes list...")
        provider_instance = get_provider(workspace, 'ashare', 'market', provider_override=provider)
        codes_list = provider_instance.query_all_stock()
        
        if not codes_list:
            click.secho("❌ Error: Provider did not return any stock codes.", fg="red")
            return
        
        codes_df = pd.DataFrame(codes_list)
        if 'tradeStatus' in codes_df.columns:
             codes_df = codes_df[codes_df['tradeStatus'] == '1']

        save_stock_codes(workspace.db_path, codes_df)
        click.secho(f"✅ Successfully refreshed and cached {len(codes_df)} stock codes.", fg="green")

    except Exception as e:
        click.secho(f"❌ Error refreshing stock codes: {e}", fg="red")


@stock.command(name="add")
@click.argument('ticker')
@click.pass_obj
def add(workspace, ticker):
    """Adds a stock to the watchlist (validates code first)."""
    ticker = normalize_stock_code(ticker)
    from ccli.db.cache_manager import is_stock_code_valid
    if not is_stock_code_valid(workspace.db_path, ticker):
        click.secho(f"❌ Error: Stock code '{ticker}' is not valid. Try running 'ccli stock refresh-codes' first.", fg="red")
        return
    if ticker in workspace.securities.stock_watchlist:
        click.secho(f"ℹ️ '{ticker}' already exists in your watchlist.", fg="yellow")
        return
    workspace.securities.stock_watchlist.add(ticker)
    workspace.save_securities()
    click.secho(f"✅ Added '{ticker}' to your stock watchlist.", fg="green")


@stock.command(name="remove")
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@click.pass_obj
def remove(workspace, ticker):
    """Removes a stock from the watchlist."""
    ticker = normalize_stock_code(ticker)
    if ticker in workspace.securities.stock_watchlist:
        workspace.securities.stock_watchlist.remove(ticker)
        workspace.save_securities()
        click.secho(f"✅ Removed '{ticker}' from your stock watchlist.", fg="green")
    else:
        click.secho(f"ℹ️ '{ticker}' is not in your stock watchlist.", fg="yellow")

@stock.command(name="list")
@click.option('--no-quant', is_flag=True, help="Do not display quant model columns.")
@provider_option
@click.pass_obj
def list_stocks(workspace, provider, no_quant):
    """Lists all stocks in the watchlist and their quant model values, sorted by market cap."""
    from ccli.db.cache_manager import get_stock_name, get_kline_from_cache, save_kline_to_cache
    from ccli.core.technical_analysis import calculate_rsi
    from ccli.cli.utils import format_price # Assuming format_price is also in utils

    watchlist = list(workspace.securities.stock_watchlist)
    if not watchlist:
        click.echo("ℹ️ Your stock watchlist is empty.")
        return

    quant_models = [m for m in workspace.config.get('quant_models', []) if m['scene'] in ['stock', 'all']]
    market_provider = get_provider(workspace, 'ashare', 'market', provider_override=provider)
    provider_name_to_use = provider if provider else workspace.config.get('data_sources', {}).get('ashare', {}).get('market', {}).get('default')

    display_items = []
    
    # Define date range for fetching historical data for RSI
    end_date_for_rsi = datetime.now() - timedelta(days=1)
    start_date_for_rsi = end_date_for_rsi - timedelta(days=30) # Fetch ~30 days for 14-day RSI
    
    with click.progressbar(watchlist, label='Fetching data...') as bar:
        for symbol in bar:
            try:
                # 1. Fetch real-time quote data
                quote_data = market_provider.get_quote(symbol)
                
                # Extract numeric market cap for sorting
                market_cap_str = quote_data.get("Market Cap", "N/A")
                numeric_market_cap = -1 # Default to -1 for sorting if N/A or Error
                if isinstance(market_cap_str, str) and market_cap_str != "N/A":
                    # Assuming format like "123.45B CNY"
                    value = float(market_cap_str[:-5]) # Remove " CNY" and suffix
                    suffix = market_cap_str[-4]
                    if suffix == 'B':
                        numeric_market_cap = value * 1_000_000_000
                    elif suffix == 'M':
                        numeric_market_cap = value * 1_000_000
                    elif suffix == 'K':
                        numeric_market_cap = value * 1_000
                    else:
                        numeric_market_cap = float(market_cap_str.replace(" CNY", "").replace(",", "")) # Direct number

                # 2. Fetch historical data for RSI, using cache
                klines = None
                # Try cache first
                cached_klines_df = get_kline_from_cache(workspace.db_path, symbol, provider_name_to_use, "1d", start_date_for_rsi.strftime('%Y-%m-%d'), end_date_for_rsi.strftime('%Y-%m-%d'))
                if cached_klines_df is not None and not cached_klines_df.empty:
                    klines = cached_klines_df.to_dict('records')

                if not klines: # If cache miss
                    klines = market_provider.get_historical_data(symbol, start_date=start_date_for_rsi.strftime('%Y-%m-%d'), end_date=end_date_for_rsi.strftime('%Y-%m-%d'))
                    if klines:
                        save_kline_to_cache(workspace.db_path, symbol, provider_name_to_use, "1d", pd.DataFrame(klines))

                # 3. Calculate RSI
                rsi_value = calculate_rsi(klines)
                formatted_rsi = f"{rsi_value:.2f}" if rsi_value is not None else "N/A"
                    
                display_items.append({
                    "Symbol": symbol,
                    "Name": get_stock_name(workspace.db_path, symbol),
                    "Price": quote_data.get("Last Price", "N/A"), # Keep original formatted string for display
                    "Change (%)": quote_data.get("Change (%)", "N/A"),
                    "Market Cap Raw": numeric_market_cap, # For sorting
                    "Market Cap": market_cap_str, # For display
                    "RSI(14)": formatted_rsi,
                })
                    
            except Exception: # Catch all exceptions for specific symbol
                display_items.append({
                    "Symbol": symbol,
                    "Name": get_stock_name(workspace.db_path, symbol),
                    "Price": "Error",
                    "Change (%)": "Error",
                    "Market Cap Raw": -1,
                    "Market Cap": "Error",
                    "RSI(14)": "Error",
                })

    # Sort items by Market Cap (descending), then by Symbol (ascending) for determinism
    sorted_items = sorted(display_items, key=lambda x: (x["Market Cap Raw"], x["Symbol"]), reverse=True)

    # Prepare headers and rows for tabulate
    base_headers = ["Symbol", "Name", "Price", "Change (%)", "Market Cap", "RSI(14)"]
    model_names = [m['name'] for m in quant_models] if not no_quant else []
    headers = base_headers + model_names

    rows = []
    for item in sorted_items:
        row = [
            item["Symbol"],
            item["Name"],
            item["Price"],
            item["Change (%)"],
            item["Market Cap"],
            item["RSI(14)"],
        ]
        if not no_quant:
            # Placeholder for actual quant model calculation
            quant_vals = ["N/A"] * len(model_names) 
            row.extend(quant_vals)
        rows.append(row)

    click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
