# Working agreements for coding agents

Read [`SPEC.md`](SPEC.md) first — it is the contract. The owner's overrides at the
top of `SPEC.md` win over the prompt text below them. Status and next steps live
in [`TASKS.md`](TASKS.md); changes in [`CHANGELOG.md`](CHANGELOG.md).

## Ground rules

- **Do not invent API details.** Endpoints, scopes, rate limits, pricing tiers and
  media-upload flow come from a fetched page of docs.x.com, never from memory.
  Record what you verified (URL + date) in `docs/research/x-api-surface.md`.
- **Do not write versions from memory.** Check Python, `mcp`, `httpx`, `typer` etc.
  against endoflife.date / PyPI at the moment you pin them.
- **Official X API v2 only.** No scraping of x.com, no cookie/GraphQL backends,
  until the owner decides otherwise (open question in `TASKS.md`).
- **No network in tests.** Live tests only behind `X_RUN_LIVE_TESTS=1`.
- **No secrets in the repo, logs or stdout.** Tokens go to the keyring or env;
  redaction is centralized. `.env` stays ignored.
- **CLI and MCP hold no logic of their own.** Both call the service layer.
- **MCP is read-only by default.** Write and destructive tools are separate gates.
- **No `.github/workflows/` before 2026-10-06** (owner's rule). Run checks locally
  in Docker as the non-root user (`--user 1002:1002`).

## Definition of done for a step

1. Tests first where the behaviour is testable; all tests pass in Docker.
2. `ruff` and the type checker are clean.
3. `CHANGELOG.md` entry, `TASKS.md` status updated.
4. Small commits, imperative subject ≤50 chars.
