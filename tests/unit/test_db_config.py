from __future__ import annotations

from app.config import Settings


def test_database_url_redacted_masks_password(tmp_path) -> None:
    settings = Settings(
        app_env="test",
        database_url="postgresql://user:super-secret@db.example:5432/fmm",
        jwt_secret="test-secret-0123456789-0123456789",
        model_dir=tmp_path / "models",
        data_dir=tmp_path / "data",
        log_dir=tmp_path / "logs",
    )
    redacted = settings.database_url_redacted
    assert "super-secret" not in redacted
    assert "user:***@db.example:5432/fmm" in redacted
