import click
from ccli.cli.commands.init import init
from ccli.cli.commands.account import account
from ccli.cli.commands.provider import provider
from ccli.cli.commands.stock import stock
from ccli.cli.commands.crypto import crypto
from ccli.cli.commands.trade import trade
from ccli.cli.commands.quant import quant
from ccli.cli.commands.completion import completion
from ccli.cli.commands.clean import clean

@click.group()
@click.option('--yes', '-y', is_flag=True, default=False, help='Skip interactive confirmations.')
@click.pass_context
def cli(ctx, yes):
    """Command-Line Capital Interface"""
    ctx.ensure_object(dict)
    ctx.obj['skip_confirmations'] = yes


cli.add_command(init)
cli.add_command(account)
cli.add_command(provider)
cli.add_command(stock)
cli.add_command(crypto)
cli.add_command(trade)
cli.add_command(quant)
cli.add_command(completion)
cli.add_command(clean)

if __name__ == "__main__":
    cli()
