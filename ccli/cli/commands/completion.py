import click
import subprocess

@click.command()
@click.argument('shell', type=click.Choice(['bash', 'zsh', 'fish']))
def completion(shell):
    """Generates shell completion scripts."""
    cmd = f'_CCLI_COMPLETE={shell}_source ccli'
    result = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    click.echo(result.stdout)
