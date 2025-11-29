import click

@click.group()
def trade():
    """Manages trading operations."""
    pass

@trade.command()
@click.argument('symbol')
@click.option('--quantity', type=int, required=True, help='The number of shares to trade.')
@click.option('--limit-price', type=float, help='The limit price for the order.')
def buy(symbol, quantity, limit_price):
    """Submits a buy order."""
    if click.confirm(
        f"⚠️ You are about to submit a BUY order for {quantity} shares of {symbol} "
        f"at a limit price of {limit_price or 'market'}.\n"
        f"Do you want to continue?",
        abort=True
    ):
        # Placeholder for actual order submission logic
        click.echo(f"✅ Order to BUY {quantity} of {symbol} submitted successfully.")
        
@trade.command()
@click.argument('symbol')
@click.option('--quantity', type=int, required=True, help='The number of shares to trade.')
@click.option('--limit-price', type=float, help='The limit price for the order.')
def sell(symbol, quantity, limit_price):
    """Submits a sell order."""
    if click.confirm(
        f"⚠️ You are about to submit a SELL order for {quantity} shares of {symbol} "
        f"at a limit price of {limit_price or 'market'}.\n"
        f"Do you want to continue?",
        abort=True
    ):
        # Placeholder for actual order submission logic
        click.echo(f"✅ Order to SELL {quantity} of {symbol} submitted successfully.")

