import click
import shutil
from ccli.workspace.manager import Workspace

@click.command()
@click.pass_context
def clean(ctx):
    """Removes the CCLI workspace from the current directory."""
    # Use the static method to find the path without creating a full workspace object
    workspace_dir = Workspace._find_workspace()
    
    if not workspace_dir:
        click.echo("ℹ️ No CCLI workspace found in the current directory tree. Nothing to clean.")
        return

    click.secho(f"⚠️ You are about to permanently delete the CCLI workspace at: {workspace_dir}", fg="yellow")
    
    # Check for the --yes flag from the context object
    if not ctx.obj.get('skip_confirmations', False):
        if not click.confirm("This action cannot be undone. Are you sure you want to continue?"):
            click.echo("Operation cancelled by user.")
            return
        
    try:
        shutil.rmtree(workspace_dir)
        click.secho(f"✅ Successfully cleaned the workspace at {workspace_dir}.", fg="green")
    except Exception as e:
        click.secho(f"❌ Error: Failed to clean the workspace. {e}", fg="red")
