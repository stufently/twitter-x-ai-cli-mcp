# SPEC — twitter-x-ai-cli-mcp

> **Статус: исходное ТЗ, не проверено.** Ниже — промт на реализацию, составленный
> в ChatGPT (перенесён 2026-10-05 без правок по смыслу). Факты об X API, тарифах,
> scopes и версии MCP SDK в нём **написаны по памяти модели** и до начала кода
> должны быть сверены с официальной документацией (см. §21 самого ТЗ и
> `TASKS.md` → «Шаг 0»).
>
> **Локальные поправки владельца поверх текста ниже (имеют приоритет):**
>
> 1. **CI.** §1 и §18 требуют GitHub Actions. До **2026-10-06** действует правило
>    владельца: у новых проектов `.github/workflows/` не заводить, проверки гонять
>    локально Docker'ом. После этой даты — по решению владельца.
> 2. **Версии.** «Python 3.11+» — это нижняя граница (`requires-python`), а не пин.
>    Пины (образ Docker, `.python-version`) — свежайшая поддерживаемая ветка,
>    проверенная по endoflife.date / PyPI в момент работы, не по памяти.
> 3. **Сборка и тесты — только в Docker** под не-root юзером, локально ничего не
>    ставить.
> 4. **Скрейпинг x.com.** §17 запрещает скрытый scraping-fallback. Позже в той же
>    переписке ChatGPT предлагал «несколько backend-провайдеров, включая
>    session-based». Это открытый вопрос владельцу (см. `TASKS.md`); до решения
>    действует §17 — только официальный X API v2.

---

Создай production-ready open-source проект **`twitter-x-ai-cli-mcp`** — универсальный CLI-клиент и MCP-сервер для Twitter / X, ориентированный прежде всего на работу с AI-агентами: Claude Code, Codex, Cursor и любыми MCP-compatible клиентами.

Главная идея проекта:

**одна библиотека → два интерфейса**
1. обычный CLI для человека и shell-скриптов;
2. MCP server для AI-агентов.

CLI и MCP НЕ должны содержать отдельную бизнес-логику. Вся работа с X API должна находиться в общем service/client layer.

Проект должен быть удобен как:

- Twitter CLI;
- X CLI;
- X API CLI;
- Twitter MCP server;
- X MCP server;
- Twitter MCP для Claude Code;
- X MCP для Codex;
- программный backend для других Python-проектов.

Название GitHub-репозитория и Python-проекта:

`twitter-x-ai-cli-mcp`

Основная CLI-команда:

`twitter-x-ai-cli-mcp`

Добавь короткий alias:

`x-ai`

Если это не создает проблем с packaging, можно также предоставить alias:

`twitter-ai`

## 1. Технологии

Используй Python.

Базовый стек:

- Python 3.11+
- `uv` для dependency/project management
- `httpx` для X REST API
- `Typer` для CLI
- `Rich` для человекочитаемого terminal output
- `Pydantic` / `pydantic-settings`
- актуальный официальный MCP Python SDK v2
- `keyring` для безопасного хранения пользовательских OAuth credentials
- `pytest`
- `pytest-asyncio`
- `respx` или аналог для mock HTTP tests
- `ruff`
- статическую проверку типов
- GitHub Actions

Не привязывай core проекта к сторонней Twitter/X wrapper-библиотеке. Основной X client реализуй поверх официального X API v2 через `httpx`, чтобы мы могли быстро добавлять новые endpoints и не зависели от отставания стороннего SDK.

Все HTTP-вызовы должны быть async.

## 2. Архитектура

Сделай примерно такую структуру:

```text
twitter-x-ai-cli-mcp/
├── pyproject.toml
├── README.md
├── LICENSE
├── CHANGELOG.md
├── .env.example
├── src/
│   └── twitter_x_ai_cli_mcp/
│       ├── __init__.py
│       ├── config.py
│       ├── exceptions.py
│       ├── models/
│       ├── auth/
│       ├── api/
│       │   ├── client.py
│       │   ├── posts.py
│       │   ├── users.py
│       │   ├── timelines.py
│       │   ├── search.py
│       │   ├── likes.py
│       │   ├── bookmarks.py
│       │   ├── follows.py
│       │   ├── lists.py
│       │   ├── dms.py
│       │   ├── media.py
│       │   └── spaces.py
│       ├── services/
│       ├── cli/
│       │   ├── app.py
│       │   └── commands/
│       └── mcp/
│           ├── server.py
│           ├── tools/
│           ├── resources/
│           └── prompts/
└── tests/
```

Это ориентир, а не жесткое требование. Если есть более удачная архитектура — используй ее, но обязательно сохрани разделение:

`API transport → services → CLI/MCP`.

## 3. Аутентификация X

Основной вариант пользовательской авторизации:

**OAuth 2.0 Authorization Code Flow with PKCE.**

Реализуй:

```bash
x-ai auth login
x-ai auth status
x-ai auth scopes
x-ai auth logout
```

`auth login` должен:

1. создать PKCE verifier/challenge;
2. создать cryptographically secure `state`;
3. открыть authorization URL X в браузере;
4. поднять временный localhost callback;
5. проверить `state`;
6. обменять authorization code на access token;
7. использовать `offline.access`, если пользователь запросил persistent login;
8. автоматически обновлять access token через refresh token;
9. безопасно сохранять токены.

Никогда не выводи access token, refresh token, client secret и другие секреты в обычный console output или logs.

По возможности сохраняй пользовательские токены через OS keyring.

Добавь поддержку environment variables для CI/headless режима:

```text
X_CLIENT_ID
X_CLIENT_SECRET
X_BEARER_TOKEN
X_ACCESS_TOKEN
```

Не требуй `X_CLIENT_SECRET`, если выбран OAuth flow, которому он не нужен.

Сделай scope profiles:

```bash
x-ai auth login --profile read
x-ai auth login --profile write
x-ai auth login --profile full
```

Например:

- `read` — только необходимые read scopes;
- `write` — read + posting/likes/bookmarks/follows;
- `full` — включая DMs и остальные поддерживаемые возможности.

Не запрашивай лишние OAuth scopes без необходимости.

## 4. CLI

Все команды должны поддерживать:

```bash
--json
```

`--json` — критически важный режим.

Он должен выдавать исключительно валидный JSON без Rich markup, progress bars, пояснений и другого мусора в stdout.

Ошибки в JSON mode также возвращай в структурированном виде.

Например:

```json
{
  "ok": false,
  "error": {
    "type": "rate_limit",
    "message": "...",
    "status": 429
  }
}
```

Human mode должен использовать Rich.

### Пользователь

```bash
x-ai me
x-ai user get <id>
x-ai user username <username>
x-ai user followers <username-or-id>
x-ai user following <username-or-id>
```

При передаче `@username` автоматически убирай `@`.

### Posts

```bash
x-ai post get <post-id-or-url>
x-ai post create "text"
x-ai post reply <post-id-or-url> "text"
x-ai post quote <post-id-or-url> "text"
x-ai post delete <post-id-or-url>
x-ai post thread <post-id-or-url>
```

Умей извлекать post ID как из ID, так и из URL вида `x.com/.../status/...`.

Добавь создание thread:

```bash
x-ai post create-thread \
  "First post" \
  "Second post" \
  "Third post"
```

Если создание thread оборвалось посередине, покажи уже созданные ID.

### Search

```bash
x-ai search recent "query"
x-ai search all "query"
```

Поддержи основные параметры:

```text
--limit
--max-pages
--start-time
--end-time
--since-id
--until-id
--sort-order
```

Не маскируй отсутствие доступа к full archive. Если текущий API plan/account не поддерживает endpoint, покажи понятную диагностическую ошибку.

### Timelines

```bash
x-ai timeline user <username>
x-ai timeline mentions
x-ai timeline home
```

### Likes

```bash
x-ai likes list
x-ai like <post>
x-ai unlike <post>
```

### Bookmarks

```bash
x-ai bookmarks list
x-ai bookmark <post>
x-ai unbookmark <post>
x-ai bookmarks folders
```

Если API позволяет работать с bookmark folders — реализуй доступные операции.

### Follow

```bash
x-ai follow <username>
x-ai unfollow <username>
x-ai followers <username>
x-ai following <username>
```

### Lists

Поддержи:

```bash
x-ai lists list
x-ai list get <id>
x-ai list posts <id>
x-ai list create
x-ai list update
x-ai list delete
x-ai list members
x-ai list add-member
x-ai list remove-member
```

### Direct Messages

Поддержи актуальный X API v2:

```bash
x-ai dm list
x-ai dm conversation <user-or-conversation-id>
x-ai dm send <username-or-id> "message"
x-ai dm send-conversation <conversation-id> "message"
x-ai dm delete <event-id>
```

Разрешай отправлять DM по username: service сам получает user ID.

### Media

Архитектура должна позволять:

```bash
x-ai media upload image.jpg
x-ai post create "hello" --media image.jpg
x-ai dm send user "photo" --media image.jpg
```

Используй актуальный официальный media upload API, а не устаревшие endpoints без проверки документации.

## 5. Pagination

Сделай единый reusable pagination layer.

Например:

```bash
x-ai search recent "linux" --limit 100
x-ai search recent "linux" --max-pages 5
x-ai search recent "linux" --all
```

`--all` должен иметь разумные safety limits или требовать явного подтверждения при потенциально очень больших запросах.

MCP tools никогда не должны бесконтрольно выкачивать тысячи страниц.

Для MCP обязательно используй ограниченные `limit` / `max_pages`.

## 6. Rate limits

Реализуй централизованный rate-limit manager.

Он должен:

- читать rate-limit headers X;
- понимать HTTP 429;
- показывать время reset;
- выдавать понятную ошибку;
- поддерживать controlled retry;
- не создавать retry storm;
- использовать exponential backoff там, где это разумно;
- учитывать `Retry-After`, если сервер его возвращает.

Добавь:

```bash
x-ai rate-limit
```

Если точные limits для endpoint нельзя узнать заранее — показывай информацию из последних API responses.

## 7. MCP server

Это один из главных компонентов проекта.

Команда:

```bash
x-ai mcp
```

Также желательно:

```bash
twitter-x-ai-cli-mcp mcp
```

Поддержать как минимум:

- stdio;
- Streamable HTTP.

Архитектуру оставить совместимой и с другими transport-режимами официального MCP SDK.

MCP server должен использовать ТОЧНО те же services, что CLI.

Никакого дублирования X API logic в MCP tools.

### MCP read tools

Добавь как минимум:

```text
x_get_me
x_get_user
x_get_post
x_get_thread
x_search_recent_posts
x_search_all_posts
x_get_user_posts
x_get_mentions
x_get_home_timeline
x_get_followers
x_get_following
x_get_likes
x_get_bookmarks
x_get_lists
x_get_list_posts
x_get_dm_events
x_get_dm_conversation
```

### MCP write tools

```text
x_create_post
x_create_thread
x_reply_to_post
x_quote_post
x_delete_post

x_like_post
x_unlike_post

x_bookmark_post
x_unbookmark_post

x_follow_user
x_unfollow_user

x_send_dm
x_delete_dm

x_create_list
x_update_list
x_delete_list
x_add_list_member
x_remove_list_member

x_upload_media
```

Названия tools должны быть понятны LLM без чтения исходников.

Каждый MCP tool снабди:

- ясным description;
- typed arguments;
- structured return value;
- нормальными error objects;
- MCP annotations, включая read-only/destructive semantics там, где это поддерживается текущей версией протокола.

## 8. MCP safety

По умолчанию MCP-server должен запускаться в read-only режиме.

Например:

```bash
x-ai mcp
```

не разрешает write operations.

Для write:

```bash
x-ai mcp --enable-write
```

Для destructive действий типа удаления:

```bash
x-ai mcp --enable-write --enable-destructive
```

Раздели обычные write и destructive actions.

Например:

- создание Post — write;
- like — write;
- bookmark — write;
- send DM — write;
- delete Post — destructive;
- delete DM — destructive;
- unfollow — destructive;
- remove list member — destructive.

Не делай никакой скрытой автоматической публикации.

## 9. MCP resources

Если это разумно для актуального MCP SDK, добавь resources:

```text
x://me
x://post/{id}
x://user/{username}
x://thread/{id}
```

Не превращай resources в дубликат всех tools.

## 10. MCP prompts

Добавь несколько полезных MCP prompt templates, которые НЕ вызывают конкретную LLM сами по себе, а дают MCP-клиенту хороший prompt/context.

Например:

```text
analyze_x_thread
summarize_x_timeline
draft_x_reply
analyze_x_account
summarize_x_mentions
```

## 11. AI-friendly design

Проект в первую очередь должен хорошо работать с агентами.

Поэтому:

- никаких ambiguous outputs;
- IDs всегда строки;
- timestamps ISO 8601;
- pagination metadata сохраняется;
- API `data`, `includes`, `meta`, `errors` корректно нормализуются;
- не теряй useful metadata;
- URL и ID должны приниматься взаимозаменяемо там, где это возможно.

MCP responses должны быть короткими, структурированными и не забивать context window ненужными полями.

Добавь возможность контролировать поля:

```text
fields
expansions
limit
```

Но выставь хорошие default fields.

## 12. Error handling

Создай собственную hierarchy исключений:

```text
XApiError
XAuthenticationError
XAuthorizationError
XRateLimitError
XNotFoundError
XValidationError
XPlanRestrictionError
XNetworkError
```

CLI должен переводить их в понятный текст.

MCP — в structured errors.

Не показывай огромный Python traceback конечному пользователю, если не передан `--debug`.

## 13. Configuration

Поддержи:

```bash
x-ai config show
x-ai config path
```

Конфигурация должна использовать стандартный platform-specific config directory.

Никаких секретов непосредственно в обычном YAML/TOML config, если можно использовать keyring/env.

Добавь `.env.example`, но `.env` обязательно в `.gitignore`.

## 14. Logging

Используй нормальный Python logging.

Опции:

```bash
--verbose
--debug
```

Никогда не логируй:

- Authorization header;
- bearer tokens;
- OAuth access token;
- refresh token;
- client secret.

Добавь centralized secret redaction.

## 15. Tests

Покрой тестами как минимум:

- URL → Post ID parser;
- username normalization;
- OAuth PKCE;
- OAuth state validation;
- token refresh;
- pagination;
- HTTP error mapping;
- rate limits;
- search;
- post retrieval;
- post creation mock;
- DM mock;
- JSON CLI output;
- MCP tool schemas;
- MCP read-only restrictions;
- MCP destructive restrictions.

По умолчанию tests не должны делать настоящих запросов к X.

Live integration tests разрешены только при явной переменной:

```text
X_RUN_LIVE_TESTS=1
```

## 16. README / SEO

README очень важен.

Первый H1:

```markdown
# twitter-x-ai-cli-mcp
```

Сразу под ним сделай короткое описание, естественным языком содержащее основные поисковые запросы:

- Twitter CLI
- X CLI
- Twitter API CLI
- X API CLI
- Twitter MCP
- X MCP Server
- Twitter MCP Server
- Claude Code Twitter
- Codex Twitter
- AI agent Twitter tools

Не keyword-stuffing, а естественный английский текст.

README пиши на английском.

Структура примерно:

```text
What is twitter-x-ai-cli-mcp?
Features
Installation
Quick Start
X Developer Setup
Authentication
CLI Examples
Search
Posts
Users
Bookmarks
Lists
Direct Messages
Media
Using as an MCP Server
Claude Code
Codex
Cursor
MCP Tools
Configuration
Security
Rate Limits
X API Access / Pricing Limitations
Development
Testing
Roadmap
License
```

Особенно хорошо распиши Quick Start.

Пользователь после:

```bash
uv tool install twitter-x-ai-cli-mcp
```

или эквивалентной команды должен быстро понять:

```bash
x-ai auth login
x-ai me
x-ai search recent "linux"
x-ai post get <url>
x-ai mcp
```

## 17. X API versioning / access limitations

Не хардкодь предположения о том, какие возможности X всегда бесплатны или доступны на каждом тарифе.

X меняет API access и pricing.

Приложение должно отличать:

- endpoint не существует;
- неправильные scopes;
- недостаточный API access;
- rate limit;
- quota/credits;
- временную ошибку API.

При ошибке объясняй пользователю вероятную причину и показывай HTTP status / X error code, если он есть.

Не реализовывай scraping `x.com` как скрытый fallback для обхода ограничений официального API.

## 18. Developer experience

Добавь:

```bash
make test
make lint
make format
```

либо эквивалентные `uv run ...` команды.

Нужны:

- `pyproject.toml`;
- reproducible lockfile;
- GitHub Actions;
- pre-commit hooks — если они действительно полезны;
- conventional project metadata;
- semantic versioning;
- `CHANGELOG.md`.

Лицензия: MIT, если нет причины использовать другую.

## 19. Packaging

Проект должен нормально устанавливаться через PyPI.

После установки должны работать:

```bash
twitter-x-ai-cli-mcp --help
x-ai --help
```

Версия:

```bash
x-ai --version
```

## 20. Первая версия / MVP

Не пытайся одновременно идеально реализовать все X endpoints.

Сначала сделай полностью рабочий vertical slice:

1. project skeleton;
2. config;
3. OAuth PKCE;
4. `/users/me`;
5. user lookup;
6. get Post;
7. recent search;
8. user timeline;
9. create Post;
10. reply;
11. bookmarks;
12. MCP server;
13. соответствующие MCP tools;
14. tests;
15. README.

После того как MVP полностью проходит tests, последовательно добавляй:

- likes;
- follows;
- lists;
- DMs;
- media;
- Spaces;
- дополнительные X API endpoints.

## 21. Перед написанием кода

Сначала изучи АКТУАЛЬНУЮ на момент разработки официальную документацию:

- X API v2;
- X authentication / OAuth 2.0 PKCE;
- текущие scopes;
- текущие X API endpoints;
- rate limits;
- media upload;
- Direct Messages;
- текущую stable-версию MCP Python SDK.

Не полагайся на старые знания о Twitter API v1.1 или старые версии MCP SDK.

Если моя спецификация расходится с текущей официальной документацией, используй актуальный официальный API и отметь это в README/комментарии.

## 22. Порядок работы

Работай самостоятельно и не останавливайся после создания skeleton.

Последовательность:

1. проверь официальные API docs;
2. составь короткий implementation plan;
3. создай структуру репозитория;
4. настрой dependencies;
5. реализуй models/config/errors;
6. реализуй OAuth;
7. реализуй общий X API client;
8. реализуй первый набор services;
9. CLI;
10. MCP;
11. tests;
12. README;
13. запусти lint;
14. запусти type checks;
15. запусти tests;
16. исправь найденные проблемы.

Не оставляй критические части в виде псевдокода или TODO, если их можно реализовать сейчас.

После завершения выведи:

- что создано;
- структуру проекта;
- реализованные CLI commands;
- список MCP tools;
- команды установки;
- процесс получения X API credentials;
- как выполнить OAuth login;
- как подключить MCP к Claude Code;
- как подключить MCP к Codex;
- результаты lint/typecheck/tests;
- что осталось для следующей версии.

Главный критерий качества:

**`twitter-x-ai-cli-mcp` должен быть удобным универсальным интерфейсом к X как для человека из terminal, так и для автономного AI-агента, без дублирования логики между CLI и MCP.**
