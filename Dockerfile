# HTTP wrapper for jkawamoto/mcp-youtube-transcript.
# mcp-proxy exposes the upstream stdio server over Streamable HTTP at :8000/mcp.
FROM ghcr.io/sparfenyuk/mcp-proxy:v0.15.2-debian

ARG YT_REF=v0.8.5

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install the upstream stdio server at build time, pinned to YT_REF.
RUN uv tool install --from "git+https://github.com/jkawamoto/mcp-youtube-transcript@${YT_REF}" mcp-youtube-transcript

ENV PATH="/root/.local/bin:${PATH}"

LABEL org.opencontainers.image.source="https://github.com/bestonephoenix/youtube-transcript-mcp" \
      org.opencontainers.image.description="MCP proxy exposing YouTube transcript tools over Streamable HTTP"

EXPOSE 8000
CMD ["--host=0.0.0.0", "--port=8000", \
     "--allowed-host", "youtube-transcript-mcp:8000", \
     "--allowed-host", "127.0.0.1:8000", \
     "--", "mcp-youtube-transcript"]
