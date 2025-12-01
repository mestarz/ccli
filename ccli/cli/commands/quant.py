import click
from tabulate import tabulate
import pandas as pd
from ccli.workspace.manager import Workspace
from ccli.core.providers.factory import get_provider
from ccli.core.factors import calculate_continuation_factors

@click.group()
@click.pass_context
def quant(ctx):
    """Manages quantitative analysis and models."""
    try:
        ctx.obj = Workspace()
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg="red")
        ctx.exit()

@quant.command(name="factors")
@click.argument('symbol')
@click.pass_obj
def factors(workspace, symbol):
    """Calculates and displays trend continuation factors (c1, c2)."""
    
    # Auto-detect security type
    is_stock = '.' in symbol or symbol.isdigit()
    security_type = 'ashare' if is_stock else 'crypto'
    
    if is_stock:
        from ccli.cli.utils import normalize_stock_code
        symbol = normalize_stock_code(symbol)
    else:
        from ccli.cli.utils import normalize_crypto_symbol
        symbol = normalize_crypto_symbol(symbol)
        
    click.echo(f"Calculating factors for {symbol}...")

    try:
        provider = get_provider(workspace, security_type, 'market')
        
        # Calculate 1d factors (all providers should support this)
        hist_1d = provider.get_historical_data(symbol, interval="1d", limit=400)
        if not hist_1d:
            click.secho("❌ Error: Could not fetch 1d historical data.", fg="red")
            return
        df_1d = pd.DataFrame(hist_1d)
        factors_1d = calculate_continuation_factors(df_1d)
        
        rows = [
            ["c1 (1d): Continuation Prob.", f"{factors_1d['c1']} %"],
            ["c2 (1d): Trending Prob.", f"{factors_1d['c2']} %"],
        ]

        # Calculate 4h factors only for crypto
        if security_type == 'crypto':
            hist_4h = provider.get_historical_data(symbol, interval="4h", limit=400)
            if hist_4h:
                df_4h = pd.DataFrame(hist_4h)
                factors_4h = calculate_continuation_factors(df_4h)
                rows.extend([
                    ["c1 (4h): Continuation Prob.", f"{factors_4h['c1']} %"],
                    ["c2 (4h): Trending Prob.", f"{factors_4h['c2']} %"],
                ])
        
        # Display results
        headers = ["Factor", "Value"]
        click.echo(tabulate(rows, headers=headers, tablefmt="grid"))

    except Exception as e:
        click.secho(f"❌ Error during factor calculation: {e}", fg="red")


@quant.command(name="history-factor")
@click.argument('factor_name')
@click.argument('symbol')
@click.option('--interval', type=click.Choice(['1d', '4h']), default='1d', help='The K-line interval to use.')
@click.option('--periods', type=int, default=20, help='The number of past periods to calculate for.')
@click.pass_obj
def history_factor(workspace, factor_name, symbol, interval, periods):
    """Calculates the historical trend of a given factor (c1 or c2)."""
    
    if factor_name not in ['c1', 'c2']:
        click.secho("❌ Error: Invalid factor name. Must be 'c1' or 'c2'.", fg="red")
        return

    # Auto-detect security type
    is_stock = '.' in symbol or symbol.isdigit()
    security_type = 'ashare' if is_stock else 'crypto'
    
    if is_stock:
        from ccli.cli.utils import normalize_stock_code
        symbol = normalize_stock_code(symbol)
    else:
        from ccli.cli.utils import normalize_crypto_symbol
        symbol = normalize_crypto_symbol(symbol)
        
    click.echo(f"Calculating historical '{factor_name}' for {symbol} over the last {periods} periods ({interval} interval)...")

    try:
        provider = get_provider(workspace, security_type, 'market')
        
        # We need 400 candles for calculation + N past periods
        num_candles_to_fetch = 400 + periods
        
        hist_data = provider.get_historical_data(symbol, interval=interval, limit=num_candles_to_fetch)

        if not hist_data or len(hist_data) < num_candles_to_fetch:
            click.secho(f"❌ Error: Could not fetch sufficient historical data (need at least {num_candles_to_fetch}, got {len(hist_data)}).", fg="red")
            return
            
        df = pd.DataFrame(hist_data)
        
        # Calculate historical factor values
        from ccli.core.factors import calculate_historical_factor
        factor_history = calculate_historical_factor(df, factor_name, calc_window=400, periods=periods)
        
        # Display results
        click.echo(tabulate(factor_history, headers="keys", tablefmt="grid"))

    except Exception as e:
        click.secho(f"❌ Error during historical factor calculation: {e}", fg="red")


@quant.command(name="list")
@click.pass_obj
def list_models(workspace):
    """Lists all available built-in factors and custom-configured models."""
    # 1. List Custom Models
    models = workspace.config.get('quant_models', [])
    click.echo("Custom Models:")
    if not models:
        click.echo("ℹ️ No custom quant models configured. Use 'ccli quant add' to create one.")
    else:
        headers = ["Name", "Type", "Scene", "Parameters"]
        rows = [
            [
                m['name'], 
                m['type'], 
                m['scene'], 
                ", ".join(f"{k}={v}" for k, v in m['params'].items())
            ] for m in models
        ]
        click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
    
    click.echo("") # Spacer

    # 2. List Built-in Factors
    built_in_factors = [
        {'Name': 'c1', 'Description': 'Continuation Probability: The probability that the next candle will have the same direction as the previous one.'},
        {'Name': 'c2', 'Description': 'Trending Probability: Given the last two candles had the same direction, the probability the next one continues.'}
    ]
    click.echo("Built-in Factors (use with 'quant factors' or 'quant history-factor'):")
    click.echo(tabulate(built_in_factors, headers="keys", tablefmt="grid"))

@quant.command(name="add", context_settings=dict(
    ignore_unknown_options=True,
    allow_extra_args=True,
))
@click.argument('model_type')
@click.argument('name')
@click.option('--scene', type=click.Choice(['stock', 'crypto', 'all']), default='all', help='The scene to apply the model to.')
@click.pass_context
def add_model(ctx, model_type, name, scene):
    """Adds a new quant model.
    
    Example:
    ccli quant add ma_crossover my_ma --fast-period 10 --slow-period 30
    """
    workspace = ctx.obj
    
    # Check for name collision
    if workspace.get_quant_model(name):
        click.secho(f"❌ Error: Model name '{name}' already exists.", fg="red")
        ctx.exit()

    # Parse extra arguments as parameters
    params = {}
    i = 0
    args = ctx.args
    while i < len(args):
        arg = args[i]
        if arg.startswith('--'):
            key = arg[2:].replace('-', '_')
            if i + 1 < len(args) and not args[i+1].startswith('--'):
                params[key] = args[i+1]
                i += 2
            else:
                params[key] = True # It's a flag
                i += 1
        else:
            i += 1
            
    workspace.add_quant_model(name, model_type, scene, params)
    click.secho(f"✅ Successfully added quant model '{name}' to '{scene}' scene.", fg="green")


@quant.command(name="remove")
@click.argument('name')
@click.pass_obj
def remove_model(workspace, name):
    """Removes a configured quant model."""
    if not workspace.get_quant_model(name):
        click.secho(f"ℹ️ Quant model '{name}' not found.", fg="yellow")
        return

    if click.confirm(f"⚠️ Are you sure you want to remove the quant model '{name}'?"):
        workspace.remove_quant_model(name)
        click.secho(f"✅ Successfully removed quant model '{name}'.", fg="green")
    else:
        click.echo("Operation cancelled by user.")
