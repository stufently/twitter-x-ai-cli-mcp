# Changelog

## 2026-12-27

- Add the missing `exceptions` module: `config` and `ids` import it, so importing
  either one failed. Both modules are now covered by tests.

## 2026-12-25

- Security: the `Dockerfile.dev` image defaults to UID 1000 instead of root.
  `make` targets already pass `--user`, so they are unchanged.

## 2026-11-29

- Restore `--help` and `--version` for the packaged CLI entry points.
- Update the transitive `opentelemetry-api` dependency to 1.45.2.

## 2026-10-05 (2)

- Project skeleton: `pyproject.toml` (hatchling, entry points `x-ai`,
  `twitter-x-ai-cli-mcp`, `twitter-ai`), `uv.lock`, Docker dev/runtime images,
  Makefile (`make test|lint|typecheck|lock`), `.env.example`, MIT `LICENSE`.
- Modules: post-ID/username parsing, secret redaction, settings, PKCE.
- `docs/research/x-api-surface.md`: official X API v2 facts verified against
  docs.x.com (pricing, errors, rate limits, OAuth 2.0, media v2, DMs).

## 2026-10-05

- Repository made private. Added project documents: `SPEC.md` (implementation
  prompt from ChatGPT with owner overrides), `AGENTS.md`, `TASKS.md`,
  `docs/research/landscape.md`, `docs/roadmap.md`. No code yet.
