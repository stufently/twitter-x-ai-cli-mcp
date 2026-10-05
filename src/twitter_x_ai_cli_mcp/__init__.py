"""Twitter / X CLI and MCP server over the official X API v2."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("twitter-x-ai-cli-mcp")
except PackageNotFoundError:  # running from a source checkout without install
    __version__ = "0.0.0+local"

__all__ = ["__version__"]
