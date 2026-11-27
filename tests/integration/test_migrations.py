from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import psycopg
import pytest

from app.db.migrate import MigrationError, apply_migrations, migration_status

pytestmark = pytest.mark.integration

REQUIRED_TABLES = {
    "schema_migrations",
    "roles",
    "users",
    "user_roles",
    "api_tokens",
    "audit_log",
    "documents",
    "document_versions",
    "document_pages",
    "document_chunks",
    "vision_runs",
    "chat_sessions",
    "chat_messages",
    "app_settings",
    "ingestion_jobs",
    "job_checkpoints",
    "request_logs",
    "knowledge_entities",
    "knowledge_relationships",
    "workflows",
    "workflow_steps",
    "visual_references",
    "knowledge_rules",
    "knowledge_sources",
    "knowledge_conflicts",
    "page_markdown",
    "chat_responses",
    "response_sources",
    "feedback",
    "unanswered_questions",
    "vision_evaluations",
    "eval_set",
    "eval_results",
}


def test_required_extensions_are_installed(database_url: str, migrated_db: bool) -> None:
    with psycopg.connect(database_url) as conn:
        rows = conn.execute("SELECT extname FROM pg_extension").fetchall()
    extensions = {row[0] for row in rows}
    assert {"plpgsql", "vector"} <= extensions


def test_core_tables_exist(database_url: str, migrated_db: bool) -> None:
    with psycopg.connect(database_url) as conn:
        rows = conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"
        ).fetchall()
    tables = {row[0] for row in rows}
    missing = REQUIRED_TABLES - tables
    assert not missing, f"Missing tables: {sorted(missing)}"


def test_default_roles_are_seeded(database_url: str, migrated_db: bool) -> None:
    with psycopg.connect(database_url) as conn:
        rows = conn.execute("SELECT role_code FROM roles ORDER BY role_code").fetchall()
    assert [row[0] for row in rows] == ["admin", "user"]


def test_all_migrations_are_applied(database_url: str, migrated_db: bool) -> None:
    with psycopg.connect(database_url, autocommit=True) as conn:
        status = migration_status(conn)
    assert status["applied"], "No migrations were applied"
    assert status["pending"] == [], f"Pending migrations: {status['pending']}"


def test_migrations_are_idempotent(database_url: str, migrated_db: bool) -> None:
    with psycopg.connect(database_url, autocommit=True) as conn:
        applied = apply_migrations(conn)
    assert applied == []


def test_checksum_mismatch_is_detected(tmp_path: Path, database_url: str, migrated_db: bool) -> None:
    from app.db.migrate import MIGRATIONS_DIR

    temp_dir = tmp_path / "migrations"
    shutil.copytree(MIGRATIONS_DIR, temp_dir)
    fake = temp_dir / "9999_test.sql"
    fake.write_text("SELECT 1;\n", encoding="utf-8")
    checksum = hashlib.sha256(fake.read_bytes()).hexdigest()
    with psycopg.connect(database_url, autocommit=True) as conn:
        conn.execute(
            "INSERT INTO schema_migrations (version, checksum) VALUES (%s, %s) "
            "ON CONFLICT (version) DO UPDATE SET checksum = EXCLUDED.checksum",
            (fake.name, "bad-checksum"),
        )
        try:
            with pytest.raises(MigrationError, match="checksum"):
                migration_status(conn, migrations_dir=temp_dir)
                apply_migrations(conn, migrations_dir=temp_dir)
        finally:
            conn.execute("DELETE FROM schema_migrations WHERE version = %s", (fake.name,))
    fake.unlink(missing_ok=True)
    assert checksum


def test_concurrent_migration_apply_is_safe(tmp_path: Path, database_url: str, migrated_db: bool) -> None:
    # Verify lock-protected apply is safe by running apply concurrently; no new
    # migrations should be applied and no errors should occur.
    import concurrent.futures

    def _run() -> list[str]:
        with psycopg.connect(database_url, autocommit=True) as conn:
            return apply_migrations(conn)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(lambda _: _run(), range(2)))
    assert all(r == [] for r in results)
