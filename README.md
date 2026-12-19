# youtube-transcript-mcp

Container image that exposes [jkawamoto/mcp-youtube-transcript](https://github.com/jkawamoto/mcp-youtube-transcript)
over **Streamable HTTP** using [mcp-proxy](https://github.com/sparfenyuk/mcp-proxy).

The upstream project only speaks stdio. This repo installs the upstream server at build time, pinned to an upstream release tag, and wraps it with `mcp-proxy`.

## Image

`ghcr.io/bestonephoenix/youtube-transcript-mcp:latest`

- Streamable HTTP: `http://<container>:8000/mcp`
- Health: `http://<container>:8000/healthz`
- Allowed Host headers: `youtube-transcript-mcp:8000`, `127.0.0.1:8000`
- Tools: `get_transcript`, `get_timed_transcript`, `get_video_info`, `get_available_languages`

## Updates

`.github/workflows/ghcr-release.yml` runs every 6 hours, resolves the latest upstream release tag, builds it with `YT_REF=<tag>`, pushes `:<version>` and `:latest` to GHCR, and creates a matching release in this repo. It can also be triggered manually:

```bash
gh workflow run ghcr-release.yml
# or a specific upstream tag:
gh workflow run ghcr-release.yml -f tag=v0.8.5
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
