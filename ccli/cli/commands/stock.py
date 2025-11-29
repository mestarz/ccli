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
    watchlist = workspace.securities.get('stock', [])
    if ticker in watchlist:
        click.secho(f"ℹ️ '{ticker}' already exists in your watchlist.", fg="yellow")
        return
    workspace.add_security('stock', ticker)
    click.secho(f"✅ Added '{ticker}' to your stock watchlist.", fg="green")

@stock.command(name="remove")
@click.argument('ticker', shell_complete=complete_watchlist_stock)
@click.pass_obj
def remove(workspace, ticker):
    """Removes a stock from the watchlist."""
    ticker = normalize_stock_code(ticker)
    workspace.remove_security('stock', ticker)
    click.secho(f"✅ Removed '{ticker}' from your stock watchlist.", fg="green")

@stock.command(name="list")
@provider_option
@click.pass_obj
def list_stocks(workspace, provider):
    """Lists all stocks in the watchlist and their quant model values."""
    from ccli.db.cache_manager import get_stock_name
    watchlist = workspace.securities.get('stock', [])
    if not watchlist:
        click.echo("ℹ️ Your stock watchlist is empty.")
        return

    quant_models = [m for m in workspace.config.get('quant_models', []) if m['scene'] in ['stock', 'all']]
    
    market_provider = get_provider(workspace, 'ashare', 'market', provider_override=provider)
    stock_market_data = {}
    for symbol in watchlist:
        try:
            quote_data = market_provider.get_quote(symbol)
            stock_market_data[symbol] = {
                "Name": get_stock_name(workspace.db_path, symbol),
                "Price": quote_data.get("Last Price", "N/A"),
                "Change (%)": quote_data.get("Change (%)", "N/A"),
                "Market Cap": quote_data.get("Market Cap", "N/A"),
            }
        except Exception as e:
            stock_market_data[symbol] = {"Name": get_stock_name(workspace.db_path, symbol), "Price": "Error", "Change (%)": "Error", "Market Cap": "Error"}

    if not quant_models:
        headers = ["Symbol", "Name", "Price", "Change (%)", "Market Cap"]
        rows = [[symbol, stock_market_data.get(symbol, {}).get("Name", ""), stock_market_data.get(symbol, {}).get("Price", "N/A"), stock_market_data.get(symbol, {}).get("Change (%)", "N/A"), stock_market_data.get(symbol, {}).get("Market Cap", "N/A")] for symbol in watchlist]
    else:
        from ccli.core.quant_engine import run_models_for_watchlist
        quant_results = run_models_for_watchlist(market_provider, watchlist, quant_models)
        
        model_names = [m['name'] for m in quant_models]
        headers = ["Symbol", "Name", "Price", "Change (%)", "Market Cap"] + model_names
        rows = []
        for symbol in watchlist:
            market_data = stock_market_data.get(symbol, {})
            quant_vals = [quant_results.get(symbol, {}).get(name, "N/A") for name in model_names]
            rows.append([symbol, market_data.get("Name", ""), market_data.get("Price", "N/A"), market_data.get("Change (%)", "N/A"), market_data.get("Market Cap", "N/A")] + quant_vals)

    click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
