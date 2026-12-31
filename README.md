# youtube-transcript-mcp

[![GHCR release](https://github.com/bestonephoenix/youtube-transcript-mcp/actions/workflows/ghcr-release.yml/badge.svg)](https://github.com/bestonephoenix/youtube-transcript-mcp/actions/workflows/ghcr-release.yml)

Container image that exposes [jkawamoto/mcp-youtube-transcript](https://github.com/jkawamoto/mcp-youtube-transcript)
over **Streamable HTTP** in a single Python process on Alpine Linux.

The upstream project only ships a stdio CLI, so this repo installs the upstream package at build time (pinned to an upstream release tag) and serves its `MCPServer` directly via Streamable HTTP (`server.py`) without running a separate `mcp-proxy` process. *(Because `server.py` calls upstream's `server(...)` function directly, a future upstream signature change may require a small wrapper update — the workflow smoke test catches this before pushing.)*

## Image

`ghcr.io/bestonephoenix/youtube-transcript-mcp:latest`

- Streamable HTTP: `http://<container>:8000/mcp`
- Health: `http://<container>:8000/healthz` (returns `204`)
- Allowed Host headers: `youtube-transcript-mcp:8000`, `127.0.0.1:8000`
- Tools: `get_transcript`, `get_timed_transcript`, `get_video_info`, `get_available_languages`

### Environment variables

| Variable | Default | Description |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | Bind address |
| `PORT` | `8000` | Listen port |
| `ALLOWED_HOSTS` | `youtube-transcript-mcp:8000,127.0.0.1:8000` | Comma-separated allowed `Host` headers |
| `ALLOWED_ORIGINS` | `http://<host>` for each entry in `ALLOWED_HOSTS` | Comma-separated allowed `Origin` headers |
| `STATELESS_HTTP` | `false` | Set `true` for stateless Streamable HTTP mode |
| `SESSION_IDLE_TIMEOUT` | `300` | Idle session timeout in seconds (`0` or `none` disables) |
| `MAX_SESSIONS` | `20` | Maximum concurrent stateful sessions (`none` disables) |
| `RESPONSE_LIMIT` | `50000` | Maximum characters per response (negative disables pagination) |
| `LOG_LEVEL` | `info` | Uvicorn/Python log level |
| `WEBSHARE_PROXY_USERNAME` | — | Optional Webshare proxy username |
| `WEBSHARE_PROXY_PASSWORD` | — | Optional Webshare proxy password |
| `SCRAPINGANT_API_TOKEN` | — | Optional ScrapingAnt API token |
| `HTTP_PROXY` / `HTTPS_PROXY` | — | Optional HTTP/HTTPS proxy URL |

## Updates

`.github/workflows/ghcr-release.yml` runs every 6 hours, resolves the latest upstream release tag, builds it with `YT_REF=<tag>`, smoke-tests `/healthz` and `/mcp` (`initialize` + `tools/list`), and only then pushes `:<version>` and `:latest` to GHCR and creates a matching release (including the upstream release notes).

If a build or smoke test fails, `:latest` is not updated and the workflow opens (or updates) a single `upstream-breakage` GitHub issue with a link to the failing run; it closes automatically on the next successful publish.

It can also be triggered manually:

```bash
gh workflow run ghcr-release.yml
# or a specific upstream tag:
gh workflow run ghcr-release.yml -f tag=v0.8.6
```

## Compose example

```yaml
services:
  youtube-transcript-mcp:
    image: ghcr.io/bestonephoenix/youtube-transcript-mcp:latest
    container_name: youtube-transcript-mcp
    restart: unless-stopped
    networks:
      - openwui
      - hermes-net

networks:
  openwui:
    external: true
  hermes-net:
    external: true
```
