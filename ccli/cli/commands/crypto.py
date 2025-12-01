import click
from tabulate import tabulate
import pandas as pd
from ccli.workspace.manager import Workspace
from ccli.core.providers.factory import get_provider
from ccli.cli.utils import complete_watchlist_crypto, normalize_crypto_symbol, parse_human_readable_value, format_price
from ccli.db.cache_manager import get_coingecko_id_from_symbol, save_coin_list, get_kline_from_cache, save_kline_to_cache
from ccli.core.technical_analysis import calculate_rsi
from ccli.cli.utils import format_price
from datetime import datetime, timedelta

# Helper function for pre-caching
def _precache_history(workspace: Workspace, symbol: str):
    """Fetches and caches the last 500 candles for 1d and 4h intervals."""
    click.echo(f"ℹ️ Pre-caching historical data for '{symbol}'...")
    market_provider = get_provider(workspace, 'crypto', 'market')
    provider_name = workspace.config.get('data_sources', {}).get('crypto', {}).get('market', {}).get('default')

    # Fetch and cache 1d data
    try:
        click.echo(f"  -> Fetching 500 '1d' candles for {symbol}...")
        klines_1d = market_provider.get_historical_data(symbol=symbol, interval='1d', limit=500)
        if klines_1d:
            save_kline_to_cache(workspace.db_path, symbol, provider_name, '1d', pd.DataFrame(klines_1d))
            click.secho(f"  ✅ Cached {len(klines_1d)} '1d' candles.", fg="green")
        else:
            click.secho(f"  ⚠️ Could not fetch '1d' data.", fg="yellow")
    except Exception as e:
        click.secho(f"  ❌ Error fetching '1d' data: {e}", fg="red")

    # Fetch and cache 4h data
    try:
        click.echo(f"  -> Fetching 500 '4h' candles for {symbol}...")
        klines_4h = market_provider.get_historical_data(symbol=symbol, interval='4h', limit=500)
        if klines_4h:
            save_kline_to_cache(workspace.db_path, symbol, provider_name, '4h', pd.DataFrame(klines_4h))
            click.secho(f"  ✅ Cached {len(klines_4h)} '4h' candles.", fg="green")
        else:
            click.secho(f"  ⚠️ Could not fetch '4h' data.", fg="yellow")
    except Exception as e:
        click.secho(f"  ❌ Error fetching '4h' data: {e}", fg="red")


@click.group()
@click.pass_context
def crypto(ctx):
    """Manages and queries cryptocurrency information."""
    try:
        ctx.obj = Workspace()
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg="red")
        ctx.exit()

# Reusable provider option
provider_option = click.option('--provider', required=False, default=None, help='Specify a non-default data provider to use.')

@crypto.command(name="add")
@click.argument('symbols', nargs=-1, required=True)
@click.pass_obj
def add_crypto(workspace: Workspace, symbols: tuple):
    """Adds cryptocurrencies to your watchlist and pre-caches their historical data."""
    provider = get_provider(workspace, 'crypto', 'market')

    for symbol_input in symbols:
        try:
            normalized_symbol = provider.normalize_symbol(symbol_input)
            
            if normalized_symbol in workspace.securities.crypto_watchlist:
                click.secho(f"ℹ️ '{normalized_symbol}' is already in your crypto watchlist. Re-caching history.", fg="yellow")
            else:
                workspace.securities.crypto_watchlist.add(normalized_symbol)
                workspace.save_securities()
                click.secho(f"✅ Added '{normalized_symbol}' to your crypto watchlist.", fg="green")
            
            # Pre-cache history for the newly added symbol
            _precache_history(workspace, normalized_symbol)

        except Exception as e:
            click.secho(f"❌ Failed to add '{symbol_input}': {e}", fg="red")


@crypto.command(name="remove")
@click.argument('symbols', nargs=-1, required=True)
@click.pass_obj
def remove_crypto(workspace: Workspace, symbols: tuple):
    """Removes one or more cryptocurrencies from your watchlist."""
    provider = get_provider(workspace, 'crypto', 'market') # Get provider for normalization
    
    for symbol_input in symbols:
        try:
            normalized_symbol = provider.normalize_symbol(symbol_input) # Normalize for removal
            
            if normalized_symbol in workspace.securities.crypto_watchlist:
                workspace.securities.crypto_watchlist.remove(normalized_symbol)
                workspace.save_securities()
                click.secho(f"✅ Successfully removed '{normalized_symbol}' from your crypto watchlist.", fg="green")
            else:
                click.secho(f"ℹ️ '{normalized_symbol}' is not in your crypto watchlist.", fg="yellow")
        except Exception as e:
            click.secho(f"❌ Failed to remove '{symbol_input}': {e}", fg="red")

@crypto.command(name="list")
@provider_option
@click.pass_obj
def list_cryptos(workspace: Workspace, provider: str):
    """Lists cryptocurrencies in your watchlist with prices and cached RSI."""
    watchlist = list(workspace.securities.crypto_watchlist)
    if not watchlist:
        click.secho("ℹ️ Your crypto watchlist is empty. Use 'ccli crypto add' to add cryptocurrencies.", fg="yellow")
        return

    market_provider = get_provider(workspace, 'crypto', 'market', provider_override=provider)
    provider_name_to_use = provider if provider else workspace.config.get('data_sources', {}).get('crypto', {}).get('market', {}).get('default')

    # --- Fetch Market Caps for Sorting ---
    market_caps = {}
    try:
        cg_provider = get_provider(workspace, 'crypto', 'fundamentals', provider_override='coingecko')
        watchlist_cg_ids = {sym: get_coingecko_id_from_symbol(workspace.db_path, sym) for sym in watchlist}
        cg_ids_to_fetch = [cg_id for cg_id in watchlist_cg_ids.values() if cg_id]
        if cg_ids_to_fetch:
            market_caps_data = cg_provider.get_market_caps(cg_ids_to_fetch)
            cg_id_to_sym = {v: k for k, v in watchlist_cg_ids.items()}
            for cg_id, mkt_cap in market_caps_data.items():
                if cg_id in cg_id_to_sym:
                    market_caps[cg_id_to_sym[cg_id]] = mkt_cap
    except Exception:
        pass 

    # --- Fetch Live Quotes ---
    try:
        all_quotes = market_provider.get_quotes(watchlist)
    except Exception as e:
        click.secho(f"❌ Error fetching live market data: {e}", fg="red")
        all_quotes = {}

    display_items = []
    
    with click.progressbar(watchlist, label='Calculating indicators from cache...') as bar:
        for symbol in bar:
            item = {"Symbol": symbol, "Price": "N/A", "1d Change": "N/A", "1d RSI(14)": "N/A", "4h RSI(14)": "N/A", "Market Cap Raw": market_caps.get(symbol, -1)}
            
            # Get live quote data
            quote = all_quotes.get(symbol)
            if quote:
                last_price = float(quote.get('last', 0.0))
                open_24h = float(quote.get('open24h', 0.0))
                item["Price"] = format_price(last_price)
                if open_24h != 0:
                    item["1d Change"] = f"{((last_price - open_24h) / open_24h) * 100:+.2f}%"

            # --- 1d RSI from cache ---
            klines_1d_df = get_kline_from_cache(workspace.db_path, symbol, provider_name_to_use, "1d", limit=100)
            if klines_1d_df is not None:
                rsi_1d_value = calculate_rsi(klines_1d_df.to_dict('records'))
                item["1d RSI(14)"] = f"{rsi_1d_value:.2f}" if rsi_1d_value is not None else "N/A"
            
            # --- 4h RSI from cache ---
            klines_4h_df = get_kline_from_cache(workspace.db_path, symbol, provider_name_to_use, "4h", limit=100)
            if klines_4h_df is not None:
                klines_4h = klines_4h_df.to_dict('records')
                rsi_4h_value = calculate_rsi(klines_4h)
                item["4h RSI(14)"] = f"{rsi_4h_value:.2f}" if rsi_4h_value is not None else "N/A"
                
                # Calculate real-time 4h change
                if quote and 'last' in quote and klines_4h:
                    now = datetime.now()
                    target_time = now - timedelta(hours=4)
                    price_4h_ago = None
                    for candle in reversed(klines_4h):
                        candle_time = candle['date'] # This is already a datetime object
                        if candle_time <= target_time:
                            price_4h_ago = float(candle['open'])
                            break
                    
                    if price_4h_ago is not None and price_4h_ago != 0:
                        current_price = float(quote['last'])
                        change_4h = ((current_price - price_4h_ago) / price_4h_ago) * 100
                        item["4h Change"] = f"{change_4h:+.2f}%"
            
            display_items.append(item)
    
    sorted_items = sorted(display_items, key=lambda x: (x["Market Cap Raw"], x["Symbol"]), reverse=True)
    
    headers = ["Symbol", "Price", "1d Change", "1d RSI(14)", "4h Change", "4h RSI(14)"]
    rows = []
    for item in sorted_items:
        row = [
            item.get("Symbol", "N/A"),
            item.get("Price", "N/A"),
            item.get("1d Change", "N/A"),
            item.get("1d RSI(14)", "N/A"),
            item.get("4h Change", "N/A"),
            item.get("4h RSI(14)", "N/A"),
        ]
        rows.append(row)

    click.echo(tabulate(rows, headers=headers, tablefmt="grid"))


@crypto.command()
@click.argument('symbol', shell_complete=complete_watchlist_crypto)
@provider_option
@click.pass_obj
def price(workspace, symbol, provider):
    """Gets the latest price for a cryptocurrency."""
    try:
        provider_instance = get_provider(workspace, 'crypto', 'market', provider_override=provider)
        price_data = provider_instance.get_price(symbol)
        click.echo(f"{price_data['symbol']}  |  {format_price(price_data['price'])}")
    except Exception as e:
        click.secho(f"❌ Error fetching price for {symbol}: {e}", fg="red")

@crypto.command()
@click.argument('symbol', shell_complete=complete_watchlist_crypto)
@provider_option
@click.pass_obj
def quote(workspace, symbol, provider):
    """Gets a detailed quote for a cryptocurrency."""
    try:
        provider_instance = get_provider(workspace, 'crypto', 'market', provider_override=provider)
        quote_data = provider_instance.get_quote(symbol)
        
        formatted_quote_data = {}
        for key, value in quote_data.items():
            if key in ['last', 'bid_price', 'ask_price', 'high_24h', 'low_24h'] and isinstance(value, (int, float)):
                formatted_quote_data[key] = format_price(value)
            elif key.endswith('_percent') and isinstance(value, (int, float)):
                formatted_quote_data[key] = f"{value:.2f}%"
            elif key in ['vol_24h'] and isinstance(value, (int, float)): # Volume might also need formatting
                 formatted_quote_data[key] = f"{value:,.2f}"
            else:
                formatted_quote_data[key] = value

        click.echo(tabulate(list(formatted_quote_data.items()), headers=["Field", "Value"], tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching quote for {symbol}: {e}", fg="red")

@crypto.command()
@click.argument('symbol', shell_complete=complete_watchlist_crypto)
@provider_option
@click.pass_obj
def history(workspace, symbol, provider):
    """Gets historical K-line data for a cryptocurrency."""
    try:
        provider_instance = get_provider(workspace, 'crypto', 'market', provider_override=provider)
        # The new get_historical_data requires a limit. Defaulting to 100 for this command.
        history_data = provider_instance.get_historical_data(symbol, limit=100)
        if not history_data:
            click.echo(f"ℹ️ No historical data found for '{symbol}'.")
            return
        
        # Manually format data before tabulate
        formatted_history = []
        for item in history_data:
            formatted_item = item.copy()
            for key in ['open', 'high', 'low', 'close']:
                if key in formatted_item and isinstance(formatted_item[key], (int, float)):
                    formatted_item[key] = format_price(formatted_item[key])
            if 'datetime' in formatted_item and isinstance(formatted_item['datetime'], pd.Timestamp):
                 formatted_item['datetime'] = formatted_item['datetime'].strftime('%Y-%m-%d %H:%M:%S')
            formatted_history.append(formatted_item)

        click.echo(tabulate(formatted_history, headers="keys", tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching history for {symbol}: {e}", fg="red")


@crypto.command(name="refresh-ids")
@click.pass_obj
def refresh_ids(workspace):
    """Refreshes and caches the list of all coin IDs from CoinGecko."""
    from ccli.db.cache_manager import save_coin_list
    try:
        click.echo("ℹ️ Refreshing coin ID list from CoinGecko...")
        provider = get_provider(workspace, 'crypto', 'fundamentals')
        coin_list = provider.get_coins_list()
        save_coin_list(workspace.db_path, coin_list)
        click.secho(f"✅ Successfully refreshed and cached {len(coin_list)} coin IDs.", fg="green")
    except Exception as e:
        click.secho(f"❌ Error refreshing coin IDs: {e}", fg="red")

@crypto.command(name="screen")
@click.option('--mktcap-max', default='50M', help="Maximum market cap (e.g., '50M' for 50 million).")
@click.option('--vol-min', default='1M', help="Minimum 24h trading volume (e.g., '1M' for 1 million).")
@click.option('--limit', default=10, type=int, help="Number of results to return.")
@click.pass_context
def screen(ctx, mktcap_max, vol_min, limit):
    """Screens for SWAP instruments based on market cap and volume."""
    if (ctx.get_parameter_source('mktcap_max') == click.core.ParameterSource.DEFAULT and
        ctx.get_parameter_source('vol_min') == click.core.ParameterSource.DEFAULT and
        ctx.get_parameter_source('limit') == click.core.ParameterSource.DEFAULT):
        click.echo(ctx.get_help())
        ctx.exit()

    from ccli.db.cache_manager import get_coingecko_id_from_symbol
    try:
        click.echo("ℹ️ Screening SWAP instruments (Data: OKX, CoinGecko)...")
        
        mktcap_max_val = parse_human_readable_value(mktcap_max)
        vol_min_val = parse_human_readable_value(vol_min)

        okx_provider = get_provider(ctx.obj, 'crypto', 'market', provider_override='okx')
        all_tickers = okx_provider.get_all_swap_tickers()
        
        cg_provider = get_provider(ctx.obj, 'crypto', 'fundamentals', provider_override='coingecko')
        
        ticker_info = []
        base_currencies = {t.get('instId').split('-')[0] for t in all_tickers if t.get('instId') and '-SWAP' in t.get('instId')}
        
        symbol_to_cg_id = {sym: get_coingecko_id_from_symbol(ctx.obj.db_path, sym) for sym in base_currencies}
        cg_ids_to_fetch = [cg_id for cg_id in symbol_to_cg_id.values() if cg_id is not None]
        
        market_caps = cg_provider.get_market_caps(cg_ids_to_fetch)

        for ticker in all_tickers:
            symbol = ticker.get('instId')
            if '-SWAP' not in symbol: continue 

            base = symbol.split('-')[0]
            cg_id = symbol_to_cg_id.get(base)
            
            if not cg_id: continue

            market_cap = market_caps.get(cg_id, 0)
            volume_24h = float(ticker.get('volCcy24h', 0))
            last_price = float(ticker.get('last', 0))

            if (market_cap > 0 and market_cap <= mktcap_max_val and volume_24h >= vol_min_val):
                ticker_info.append({
                    'symbol': symbol,
                    'last_price': last_price,
                    'market_cap': market_cap,
                    'volume_24h': volume_24h
                })
        
        sorted_tickers = sorted(ticker_info, key=lambda x: x['volume_24h'], reverse=True)
        
        results_to_display = []
        seen_bases = set()
        for ticker in sorted_tickers:
            if len(results_to_display) >= limit: break
            base_currency = ticker['symbol'].split('-')[0]
            if base_currency not in seen_bases:
                results_to_display.append(ticker)
                seen_bases.add(base_currency)

        if not results_to_display:
            click.echo("ℹ️ No SWAP instruments found matching the criteria. Try adjusting filters or running 'crypto refresh-ids'.")
            return

        display_data = [{
            "Symbol": item['symbol'],
            "Last Price": format_price(item['last_price']),
            "Market Cap": f"{item['market_cap']/1_000_000:.2f}M USD",
            "Volume (24h)": f"{item['volume_24h']/1_000_000:.2f}M USD"
        } for item in results_to_display]
        
        click.echo(tabulate(display_data, headers="keys", tablefmt="grid"))

    except Exception as e:
        click.secho(f"❌ Error during screen: {e}", fg="red")