import click
import os
from ccli.workspace.manager import init_workspace

@click.command()
def init():
    """Initializes a new CCLI workspace."""
    workspace_dir = os.path.join(os.getcwd(), '.ccli')
    if os.path.exists(workspace_dir):
        click.echo(f"ℹ️ Workspace already exists at {workspace_dir}, no need to initialize again.")
        return
    
    init_workspace(workspace_dir)
    click.echo(f"✅ Workspace initialized at {workspace_dir}.")

