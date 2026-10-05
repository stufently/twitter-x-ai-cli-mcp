# Roadmap — малые законченные шаги

Источник: ежедневные напоминания ChatGPT (сентябрь–октябрь 2026), сведены в
один список без повторов и упорядочены по зависимостям. Каждый шаг — вертикальный
срез, который закрывается за один заход: код + тесты + запись в CHANGELOG.
Номера шагов — ориентир; MVP-объём задан в `SPEC.md` §20.

## Этап A — каркас

1. **Каркас.** `uv init`, пакет `src/twitter_x_ai_cli_mcp`, Typer; работают
   `x-ai --help`, `x-ai --version`, `twitter-x-ai-cli-mcp --help`; пустой
   `x-ai mcp`. Тест запуска CLI. Dockerfile для тестов.
2. **Конфиг и профили.** `x-ai config show|path|set provider|set account`,
   platform-specific config dir, профиль `default`, `--profile <name>`.
   Порядок credentials: флаги CLI → env (`X_BEARER_TOKEN`, `X_ACCESS_TOKEN`,
   `X_CLIENT_ID`, `X_CLIENT_SECRET`) → профиль. Тот же resolver для MCP.
   Тесты: приоритет источников, нет credentials, нет утечки токена.
3. **Ошибки.** Иерархия `XApiError` (`Authentication`, `Authorization`,
   `RateLimit`, `NotFound`, `Validation`, `PlanRestriction`, `Network`), поля
   `status_code`, `retry_after`, `provider`, `message`. Единый JSON ошибки
   `{"ok": false, "error": {...}}`. Тесты: 401, 404, 429.
4. **HTTP-клиент.** `XApiClient` на async `httpx`: base URL, Authorization,
   таймауты, маппинг ошибок, централизованная редакция секретов в логах.

## Этап B — авторизация

5. **OAuth 2.0 PKCE.** `x-ai auth login|status|scopes|logout`, verifier/challenge,
   `state`, localhost callback, `offline.access`, scope-профили `read|write|full`,
   токены в keyring, авто-refresh. Тесты: PKCE, проверка state, истёкший токен.
6. **`x-ai doctor`** + MCP `x_doctor`: конфиг, токен, сеть, провайдер, scopes,
   безопасный `get_me()`. Exit code ≠ 0 при ошибке, секреты не выводятся.

## Этап C — первые read-срезы (CLI + MCP через один service layer)

7. **Provider abstraction.** Интерфейс `XProvider` (`get_me`, `get_user`,
   `get_post`, `search_posts`, `create_post`, `capabilities`) и
   `OfficialApiProvider` (X API v2). `x-ai me` / `whoami` + MCP `x_get_me`.
8. **Нормализованные модели** `User`, `Post`, `Media`, `Metrics`, `Page[T]`;
   сырой ответ API наружу не прокидывать; неизвестные поля игнорировать.
9. **`x-ai user username|get`** + MCP `x_get_user`; `@` срезается.
10. **`x-ai post get <id|url>`** + MCP `x_get_post`; парсер URL → ID.
11. **MCP-сервер read-only:** stdio + Streamable HTTP, тест «write-tools
    недоступны по умолчанию».
12. **Поиск** `x-ai search recent|all` + MCP `x_search_recent_posts`; понятная
    ошибка, если full-archive недоступен на тарифе.
13. **Пагинация.** `Page[T]` (`items`, `next_token`, `has_more`), `--limit`,
    `--max-pages`, `--all` с предохранителем; MCP всегда с лимитом.
14. **Треды** `x-ai post thread` + MCP `x_get_thread` (по `conversation_id`,
    сортировка по времени).
15. **Таймлайны** `timeline user|mentions|home`.

## Этап D — устойчивость и вывод

16. **Rate limit / retry.** Чтение заголовков, `Retry-After`, exponential
    backoff с jitter, только для идемпотентных запросов; `x-ai rate-limit`.
    Тесты: повтор после 429, нет повтора на 401, стоп после `max_retries`.
17. **Output layer.** `--json`, `--jsonl`, Rich-вывод; данные в stdout, ошибки
    в stderr; поля `schema_version`, `provider`, `request_id`, `data`, `error`.
18. **Кэш read-запросов.** TTL memory-кэш, ключ `provider:method:args`,
    `--no-cache`, инвалидация при write.
19. **Record/replay** HTTP-фикстур с санитизацией `Authorization`/cookies.
20. **Contract-тесты провайдеров** (`BaseProviderContractTest`, fake-провайдер).
21. **Версионируемые схемы MCP-tools** (`inputSchema`/`outputSchema`,
    `schema_version`, snapshot-тесты).
22. **Capabilities** провайдера: `x-ai capabilities` + MCP `x_capabilities`,
    отказ до вызова API для неподдерживаемой операции.

## Этап E — write-операции (MVP-часть)

23. **Безопасный write-path.** Единый execution layer: `--dry-run` (полный
    payload, аккаунт, endpoint, без запроса) и `--yes`. MCP: `--enable-write`,
    `--enable-destructive`. `x-ai post create` + MCP `x_create_post`.
24. **Reply / quote / create-thread** (при обрыве треда — показать уже
    созданные ID), `delete` как destructive.
25. **Bookmarks** list/add/remove/folders.
26. **Audit log** write-операций в JSONL (без токенов), `x-ai audit tail`.

## Этап F — после MVP

27. Likes, follows, lists, DMs (по username), media upload (актуальный API),
    Spaces.
28. Мульти-аккаунт: `x-ai profile list|add|use|current`.
29. MCP resources (`x://me`, `x://post/{id}`, …) и prompts
    (`analyze_x_thread`, `draft_x_reply`, …).
30. README (SEO-структура из `SPEC.md` §16), PyPI-релиз, каталоги MCP.
