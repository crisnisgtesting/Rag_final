from __future__ import annotations

import json

import pytest

from app.vision.base import VisionConfigurationError
from app.vision.databricks_auth import clear_databricks_token_cache
from app.vision.factory import (
    ALLOWED_PROVIDERS,
    build_provider,
    provider_summaries,
)


def test_unknown_provider_is_rejected(settings) -> None:
    with pytest.raises(VisionConfigurationError):
        build_provider("does-not-exist", settings)


def test_gemini_without_credentials_is_rejected(settings) -> None:
    with pytest.raises(VisionConfigurationError):
        build_provider("gemini", settings)


def test_fake_provider_is_available_in_tests(settings) -> None:
    provider = build_provider("fake", settings)
    assert provider.model_name == "fake-vision-model"


def test_allowed_providers_are_exactly_the_three(settings) -> None:
    assert ALLOWED_PROVIDERS == ("qwen", "gemini", "databricks")


def test_provider_summaries_never_expose_secrets(tmp_path) -> None:
    from app.config import Settings

    settings = Settings(
        _env_file=None,
        app_env="test",
        jwt_secret="test-secret-0123456789-0123456789",
        gemini_api_key="super-secret-gemini-key",
        gemini_vision_model="gemini-2.0-flash",
        qwen_vision_api_key="super-secret-qwen-key",
        databricks_host="https://example.databricks.com",
        databricks_token="super-secret-databricks-token",
        databricks_client_secret="super-secret-databricks-client-secret",
        databricks_vision_endpoint="my-endpoint",
        model_dir=tmp_path / "models",
        data_dir=tmp_path / "data",
        log_dir=tmp_path / "logs",
    )
    summaries = provider_summaries(settings, active_provider="gemini")
    serialized = json.dumps(summaries)
    assert "super-secret" not in serialized
    assert sum(1 for item in summaries if item["is_active"]) == 1
    gemini = next(item for item in summaries if item["provider"] == "gemini")
    assert gemini["configured"] is True
    assert gemini["credential_configured"] is True
    databricks = next(item for item in summaries if item["provider"] == "databricks")
    assert databricks["configured"] is True
    assert databricks["credential_configured"] is True


@pytest.mark.anyio
async def test_databricks_oauth_client_credentials(monkeypatch, tmp_path) -> None:
    from app.config import Settings
    from app.vision.databricks_auth import get_databricks_bearer_token

    clear_databricks_token_cache()
    calls: list[dict] = []

    class FakeResponse:
        status_code = 200
        text = '{"access_token":"oauth-token","expires_in":3600}'

        def json(self):
            return {"access_token": "oauth-token", "expires_in": 3600}

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            calls.append({"client_kwargs": kwargs})

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url, data=None, headers=None, auth=None, **kwargs):
            calls.append({"url": url, "data": data, "headers": headers, "auth": auth})
            return FakeResponse()

    monkeypatch.setattr("app.vision.databricks_auth.httpx.AsyncClient", FakeAsyncClient)
    settings = Settings(
        _env_file=None,
        app_env="test",
        jwt_secret="test-secret-0123456789-0123456789",
        databricks_host="https://example.databricks.com",
        databricks_client_id="cid",
        databricks_client_secret="csecret",
        databricks_vision_endpoint="my-endpoint",
        model_dir=tmp_path / "models",
        data_dir=tmp_path / "data",
        log_dir=tmp_path / "logs",
    )

    token1 = await get_databricks_bearer_token(settings)
    token2 = await get_databricks_bearer_token(settings)

    assert token1 == "oauth-token"
    assert token2 == "oauth-token"
    # one client init + one token POST (second call cached)
    post_calls = [c for c in calls if "url" in c]
    client_calls = [c for c in calls if "client_kwargs" in c]
    assert len(post_calls) == 1
    assert post_calls[0]["url"] == "https://example.databricks.com/oidc/v1/token"
    assert post_calls[0]["data"]["grant_type"] == "client_credentials"
    assert post_calls[0]["data"]["scope"] == "model-serving"
    assert post_calls[0]["auth"] == ("cid", "csecret")
    assert client_calls[0]["client_kwargs"].get("trust_env") is False
    clear_databricks_token_cache()
