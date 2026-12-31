"""Single-process Streamable HTTP entrypoint for mcp-youtube-transcript.

Replaces mcp-proxy so the container runs one Python process instead of two
(proxy + stdio child), reducing idle memory usage while still installing the
upstream package from YT_REF at build time.
"""

from __future__ import annotations

import logging
import os

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from starlette.requests import Request
from starlette.responses import Response

from mcp_youtube_transcript import server as create_mcp_server


def _env_list(name: str, default: list[str]) -> list[str]:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_optional_float(name: str, default: float | None) -> float | None:
    raw = os.environ.get(name)
    if raw is None:
        return default
    cleaned = raw.strip().lower()
    if cleaned in {"", "none", "0"}:
        return None
    return float(cleaned)


def _env_optional_int(name: str, default: int | None) -> int | None:
    raw = os.environ.get(name)
    if raw is None:
        return default
    cleaned = raw.strip().lower()
    if cleaned in {"", "none"}:
        return None
    return int(cleaned)


def main() -> None:
    log_level = os.environ.get("LOG_LEVEL", "info").lower()
    logging.basicConfig(level=getattr(logging, log_level.upper(), logging.INFO))

    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8000"))

    allowed_hosts = _env_list(
        "ALLOWED_HOSTS",
        ["youtube-transcript-mcp:8000", "127.0.0.1:8000"],
    )
    allowed_origins = _env_list(
        "ALLOWED_ORIGINS",
        [f"http://{entry}" for entry in allowed_hosts],
    )

    stateless_http = _env_bool("STATELESS_HTTP", default=False)
    session_idle_timeout = None if stateless_http else _env_optional_float("SESSION_IDLE_TIMEOUT", 300.0)
    max_sessions = None if stateless_http else _env_optional_int("MAX_SESSIONS", 20)

    response_limit = int(os.environ.get("RESPONSE_LIMIT", "50000"))

    mcp = create_mcp_server(
        response_limit=response_limit,
        webshare_proxy_username=os.environ.get("WEBSHARE_PROXY_USERNAME") or None,
        webshare_proxy_password=os.environ.get("WEBSHARE_PROXY_PASSWORD") or None,
        scrapingant_api_token=os.environ.get("SCRAPINGANT_API_TOKEN") or None,
        http_proxy=os.environ.get("HTTP_PROXY") or None,
        https_proxy=os.environ.get("HTTPS_PROXY") or None,
    )

    @mcp.custom_route("/healthz", methods=["GET", "HEAD"])
    async def healthz(_: Request) -> Response:
        return Response(status_code=204)

    app = mcp.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=stateless_http,
        session_idle_timeout=session_idle_timeout,
        max_sessions=max_sessions,
        transport_security=TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=allowed_hosts,
            allowed_origins=allowed_origins,
        ),
        host=host,
    )

    uvicorn.run(app, host=host, port=port, log_level=log_level)


if __name__ == "__main__":
    main()
