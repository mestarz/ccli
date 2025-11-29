import click
from tabulate import tabulate
from ccli.workspace.manager import Workspace
from ccli.core.providers.factory import get_trading_provider

@click.group()
@click.pass_context
def account(ctx):
    """Manages and queries trading accounts (venues)."""
    try:
        ctx.obj = Workspace()
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg="red")
        ctx.exit()

@account.command(name="list")
@click.pass_obj
def list_accounts(workspace):
    """Lists all configured trading accounts."""
    venues = workspace.config.get('trading_venues', [])
    if not venues:
        click.echo("ℹ️ No trading accounts configured. Edit '.ccli/config.yml' to add one.")
        return

    headers = ["Account Name", "Platform"]
    rows = [[v.get('name', 'N/A'), v.get('platform', 'N/A')] for v in venues]
    click.echo(tabulate(rows, headers=headers, tablefmt="grid"))

@account.command(name="summary")
@click.argument('account_name')
@click.pass_obj
def summary(workspace, account_name):
    """Shows the asset summary for a specific account."""
    try:
        provider = get_trading_provider(workspace, account_name)
        summary_data = provider.get_account_summary()
        
        headers = ["Field", "Value"]
        rows = list(summary_data.items())
        
        click.echo(f"Account Summary: {account_name}")
        click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error getting summary for {account_name}: {e}", fg="red")

@account.command(name="positions")
@click.argument('account_name')
@click.pass_obj
def positions(workspace, account_name):
    """Shows the current positions for a specific account."""
    try:
        provider = get_trading_provider(workspace, account_name)
        position_data = provider.get_positions()

        if not position_data:
            click.echo(f"ℹ️ No positions found in account '{account_name}'.")
            return
            
        headers = position_data[0].keys()
        rows = [list(p.values()) for p in position_data]
        
        click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error getting positions for {account_name}: {e}", fg="red")


@account.command(name="orders")
@click.argument('account_name')
@click.pass_obj
def orders(workspace, account_name):
    """Shows the current open orders for a specific account."""
    try:
        provider = get_trading_provider(workspace, account_name)
        order_data = provider.get_orders()

        if not order_data:
            click.echo(f"ℹ️ No open orders found in account '{account_name}'.")
            return
            
        headers = order_data[0].keys()
        rows = [list(o.values()) for o in order_data]
        
        click.echo(tabulate(rows, headers=headers, tablefmt="grid"))
    except Exception as e:
        click.secho(f"❌ Error getting orders for {account_name}: {e}", fg="red")
