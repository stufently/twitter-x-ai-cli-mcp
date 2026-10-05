# X API v2 research (verified 2026-10-05 against docs.x.com .md pages + openapi.json v2.169)

## 1. Access / pricing
- Model: PAY-PER-USAGE credits (launched 2026-02-06, changelog.md). No subscriptions, no min spend. Buy credits in console.x.com. https://docs.x.com/x-api/getting-started/pricing.md
  - Legacy Free tier: recently-active users got one-time $10 voucher; Basic/Pro "remain available", existing subs can opt in (changelog 2026-02-06). https://docs.x.com/changelog.md
  - New dev: sign up console.x.com, create app, creds shown once. Free credits: $20 on first saved card + up to $50 match on first auto-recharge ($70 total, expire in 3 months, still "rolling out"). https://docs.x.com/x-api/getting-started/free-credits.md
- Prices (per resource read / per request write): Post read $0.005; User read $0.010; DM event read $0.010; following/followers read $0.010; likes/mutes/blocks read $0.001; Post create $0.015 ($0.20 if post contains URL; $0.010 summoned reply); DM interaction create $0.015; user interaction create (follow etc.) $0.015; interaction delete $0.010; bookmark $0.005; media metadata $0.005; counts recent $0.005 / all $0.010.
- "Owned Reads" $0.001/resource for own data: users/{id}/tweets, mentions, liked_tweets, bookmarks, followers, following, blocking, muting, owned_lists, followed_lists, list_memberships, pinned_lists (id must be the authed user AND app owner). Dedup of same resource within 24h UTC day. Cap: 3M Post reads / billing cycle on pay-per-use. Same pricing page.
- Spending limit per billing cycle -> requests blocked once reached; balance can go slightly negative -> blocked until topped up; auto-recharge max 1 per 5 min. Same page. FAQ: "API requests will fail until you purchase more credits" (llms-full.txt; no status code given).
- Per-tier endpoint restrictions: docs no longer present a Free/Basic/Pro matrix. Full-archive search /2/tweets/search/all is listed as a normal endpoint with rate limits and billed like other Post reads; hosted X MCP advertises "full-archive post search". NO tier gating documented -> UNVERIFIED whether legacy Basic/Free accounts are blocked.
- REMOVED for self-serve tiers: "Following, Likes, and Quote-Posts via the API have been removed from all self-serve tiers" (changelog 2026-04-16, effective 2026-04-20). Earlier (2025-08-22) like/follow POST removed from Free only. So POST /2/users/:id/following|likes may 403 for self-serve apps. https://docs.x.com/changelog.md
- Programmatic replies (POST /2/tweets with reply) only permitted when the original author "summoned" the replier (@mention or quote); extra restrictions on programmatic @mentions/quotes; self-serve only, Enterprise unaffected (changelog 2026-02-23).
- Signalling plan/credit restriction: docs list problem types `.../client-forbidden` ("App not enrolled or lacks required access") and `.../usage-capped` ("Usage cap exceeded"); 403 = "valid auth but no permission", 429 = "Rate limit or usage cap exceeded". https://docs.x.com/x-api/fundamentals/response-codes-and-errors.md
  - xurl troubleshooting mentions `client-not-enrolled` after login -> app must be moved to Pay-per-use + Production (llms-full.txt, xurl/MCP section).
  - No 402 documented. "UsageCapExceeded" appears only as an SDK schema name (UsageCapExceededProblem), not in OpenAPI components. Exact status/type emitted when credits hit zero: UNVERIFIED (docs say only "requests will fail"). Be defensive: treat 402/403/429 with type containing usage-capped / client-forbidden / client-not-enrolled as "credits/plan" errors, distinguish from rate-limit via x-rate-limit-remaining/reset.
- Usage API: GET /2/usage/tweets (app bearer, 50/15min). https://docs.x.com/x-api/usage/introduction.md

## 2. Errors
- Documented 4xx shape (problem+json): {"title","detail","type"} ; "additional fields may be present". Example type https://api.x.com/2/problems/invalid-request. https://docs.x.com/x-api/fundamentals/response-codes-and-errors.md
- OpenAPI Problem schemas (openapi.json components): required type,title,detail; optional status (int), parameter, value, resource_id, resource_type. Discriminated `type` URIs: https://api.x.com/2/problems/{invalid-request, resource-not-found, not-authorized-for-resource, not-authorized-for-field, field-unauthorized, field-hydration-failure, resource-unavailable, disallowed-resource, recipient-not-messageable, internal-error}; and https://api.twitter.com/2/problems/{duplicate-rules, invalid-rules}. Note: legacy host api.twitter.com still appears in some; match on path suffix.
- Docs table adds: about:blank (generic), client-forbidden, usage-capped, rate-limit-exceeded, streaming-connection, rule-cap.
- Rate-limit 429 body shown in docs as legacy {"errors":[{"code":88,"message":"Rate limit exceeded"}]} (rate-limits.md) - spec also declares an `Error` schema (code/message) next to Problem for `default` responses (application/json vs application/problem+json). Parse both shapes.
- Partial errors: 200 with `data` + `errors` array; each: resource_id, resource_type, title ("Not Found Error"), detail, type. Always check `errors` on 200.
- Success codes: 200, 201 (POST /2/tweets declares 201), 204. 409 only for filtered stream.

## 3. Rate limits  https://docs.x.com/x-api/fundamentals/rate-limits.md
- Headers: x-rate-limit-limit, x-rate-limit-remaining, x-rate-limit-reset = Unix epoch SECONDS. Windows mostly 15 min, some 24h or per-sec.
- 24h user/app cap headers (x-user-limit-24hour-*, x-app-limit-24hour-*): NOT documented anywhere in docs.x.com (grep llms-full.txt and openapi): UNVERIFIED/absent. Handle opportunistically.
- Per App / Per User (per 15 min unless noted):
  - GET /2/users/me: -/75
  - GET /2/users/by/username/:u, /2/users/by, /2/users/:id, /2/users: 300 / 900
  - GET /2/tweets: 3500 / 5000; GET /2/tweets/:id: 450 / 900
  - search/recent: 450 / 300 (max 100 results, query len 512)
  - search/all: 300 + 1/sec / 1/sec (max 500 results, query 1024)
  - GET users/:id/tweets: 10000 / 900; mentions: 450 / 300; reverse_chronological (home): -/180
  - POST /2/tweets: 10000/24h app / 100 per 15 min user; DELETE tweet: -/50
  - bookmarks GET: -/180; POST/DELETE bookmark: -/50; bookmark folders: 50/50
  - liked_tweets GET: 75/75; likes POST/DELETE: -/50 per 15min AND 1000/24h
  - following/followers GET: 300/300; follow POST: -/50; unfollow DELETE: -/50
  - DMs: GET dm_events (+by id, per-conversation): -/15; POST dm_conversations & messages: 15/15min + 1440/24h user (1440/24h app); DELETE dm_events/:id: 300/15min, 1500/24h
  - media: POST /2/media/upload 500/15min user (50000/24h app); initialize/append/finalize 1875/15min user; GET upload status 1000/15min; metadata 500
  - blocking/muting GET: -/15

## 4. OAuth 2.0 Authorization Code + PKCE
- Authorize URL: docs examples use https://x.com/i/oauth2/authorize?... ; OpenAPI securityScheme says authorizationUrl https://api.x.com/2/oauth2/authorize (both listed; docs prose uses x.com/i/oauth2/authorize). Token URL: https://api.x.com/2/oauth2/token. Revoke: https://api.x.com/2/oauth2/revoke (form: token, client_id; confidential: Basic header). https://docs.x.com/fundamentals/authentication/oauth-2-0/authorization-code.md ; https://docs.x.com/resources/fundamentals/authentication/oauth-2-0/user-access-token.md
- Authorize params: response_type=code, client_id, redirect_uri (exact match with registered), scope (space separated, %20), state (<=500 chars), code_challenge, code_challenge_method = `S256` OR `plain` (both stated: "(S256 OR plain)").
- Token exchange: POST, Content-Type application/x-www-form-urlencoded; body code, grant_type=authorization_code, client_id, redirect_uri, code_verifier. Auth code expires in 30 seconds.
- Public client (Native App / SPA): client_id in body, no secret. Confidential (Web App / Automated App/bot): `Authorization: Basic base64(client_id:client_secret)`; client_id not needed in body then. xurl/MCP page: X rejects client_secret_post - use Basic only.
- Access token: 2 hours (expires_in 7200). Refresh token only if scope `offline.access`. Refresh: grant_type=refresh_token, refresh_token, client_id (public) or Basic header. Refresh tokens ROTATE: "always save the newest one" (llms-full.txt, ads-MCP page) and are "valid ~6 months and single-use; each refresh returns a new one" (token-exchange page). Persist new refresh token atomically.
- X keeps a single live OAuth grant per (app,user); logging in from second client revokes first's tokens (llms-full.txt).
- Redirect URI: exact match required. Docs register http://localhost:8080/callback (xurl) and http://127.0.0.1:8080/callback for Grok Build ("must be 127.0.0.1, not localhost" when registered that way) -> loopback http is allowed; register exactly what you will send, with port. Wildcard/random ports UNVERIFIED (assume exact match incl. port -> use fixed port).
- Max scopes: no limit documented (UNVERIFIED). Scope list (docs): tweet.read tweet.write tweet.moderate.write users.email users.read follows.read follows.write offline.access space.read mute.read mute.write like.read like.write list.read list.write block.read block.write bookmark.read bookmark.write dm.read dm.write media.write broadcast.read broadcast.write (openapi adds developer.read/write). Docs page example scope "account.follows.*" is a typo; use follows.*.
- Endpoint scopes from OpenAPI: create post tweet.write+users.read+tweet.read; users/me tweet.read+users.read; bookmarks GET bookmark.read+users.read+tweet.read (user token only, no bearer); bookmark POST +bookmark.write; follow/unfollow follows.write+users.read+tweet.read; dm_events dm.read+tweet.read+users.read; media upload media.write; home timeline tweet.read+users.read (user only); liked_tweets like.read.
- Also new: token-exchange grant (urn:ietf:params:oauth:grant-type:token-exchange) to convert OAuth1.0a tokens (changelog 2026-09-21).

## 5. Media upload v2  https://docs.x.com/x-api/media/quickstart/media-upload-chunked.md , best-practices.md , openapi
- Simple: POST /2/media/upload, JSON (media base64 string) or multipart/form-data (raw bytes). Required: media, media_category (enum tweet_image, tweet_video, tweet_gif, dm_image, dm_video, dm_gif, subtitles); optional additional_owners. Scope media.write. Docs: videos should always use chunked.
- Chunked (JSON for init, multipart or JSON for append):
  1. POST /2/media/upload/initialize JSON {media_type (mime enum e.g. video/mp4,image/jpeg,image/png,image/gif,image/webp...), total_bytes (<=16 GiB = 17179869184), media_category (also amplify_video), additional_owners[], shared} -> {"data":{"id","media_key","expires_after_secs":86400}}
  2. POST /2/media/upload/{id}/append multipart: segment_index (0..9999), media (binary); keep chunks <=5MB (server max 8MB)
  3. POST /2/media/upload/{id}/finalize (no body) -> data.processing_info {state, check_after_secs} if async
  4. GET /2/media/upload?command=STATUS&media_id=... until succeeded/failed
  - Old command=INIT/APPEND/FINALIZE on POST /2/media/upload = previous protocol, do not use (changelog 2026-09-01).
- Limits (follow authed user's Premium status, not API plan): image 5MB, GIF 15MB, post video 8GB/20min (Premium 16GB/125min); DM video 512MB/140s (Premium 1GB/10min). Category default if omitted: tweet_* by content type. Max per post: 4 photos OR 1 GIF OR 1 video. Wrong category (DM on post) = upload ok, post fails. Post video too long -> 403 "This user is not allowed to post a video longer than N minutes."
- Attach: POST /2/tweets {"text":"..","media":{"media_ids":["..."]}} (media_ids 1..4, strings ^[0-9]{1,19}$; also tagged_user_ids<=10, title, description, preview_media_id...). Use string ids.
- v1.1 upload.twitter.com: docs say "X API v1.1 (Legacy) ... limited support; Some media upload endpoints still available" (about-x-api.md); no explicit deprecation date found -> deprecation UNVERIFIED; use v2.
- Alt text: POST /2/media/metadata ($0.005).

## 6. DMs
- v2 /2/dm_* endpoints are current but cover the LEGACY UNENCRYPTED DM system ("Legacy DM events pertain to the legacy, unencrypted DM system", XAA docs). Separate X Chat API (encrypted, E2E; tag `Chat`) under /2/chat/*: conversations, events, send message, public keys, group, media. Requires client-side crypto via Chat XDK (keys, signing, action_signatures, secure key backup). https://docs.x.com/xchat/introduction.md , https://docs.x.com/xchat/getting-started.md
- Same scopes dm.read/dm.write for Chat. Whether /2/dm_events ever returns encrypted-chat messages: UNVERIFIED (docs only say legacy). Treat encrypted chats as unreadable via dm_events.
- dm_events lookup: events only from last 30 days; types MessageCreate, ParticipantsJoin, ParticipantsLeave; since 2025-06-03 MessageCreate no longer carries participant_ids. dm_events max_results 1..100 (default 100), pagination_token. https://docs.x.com/x-api/direct-messages/lookup/introduction.md
- Send: POST /2/dm_conversations/with/{participant_id}/messages {"text": ...} -> {data:{dm_conversation_id, dm_event_id}}. Cost $0.015/send, $0.01/event read; 15 req/15min.
- Webhook/XAA events dm.* and chat.* ($0.01 per received).

## 7. Changelog 2025-2026 relevant items (https://docs.x.com/changelog.md)
- 2025-01-16 / 04-30: v2 media upload + dedicated chunked endpoints. 2026-09-01: chunked guide now v2 paths; limits documented.
- 2025-06-03: DM events participant_ids change.
- 2025-08-22: like/follow removed from Free. 2026-04-16: following/likes/quote-posts removed from ALL self-serve tiers; Owned Reads $0.001; POST /2/tweets $0.015, with URL $0.20.
- 2025-10-03: edit post via POST with edit_options.previous_post_id (Premium, own post, <1h).
- 2025-10-20 pay-per-use pilot; 2026-02-06 official launch; 2026-10-02 free credit incentives.
- 2026-01-19: min_likes/min_replies/min_reposts deprecated on search; 2026-05-04: search migrated to new index (fewer 503s), operators min_* re-added, retweets no longer returned by keyword search. (conflicting entries; test live.)
- 2026-02-23: programmatic replies only if author summoned replier.
- 2026-06-03: paid_partnership post field. 2026-06-11: Articles draft/publish endpoints. 2025-07-28 share_with_followers. 2025-11-19 news endpoints. 2025-11-03 XDK Python/TS (pip install xdk). 2025-12-23 Playground (local mock server). 2025-04-03 email via OAuth2 (users.email).
- 2026-03: XAA legacy DM events; X Chat API exists (xchat/*).

## 8. Hosted official X MCP (competitor)  https://docs.x.com/tools/mcp.md , https://docs.x.com/tools/xurl.md
- X MCP at https://api.x.com/mcp (Streamable HTTP, serverInfo xmcp) + Docs MCP https://docs.x.com/mcp. Tools: fetch posts, likers/reposters/quoters, recent counts, full-archive search, user search, news search, user lookup/posts/timeline/mentions, bookmarks (list/add/remove/folders), trends by WOEID, news, Articles (draft+publish). Auth: app-only Bearer header (read-only, no bridge) or `xurl mcp` stdio bridge (npx @xdevplatform/xurl mcp https://api.x.com/mcp) doing OAuth2 PKCE with CLIENT_ID/CLIENT_SECRET, redirect http://localhost:8080/callback, auto-refresh. Not covered (per doc list): posting regular tweets, DMs, follow, media. Open source xmcp: github.com/xdevplatform/xmcp. xurl: curl-like Go CLI (xdevplatform/xurl), `xurl auth oauth2`, tokens in ~/.xurl, shortcuts (user, search, post), SKILL.md for agents.

## 9. OpenAPI (v2.169)
- Unfollow: DELETE /2/users/{source_user_id}/following/{target_user_id} (op unfollowUser; scopes tweet.read follows.write users.read). Follow: POST /2/users/{id}/following (FollowUserRequest).
- POST /2/tweets (createPosts), application/json, NO required top-level fields (text optional if media). Properties: text, reply{in_reply_to_tweet_id (req), exclude_reply_user_ids[], auto_populate_reply_metadata}, quote_tweet_id, media{media_ids(1-4, req), tagged_user_ids(<=10), title, description, preview_media_id, call_to_actions, embeddable}, poll{options(2-4 x 1-25 chars), duration_minutes(5-10080), reply_settings}, reply_settings (following|mentionedUsers|subscribers|verified), geo, edit_options{previous_post_id}, community_id, share_with_followers, for_super_followers_only, nullcast, paid_partnership, made_with_ai, card_uri, direct_message_deep_link. Response 201.
- Pagination: all use `pagination_token` request param (value from response meta.next_token / previous_token). search/recent & search/all ALSO accept `next_token` param (alias) plus pagination_token.
  - search/recent: max_results 10..100 (default 10); params query(req), start_time,end_time,since_id,until_id,sort_order
  - search/all: max_results 10..500 (default 10)
  - users/{id}/tweets: max_results 5..100; exclude[] (retweets,replies), since_id etc.
  - users/{id}/mentions: 5..100
  - users/{id}/timelines/reverse_chronological: 1..100
  - bookmarks: max_results 1..100 (no time filters)
  - followers/following: 1..1000
  - dm_events: 1..100 default 100
