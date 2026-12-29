# API v1

Start Uvicorn as described in the root README. GET /docs opens interactive
documentation. GET /openapi.json describes the installed version. Send UTF-8
JSON with Content-Length for POST. Configure authentication per SECURITY.md.

| Method and path | Input |
|---|---|
| GET /health | No parameters |
| GET /v1/terms | q, category, limit (1–100), offset. Unpaged by default |
| GET /v1/pratyahara | start and it_marker, for example इ and क् |
| POST /v1/verify | {"text":"देव"} |
| POST /v1/tokenize | {"text":"क्ष"} |
| POST /v1/sandhi/apply | {"left":"च","right":"एव"} |
| POST /v1/sandhi/split | {"word":"चैव","top_k":5} |

The body limit is 65,536 bytes. Text accepts 10,000 code points and words
accept 200. Check 401 for authentication and 400, 411, 413, 414 or 422 for
input errors. Pass dvivacana=true for a known dual. Use mode=svara for
isolated vowels. The MCP server exposes the six linguistic operations locally.

Run `node clients/javascript/smoke.mjs` against the default local server
(Node 20+). Set LIPI_TOKEN for an authenticated test. Use the Kotlin interface
with Retrofit and Gson, an HTTPS base URL ending in /, Android INTERNET
permission and a bearer interceptor. Swift requires URLSession and iOS 15+
or macOS 12+. Both native clients are samples awaiting device verification.
