# Single-process Streamable HTTP wrapper for jkawamoto/mcp-youtube-transcript.
# Serves /mcp and /healthz directly on :8000 without mcp-proxy.
FROM ghcr.io/astral-sh/uv:python3.13-alpine AS builder

ARG YT_REF=v0.8.6
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

RUN apk add --no-cache git ca-certificates

# Install upstream package into an isolated venv at build time, pinned to YT_REF.
RUN uv venv /opt/venv \
    && uv pip install --no-cache --python /opt/venv/bin/python \
       "mcp-youtube-transcript @ git+https://github.com/jkawamoto/mcp-youtube-transcript@${YT_REF}"

FROM python:3.13-alpine

COPY --from=builder /opt/venv /opt/venv
COPY server.py /app/server.py

ENV PATH="/opt/venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

LABEL org.opencontainers.image.source="https://github.com/bestonephoenix/youtube-transcript-mcp" \
      org.opencontainers.image.description="Single-process Streamable HTTP server for YouTube transcript MCP tools"

WORKDIR /app
EXPOSE 8000
CMD ["python", "/app/server.py"]
