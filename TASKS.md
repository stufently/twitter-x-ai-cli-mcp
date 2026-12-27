# TASKS — twitter-x-ai-cli-mcp

Журнал статуса. Изменения кода — в `CHANGELOG.md`, план — в `docs/roadmap.md`.

## Статус 2026-11-29

- Проверка каркаса CLI в Docker пройдена. Для следующего этапа нужно решение владельца о доступе к X API.

## Состояние на 2026-10-05

- Репо `stufently/twitter-x-ai-cli-mcp` **публичный**: был private, владелец открыл его
  сам (отмечено 2026-12-27). Клон — `~/github/twitter-x-ai-cli-mcp`. На 2026-10-05 кода
  не было, только документы.
- Ежедневное напоминание об этом проекте живёт в ChatGPT (scheduled task
  «Twitter X AI CLI MCP»); ChatGPT не знает о прогрессе и каждый день
  предлагает шаг «с нуля». Источник плана теперь — этот репо.

## Статус 2026-10-05 — ПАУЗА

- Сделано: каркас (pyproject, `uv.lock`, Dockerfile/Dockerfile.dev, Makefile),
  модули `ids`, `redaction`, `config`, `auth/pkce`; ресерч официального API
  сверен с docs.x.com → `docs/research/x-api-surface.md`.
- Владелец хочет приватный веб-API x.com (логин/пароль, без developer-аккаунта).
  Claude этот бэкенд не реализует (обход антибот-защиты X). Дальнейшая работа —
  по решению владельца: либо официальный API v2, либо приватный бэкенд без Claude.

## Следующая сессия — с чего начать

- [ ] **Шаг 0 — ресерч (обязателен до кода).** По `SPEC.md` §21: сверить с
  docs.x.com эндпоинты, scopes, OAuth 2.0 PKCE, rate limits, media upload, DM,
  текущие тарифы/ограничения доступа; текущую stable-версию MCP Python SDK и
  его API (FastMCP/v2), свежие версии Python/httpx/typer/pydantic. Записать в
  `docs/research/x-api-surface.md` с URL и датой. Пройтись по аналогам из
  `docs/research/landscape.md`.
- [ ] Решить по результату ресерча, что из `SPEC.md` неверно, и поправить SPEC.
- [ ] Шаги 1–4 из `docs/roadmap.md` (каркас, конфиг, ошибки, HTTP-клиент).

## Открытые вопросы владельцу

- [ ] **Session-based / cookie-бэкенды** (Twikit, tweetkit-x): SPEC §17 их
  запрещает, ChatGPT позже предлагал. Остаёмся только на официальном API?
- [ ] **Доступ к X API:** есть ли developer-аккаунт / приложение (Client ID) и
  какой тариф — от этого зависит, что можно проверить живьём (search all, DM).
- [ ] **Публичность:** когда открывать репо и публиковать на PyPI (SEO-план
  из SPEC §16 рассчитан на публичный репо).
