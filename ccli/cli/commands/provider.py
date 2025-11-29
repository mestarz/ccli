import click
from tabulate import tabulate
from ccli.workspace.manager import Workspace

@click.group()
@click.pass_context
def provider(ctx):
    """Displays information about configured data providers."""
    try:
        ctx.obj = Workspace()
    except FileNotFoundError as e:
        click.secho(f"❌ Error: {e}", fg="red")
        ctx.exit()

@provider.command(name="list")
@click.argument('security_type', required=False)
@click.argument('category', required=False)
@click.pass_obj
def list_providers(workspace, security_type, category):
    """
    Shows default and available providers for configured data sources.

    If no arguments are provided, lists all configured data providers.
    If SECURITY_TYPE and CATEGORY are provided, lists providers for that specific combination.
    """
    try:
        config = workspace.config
        data_sources = config.get('data_sources', {})
        
        headers = ["Security Type", "Category", "Default", "Available Providers"]
        all_rows = []

        if security_type and category:
            # Specific query
            category_config = data_sources.get(security_type, {}).get(category)
            
            if not category_config or not isinstance(category_config, dict):
                click.secho(f"❌ Error: No configuration found for '{security_type}.{category}'.", fg="red")
                return

            default = category_config.get('default', 'N/A')
            available = ", ".join(category_config.get('available', []))
            
            click.echo(tabulate([[security_type, category, default, available]], headers=headers, tablefmt="grid"))

        elif security_type and not category:
            click.secho("❌ Error: If SECURITY_TYPE is provided, CATEGORY must also be provided.", fg="red")
            return

        elif category and not security_type:
            click.secho("❌ Error: If CATEGORY is provided, SECURITY_TYPE must also be provided.", fg="red")
            return

        else:
            # List all providers
            for sec_type, sec_config in data_sources.items():
                for cat, cat_config in sec_config.items():
                    if isinstance(cat_config, dict):
                        default = cat_config.get('default', 'N/A')
                        available = ", ".join(cat_config.get('available', []))
                        all_rows.append([sec_type, cat, default, available])
            
            if not all_rows:
                click.echo("ℹ️ No data sources configured.")
                return

            click.echo(tabulate(all_rows, headers=headers, tablefmt="grid"))

    except Exception as e:
        click.secho(f"❌ Error: {e}", fg="red")
