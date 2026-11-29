"""Command-line interface for the X API client."""

from typing import Annotated

import typer

from twitter_x_ai_cli_mcp import __version__

app = typer.Typer(add_completion=False)


@app.command()
def cli(
    context: typer.Context,
    show_version: Annotated[bool, typer.Option("--version", help="Show the version.")] = False,
) -> None:
    """Twitter / X CLI and MCP server over the official X API v2."""
    if show_version:
        typer.echo(__version__)
        return

    typer.echo(context.get_help())


def main() -> None:
    app()
