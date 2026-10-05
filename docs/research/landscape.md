# Обзор аналогов (не проверено)

Перенесено из переписки ChatGPT (2026-09). Описания — пересказ модели, **не
сверены** с репозиториями: перед тем как опираться на конкретный проект,
открыть его и проверить.

## Группы

| Группа | Проекты | Доступ к X |
|---|---|---|
| Официальные клиенты | `x-cli`, официальный X MCP, `HosakaKeigo/x-mcp-server` | X API v2 |
| Cookie / GraphQL | `Twikit`, `nsozturk/tweetkit-x` (Python + MCP через свою web-сессию, без платного API), `twt` | reverse-engineered web API |
| Крупные системы | `gitroomhq/postiz-app` (планировщик на 28+ каналов, AI-слой; много форков), `XMaster` | смешанно |
| Похожие по имени | `mzkrasner/twitter-client-mcp` | — |

## Вывод ChatGPT

«Самая сильная идея — не выбирать один путь, а сделать несколько
backend-провайдеров за единым CLI/MCP API, чтобы команды не зависели от одного
способа доступа к X». Это **противоречит** `SPEC.md` §17 (никакого scraping
fallback) — решение за владельцем, см. `TASKS.md`.

## Ссылки на документацию X из переписки

- https://docs.x.com/x-api/introduction
- https://docs.x.com/fundamentals/authentication/oauth-2-0/authorization-code
- https://docs.x.com/x-api/posts/manage-tweets/introduction
- https://docs.x.com/x-api/posts/bookmarks/quickstart/manage-bookmarks
- https://docs.x.com/x-api/direct-messages/lookup/introduction
- https://docs.x.com/x-api/direct-messages/manage/introduction
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk

## Что нужно сделать в шаге 0

- Открыть каждый аналог, записать: живой ли (последний коммит), лицензия, как
  авторизуется, какие команды/tools есть. Взять идеи, которых нет в `SPEC.md`.
- Проверить, какие SEO-ключи реально используют конкуренты в README/topics.
