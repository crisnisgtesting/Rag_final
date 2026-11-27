"""Databricks OAuth/client-credentials and static token resolution."""

from __future__ import annotations

import asyncio
import time
from typing import Any

import httpx

from app.config import Settings
from app.vision.base import VisionConfigurationError

_TOKEN_CACHE: dict[str, dict[str, Any]] = {}
_TOKEN_LOCK = asyncio.Lock()
_EXPIRY_SKEW_SECONDS = 60


def _host(settings: Settings) -> str:
    host = (settings.databricks_host or "").strip().rstrip("/")
    if not host:
        raise VisionConfigurationError(
            "Databricks is not fully configured: missing DATABRICKS_HOST",
            provider="databricks",
        )
    return host


def databricks_auth_configured(settings: Settings) -> bool:
    token = (
        settings.databricks_token.get_secret_value()
        if settings.databricks_token is not None
        else ""
    )
    client_secret = (
        settings.databricks_client_secret.get_secret_value()
        if settings.databricks_client_secret is not None
        else ""
    )
    return bool(
        token.strip()
        or ((settings.databricks_client_id or "").strip() and client_secret.strip())
    )


def databricks_auth_mode(settings: Settings) -> str | None:
    token = (
        settings.databricks_token.get_secret_value()
        if settings.databricks_token is not None
        else ""
    )
    if token.strip():
        return "token"
    client_secret = (
        settings.databricks_client_secret.get_secret_value()
        if settings.databricks_client_secret is not None
        else ""
    )
    if (settings.databricks_client_id or "").strip() and client_secret.strip():
        return "oauth_client_credentials"
    return None


async def get_databricks_bearer_token(
    settings: Settings, *, timeout: float = 60.0
) -> str:
    token = (
        settings.databricks_token.get_secret_value()
        if settings.databricks_token is not None
        else ""
    ).strip()
    if token:
        return token

    client_id = (settings.databricks_client_id or "").strip()
    client_secret = (
        settings.databricks_client_secret.get_secret_value()
        if settings.databricks_client_secret is not None
        else ""
    ).strip()
    if not client_id or not client_secret:
        raise VisionConfigurationError(
            "Databricks is not fully configured: provide DATABRICKS_TOKEN or "
            "DATABRICKS_CLIENT_ID and DATABRICKS_CLIENT_SECRET",
            provider="databricks",
        )

    host = _host(settings)
    scope = (settings.databricks_oauth_scope or "model-serving").strip() or "model-serving"
    cache_key = f"{host}|{client_id}|{scope}"
    now = time.time()
    async with _TOKEN_LOCK:
        cached = _TOKEN_CACHE.get(cache_key)
        if cached and float(cached.get("expires_at", 0)) > now + _EXPIRY_SKEW_SECONDS:
            return str(cached["access_token"])

        response = await _request_token(
            host=host,
            client_id=client_id,
            client_secret=client_secret,
            scope=scope,
            timeout=timeout,
            trust_env=bool(settings.databricks_trust_env),
        )
        access_token = str(response.get("access_token") or "").strip()
        if not access_token:
            raise VisionConfigurationError(
                "Databricks token endpoint returned no access_token",
                provider="databricks",
            )
        expires_in = response.get("expires_in", 3600)
        try:
            expires_in_seconds = max(60, int(expires_in))
        except (TypeError, ValueError):
            expires_in_seconds = 3600
        _TOKEN_CACHE[cache_key] = {
            "access_token": access_token,
            "expires_at": now + expires_in_seconds,
        }
        return access_token


async def _request_token(
    *,
    host: str,
    client_id: str,
    client_secret: str,
    scope: str,
    timeout: float,
    trust_env: bool,
) -> dict[str, Any]:
    url = f"{host}/oidc/v1/token"
    try:
        async with httpx.AsyncClient(timeout=timeout, trust_env=trust_env) as client:
            resp = await client.post(
                url,
                auth=(client_id, client_secret),
                data={
                    "grant_type": "client_credentials",
                    "scope": scope,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
    except (httpx.TimeoutException, httpx.TransportError) as exc:
        raise VisionConfigurationError(
            f"Databricks token request failed: {type(exc).__name__}",
            provider="databricks",
        ) from exc

    if resp.status_code >= 400:
        detail = " ".join(resp.text.split())[:300]
        raise VisionConfigurationError(
            f"Databricks token request failed with HTTP {resp.status_code}: {detail}",
            provider="databricks",
        )
    try:
        body = resp.json()
    except ValueError as exc:
        raise VisionConfigurationError(
            "Databricks token response was not valid JSON",
            provider="databricks",
        ) from exc
    if not isinstance(body, dict):
        raise VisionConfigurationError(
            "Databricks token response had unexpected structure",
            provider="databricks",
        )
    return body


def clear_databricks_token_cache() -> None:
    _TOKEN_CACHE.clear()
