from frontend.api_client import FmmApiClient


def test_rebuild_knowledge_uses_longer_timeout(monkeypatch):
    captured = {}

    def fake_request(self, method, path, **kwargs):
        captured.update(method=method, path=path, **kwargs)
        return {}

    monkeypatch.setattr(FmmApiClient, "_request", fake_request)

    client = FmmApiClient("http://127.0.0.1:8000")
    client.rebuild_knowledge("version-id", approve=True)

    assert captured == {
        "method": "POST",
        "path": "/knowledge/versions/version-id/rebuild",
        "params": {"approve": "true"},
        "timeout": 180.0,
    }
