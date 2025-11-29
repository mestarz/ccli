import click
from tabulate import tabulate
import pandas as pd
from ccli.workspace.manager import Workspace
from ccli.core.providers.factory import get_provider
from ccli.cli.utils import complete_watchlist_crypto, normalize_crypto_symbol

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

@crypto.command()
@click.argument('symbol', shell_complete=complete_watchlist_crypto)
@provider_option
@click.pass_obj
def price(workspace, symbol, provider):
    """Gets the latest price for a cryptocurrency."""
    try:
        provider_instance = get_provider(workspace, 'crypto', 'market', provider_override=provider)
        price_val = provider_instance.get_price(symbol)
        click.echo(f"{symbol}  |  {price_val:.2f} USD")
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
        click.echo(tabulate(list(quote_data.items()), headers=["Field", "Value"], tablefmt="grid"))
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
        history_data = provider_instance.get_historical_data(symbol)
        if not history_data:
            click.echo(f"ℹ️ No historical data found for '{symbol}'.")
            return
        click.echo(tabulate(history_data, headers="keys", tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error fetching history for {symbol}: {e}", fg="red")

@crypto.command(name="add")
@click.argument('symbol')
@click.pass_obj
def add(workspace, symbol):
    """Adds a cryptocurrency to the watchlist."""
    symbol = normalize_crypto_symbol(symbol)
    workspace.add_security('crypto', symbol)
    click.secho(f"✅ Added '{symbol}' to your crypto watchlist.", fg="green")

@crypto.command(name="remove")
@click.argument('symbol', shell_complete=complete_watchlist_crypto)
@click.pass_obj
def remove(workspace, symbol):
    """Removes a cryptocurrency from the watchlist."""
    workspace.remove_security('crypto', symbol)
    click.secho(f"✅ Removed '{symbol}' from your crypto watchlist.", fg="green")

@crypto.command(name="list")
@provider_option
@click.pass_obj
def list_cryptos(workspace, provider):
    """Lists all cryptocurrencies in the watchlist and their quant model values."""
    from ccli.cli.utils import format_price
    watchlist = workspace.securities.get('crypto', [])
    if not watchlist:
        click.echo("ℹ️ Your crypto watchlist is empty.")
        return

    quant_models = [m for m in workspace.config.get('quant_models', []) if m['scene'] in ['crypto', 'all']]
    market_provider = get_provider(workspace, 'crypto', 'market', provider_override=provider)
    
    try:
        quotes_data = market_provider.get_quotes(watchlist)
    except Exception as e:
        click.secho(f"❌ Error fetching batch market data: {e}", fg="red")
        return

    processed_data = {}
    for symbol in watchlist:
        quote = quotes_data.get(symbol)
        if not quote:
            processed_data[symbol] = {"Price": "N/A", "Change (1d %)": "N/A", "Change (4h %)": "N/A"}
            continue

        last_price = float(quote['last'])
        open_24h = float(quote['open24h'])
        change_1d = ((last_price - open_24h) / open_24h) * 100 if open_24h != 0 else 0
        
        change_4h = 0.0
        try:
            hist_result = market_provider.get_historical_data(symbol, interval="4h")
            if hist_result and len(hist_result) > 1:
                price_4h_ago = float(hist_result[-2]['close'])
                change_4h = ((last_price - price_4h_ago) / price_4h_ago) * 100 if price_4h_ago != 0 else 0
        except Exception:
            change_4h = 0.0
        
        processed_data[symbol] = {
            "Price": format_price(last_price),
            "Change (1d %)": f"{change_1d:+.2f}%",
            "Change (4h %)": f"{change_4h:+.2f}%"
        }

    if not quant_models:
        headers = ["Symbol", "Price", "Change (1d %)", "Change (4h %)"]
        rows = [[s, d.get("Price", "N/A"), d.get("Change (1d %)", "N/A"), d.get("Change (4h %)", "N/A")] for s, d in processed_data.items()]
    else:
        from ccli.core.quant_engine import run_models_for_watchlist
        quant_results = run_models_for_watchlist(market_provider, watchlist, quant_models)
        
        model_names = [m['name'] for m in quant_models]
        headers = ["Symbol", "Price", "Change (1d %)", "Change (4h %)"] + model_names
        rows = []
        for symbol in watchlist:
            market_data = processed_data.get(symbol, {})
            quant_vals = [quant_results.get(symbol, {}).get(name, "N/A") for name in model_names]
            rows.append([
                symbol,
                market_data.get("Price", "N/A"),
                market_data.get("Change (1d %)", "N/A"),
                market_data.get("Change (4h %)", "N/A"),
            ] + quant_vals)

    click.echo(tabulate(rows, headers=headers, tablefmt="grid"))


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

def parse_human_readable_value(value_str: str) -> float:
    """Converts a string like '50M' or '1B' to a float."""
    if not isinstance(value_str, str):
        return float(value_str)
    
    multipliers = {
        'K': 1_000,
        'M': 1_000_000,
        'B': 1_000_000_000,
    }
    value_str = value_str.upper()
    for suffix, multiplier in multipliers.items():
        if value_str.endswith(suffix):
            return float(value_str[:-1]) * multiplier
    return float(value_str)


@crypto.command(name="screen")
@click.option('--mktcap-max', default='50M', help="Maximum market cap (e.g., '50M' for 50 million).")
@click.option('--vol-min', default='1M', help="Minimum 24h trading volume (e.g., '1M' for 1 million).")
@click.option('--limit', default=10, type=int, help="Number of results to return.")
@click.pass_context
def screen(ctx, mktcap_max, vol_min, limit):
    """Screens for SWAP instruments based on market cap and volume."""
    # If no options are provided by the user, show help.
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

        # 1. & 2. Fetch data from OKX and CoinGecko
        okx_provider = get_provider(ctx.obj, 'crypto', 'market', provider_override='okx')
        all_tickers = okx_provider.get_all_swap_tickers()
        click.echo(f"DEBUG: Fetched {len(all_tickers)} OKX SWAP tickers.")
        
        cg_provider = get_provider(ctx.obj, 'crypto', 'fundamentals', provider_override='coingecko')
        
        ticker_info = []
        base_currencies = {t.get('instId').split('-')[0] for t in all_tickers if t.get('instId') and '-SWAP' in t.get('instId')}
        click.echo(f"DEBUG: Extracted {len(base_currencies)} unique base currencies from OKX tickers.")
        
        symbol_to_cg_id = {sym: get_coingecko_id_from_symbol(ctx.obj.db_path, sym) for sym in base_currencies}
        cg_ids_to_fetch = [cg_id for cg_id in symbol_to_cg_id.values() if cg_id is not None]
        click.echo(f"DEBUG: Found {len(cg_ids_to_fetch)} CoinGecko IDs from cache.")
        
        market_caps = cg_provider.get_market_caps(cg_ids_to_fetch)
        click.echo(f"DEBUG: Fetched market caps for {len(market_caps)} coins from CoinGecko.")

        # 3. Combine and Filter
        for ticker in all_tickers:
            symbol = ticker.get('instId')
            # Ensure it's a SWAP ticker as base_currencies was built only from SWAPs
            if '-SWAP' not in symbol: continue 

            base = symbol.split('-')[0]
            cg_id = symbol_to_cg_id.get(base)
            
            # Debug: Check why some symbols might not have a cg_id
            if not cg_id:
                # click.echo(f"DEBUG: Skipping {symbol} (Base: {base}) - No CoinGecko ID found in cache.")
                continue

            market_cap = market_caps.get(cg_id, 0)
            volume_24h = float(ticker.get('volCcy24h', 0))
            last_price = float(ticker.get('last', 0))

            if symbol == "FLOKI-USDT-SWAP":
                click.echo(f"DEBUG: FLOKI raw last price string from OKX: {ticker.get('last')}")
                click.echo(f"DEBUG: FLOKI last_price as float: {last_price}")

            passes_filter = (market_cap > 0 and market_cap <= mktcap_max_val and volume_24h >= vol_min_val)
            # click.echo(f"DEBUG: {symbol} (Base: {base}, CG_ID: {cg_id}) - MC: {market_cap:.2f}, Vol: {volume_24h:.2f}, Filter: {passes_filter}")

            if passes_filter:
                ticker_info.append({
                    'symbol': symbol,
                    'last_price': last_price,
                    'market_cap': market_cap,
                    'volume_24h': volume_24h
                })
        
        click.echo(f"DEBUG: {len(ticker_info)} tickers passed initial filter criteria.")
        
        # 4. Sort by volume (liquidity) descending
        sorted_tickers = sorted(ticker_info, key=lambda x: x['volume_24h'], reverse=True)
        
        # 5. De-duplicate and limit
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

from ccli.cli.utils import format_price # Ensure format_price is imported
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
_all_ = ['discover', 'refresh_ids', 'list_cryptos', 'remove', 'add', 'history', 'quote', 'price', 'provider_option', 'crypto']
# Path: ccli/cli/commands/crypto.py
# Compare this snippet from ccli/cli/commands/crypto.py:
#         
#         if not results_to_display:
#             click.echo("ℹ️ No SWAP instruments found. Try running 'crypto refresh-ids' first.")
#             return
#             
#         display_data = [{"Symbol": item['symbol'], "Last Price": f"{item['last_price']:.4f} USD", "Market Cap": f"{item['market_cap']/1_000_000_000:.2f}B USD"} for item in results_to_display]
#         
#         click.echo(tabulate(display_data, headers="keys", tablefmt="grid"))
# 
#     except Exception as e:
#         click.secho(f"❌ Error during discovery: {e}", fg="red")
