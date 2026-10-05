# twitter-x-ai-cli-mcp

**Twitter CLI and X MCP server for AI agents.** `twitter-x-ai-cli-mcp` is a
command-line client for the official X (Twitter) API v2 and a Model Context
Protocol server built on the same code, so Claude Code, Codex, Cursor and any
other MCP client can read, search and — when you allow it — post on X through
one well-tested interface.

> 🚧 **Work in progress.** Nothing is implemented yet. The contract lives in
> [`SPEC.md`](SPEC.md), the plan in [`TASKS.md`](TASKS.md).

## Planned features

- `x-ai` CLI: users, posts, threads, search, timelines, likes, bookmarks, follows,
  lists, DMs, media — every command with clean `--json` output for scripts.
- MCP server (`x-ai mcp`, stdio and Streamable HTTP), **read-only by default**;
  write and destructive tools only behind `--enable-write` / `--enable-destructive`.
- OAuth 2.0 Authorization Code with PKCE, tokens in the OS keyring.
- Shared service layer: the CLI and the MCP server never duplicate X API logic.
- Centralized rate-limit handling, pagination and structured errors.

## License

MIT
