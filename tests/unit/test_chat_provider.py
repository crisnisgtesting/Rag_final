from __future__ import annotations

import pytest

from app.chat.provider import (
    ChatConfigurationError,
    DatabricksChatProvider,
    build_chat_provider,
)
from app.config import Settings


def _settings(tmp_path, **overrides):
    base = dict(
        _env_file=None,
        app_env="test",
        jwt_secret="test-secret-0123456789-0123456789",
        model_dir=tmp_path / "models",
        data_dir=tmp_path / "data",
        log_dir=tmp_path / "logs",
    )
    base.update(overrides)
    return Settings(**base)


def test_build_databricks_chat_provider(tmp_path) -> None:
    settings = _settings(
        tmp_path,
        chat_provider="databricks",
        databricks_host="https://example.databricks.com",
        databricks_token="token",
        databricks_vision_endpoint="my-endpoint",
    )
    provider = build_chat_provider(settings)
    assert isinstance(provider, DatabricksChatProvider)
    assert provider.model_name == "my-endpoint"


def test_databricks_chat_requires_auth(tmp_path) -> None:
    settings = _settings(
        tmp_path,
        chat_provider="databricks",
        databricks_host="https://example.databricks.com",
        databricks_vision_endpoint="my-endpoint",
    )
    with pytest.raises(ChatConfigurationError):
        DatabricksChatProvider(settings)


@pytest.mark.anyio
async def test_databricks_chat_complete(monkeypatch, tmp_path) -> None:
    settings = _settings(
        tmp_path,
        chat_provider="databricks",
        databricks_host="https://example.databricks.com",
        databricks_client_id="cid",
        databricks_client_secret="csecret",
        databricks_chat_endpoint="chat-endpoint",
    )
    provider = DatabricksChatProvider(settings)
    captured = {}

    async def fake_token(_settings, timeout=60.0):
        return "oauth-token"

    class FakeResponse:
        def json(self):
            return {
                "choices": [{"message": {"content": "hello from databricks"}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 2, "total_tokens": 3},
            }

    async def fake_request(**kwargs):
        captured.update(kwargs)
        return FakeResponse()

    monkeypatch.setattr("app.chat.provider.get_databricks_bearer_token", fake_token)
    monkeypatch.setattr("app.chat.provider.request_with_retry", fake_request)

    result = await provider.complete(
        system="sys",
        messages=[{"role": "user", "content": "hi"}],
        temperature=0.1,
        max_tokens=128,
    )

    assert result.content == "hello from databricks"
    assert result.provider == "databricks"
    assert result.model == "chat-endpoint"
    assert captured["url"] == "https://example.databricks.com/serving-endpoints/chat-endpoint/invocations"
    assert captured["headers"]["Authorization"] == "Bearer oauth-token"
    assert captured["json_body"]["messages"][0]["role"] == "system"
