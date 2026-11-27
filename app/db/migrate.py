"""SQL migration runner.

Migrations are plain, ordered `.sql` files tracked in `schema_migrations`.
Production tables are never created by ad-hoc application startup logic.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import psycopg

from app.config import get_settings
from app.logging_conf import configure_logging, get_logger

logger = get_logger(__name__)

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"
_SCHEMA_MIGRATIONS_DDL = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version     TEXT PRIMARY KEY,
    checksum    TEXT NOT NULL,
    applied_at  TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""
_ADVISORY_LOCK_KEY = 0x464D4D  # "FMM"


class MigrationError(RuntimeError):
    pass


def migration_files(migrations_dir: Path = MIGRATIONS_DIR) -> list[Path]:
    return sorted(migrations_dir.glob("*.sql"), key=lambda path: path.name)


def _checksum(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_schema_migrations_table(conn: psycopg.Connection) -> None:
    conn.execute(_SCHEMA_MIGRATIONS_DDL)


def applied_versions(conn: psycopg.Connection) -> dict[str, str]:
    ensure_schema_migrations_table(conn)
    rows = conn.execute("SELECT version, checksum FROM schema_migrations").fetchall()
    return {row[0]: row[1] for row in rows}


def migration_status(conn: psycopg.Connection, migrations_dir: Path = MIGRATIONS_DIR) -> dict:
    applied = applied_versions(conn)
    files = migration_files(migrations_dir)
    checksum_mismatches = [
        path.name
        for path in files
        if path.name in applied and applied[path.name] != _checksum(path)
    ]
    return {
        "applied": [path.name for path in files if path.name in applied],
        "pending": [path.name for path in files if path.name not in applied],
        "checksum_mismatches": checksum_mismatches,
    }


def apply_migrations(
    conn: psycopg.Connection,
    migrations_dir: Path = MIGRATIONS_DIR,
) -> list[str]:
    """Apply pending migrations. Returns newly applied versions.

    Raises `MigrationError` if an already-applied migration was modified.
    Uses a PostgreSQL advisory lock so concurrent callers cannot apply the same
    migration set simultaneously.
    """
    ensure_schema_migrations_table(conn)
    conn.execute("SELECT pg_advisory_lock(%s)", (_ADVISORY_LOCK_KEY,))
    applied_now: list[str] = []
    try:
        applied = applied_versions(conn)
        for path in migration_files(migrations_dir):
            checksum = _checksum(path)
            if path.name in applied:
                if applied[path.name] != checksum:
                    raise MigrationError(
                        f"Migration {path.name} was modified after being applied. "
                        "Do not edit applied migrations; add a new migration instead."
                    )
                continue
            sql = path.read_text(encoding="utf-8")
            with conn.transaction():
                conn.execute(sql)
                conn.execute(
                    "INSERT INTO schema_migrations (version, checksum) VALUES (%s, %s)",
                    (path.name, checksum),
                )
            logger.info("migration_applied", migration=path.name)
            applied_now.append(path.name)
    finally:
        conn.execute("SELECT pg_advisory_unlock(%s)", (_ADVISORY_LOCK_KEY,))
    return applied_now


def verify_migrations(database_url: str, migrations_dir: Path = MIGRATIONS_DIR) -> dict:
    with psycopg.connect(database_url, autocommit=True) as conn:
        status = migration_status(conn, migrations_dir=migrations_dir)
        ext = conn.execute(
            "SELECT 1 FROM pg_extension WHERE extname = 'vector'"
        ).fetchone()
    status["pgvector"] = ext is not None
    status["ready"] = bool(status["pgvector"]) and not status["pending"] and not status["checksum_mismatches"]
    return status


def _redact_db_target(database_url: str) -> str:
    from urllib.parse import urlsplit, urlunsplit

    try:
        parts = urlsplit(database_url)
    except Exception:  # noqa: BLE001
        return "<invalid DATABASE_URL>"
    host = parts.hostname or ""
    if parts.port:
        host = f"{host}:{parts.port}"
    if parts.username:
        host = f"{parts.username}:***@{host}"
    return urlunsplit((parts.scheme, host, parts.path or "", "", ""))


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply FMM database migrations")
    parser.add_argument("--status", action="store_true", help="Show migration status only")
    parser.add_argument(
        "--database-url",
        default=None,
        help="Override DATABASE_URL from config/.env for this command only",
    )
    args = parser.parse_args(argv)
    settings = get_settings()
    configure_logging(settings.log_level, json_logs=False)
    database_url = args.database_url or settings.database_url
    try:
        with psycopg.connect(database_url, autocommit=True) as conn:
            if args.status:
                status = migration_status(conn)
                ext = conn.execute(
                    "SELECT 1 FROM pg_extension WHERE extname = 'vector'"
                ).fetchone()
                print(f"database: {_redact_db_target(database_url)}")
                print(f"pgvector: {'installed' if ext else 'missing'}")
                print("applied:", *status["applied"], sep="\n  ")
                print("pending:", *status["pending"], sep="\n  ")
                if status["checksum_mismatches"]:
                    print("checksum_mismatches:", *status["checksum_mismatches"], sep="\n  ")
                    return 1
                return 0
            applied = apply_migrations(conn)
            if applied:
                print("Applied migrations:", *applied, sep="\n  ")
            else:
                print("No pending migrations.")
        return 0
    except (psycopg.Error, MigrationError) as exc:
        print(f"Migration failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(_main())
