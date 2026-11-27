"""Portable setup/bootstrap for local or remote PostgreSQL.

Usage:
  python scripts/setup.py
  python scripts/setup.py --start-local-db
  python scripts/setup.py --status

It validates config, optionally starts local pgserver, applies pending SQL
migrations to DATABASE_URL from config/.env, and verifies schema readiness.
Never prints secrets.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.config import get_settings  # noqa: E402
from app.db.migrate import apply_migrations, migration_status  # noqa: E402
from app.db.schema import inspect_schema_readiness  # noqa: E402
from app.logging_conf import configure_logging  # noqa: E402


def _start_local_db(pgdata: Path, port: int, database: str) -> None:
    # Local-only convenience; imports pgserver dependency.
    from scripts.dev_db import start

    start(pgdata, port, database)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--start-local-db",
        action="store_true",
        help="Start local pgserver (dev only) before connecting to DATABASE_URL",
    )
    parser.add_argument("--pgdata", type=Path, default=REPO_ROOT / ".pgdata")
    parser.add_argument("--local-port", type=int, default=5432)
    parser.add_argument("--local-database", default="fmm_dev")
    parser.add_argument("--status", action="store_true", help="Only report readiness")
    parser.add_argument(
        "--database-url",
        default=None,
        help="Override DATABASE_URL from config/.env for this command only",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    configure_logging(settings.log_level, json_logs=False)
    database_url = (args.database_url or settings.database_url).strip()
    if not database_url:
        print("DATABASE_URL is not configured.", file=sys.stderr)
        return 1

    if args.start_local_db:
        print("Starting local pgserver (development only)...")
        try:
            _start_local_db(args.pgdata.resolve(), args.local_port, args.local_database)
        except Exception as exc:  # noqa: BLE001
            print(f"Failed to start local database: {exc}", file=sys.stderr)
            return 1
        print(
            "Local pgserver started. Ensure config/.env DATABASE_URL points to the "
            "intended local database before continuing."
        )

    redacted = settings.model_copy(update={"database_url": database_url}).database_url_redacted
    print(f"Target database: {redacted}")

    before = inspect_schema_readiness(database_url)
    if before.checksum_mismatches:
        print(before.summary(), file=sys.stderr)
        return 1
    if before.detail and not before.database:
        print(before.summary(), file=sys.stderr)
        return 1
    if not before.pgvector:
        print(before.summary(), file=sys.stderr)
        return 1

    if args.status:
        status = migration_status.__self__ if False else None  # noqa: F841
        print(f"schema_ready: {before.schema_ready}")
        print(f"applied: {len(before.applied)}")
        print(f"pending: {len(before.pending)}")
        for name in before.pending:
            print(f"  - {name}")
        return 0 if before.ok else 1

    try:
        import psycopg

        with psycopg.connect(database_url, autocommit=True) as conn:
            applied = apply_migrations(conn)
    except Exception as exc:  # noqa: BLE001
        print(f"Setup failed: {exc}", file=sys.stderr)
        return 1

    if applied:
        print("Applied migrations:")
        for name in applied:
            print(f"  - {name}")
    else:
        print("No pending migrations.")

    after = inspect_schema_readiness(database_url)
    print(f"schema_ready: {after.schema_ready}")
    print(f"applied: {len(after.applied)} pending: {len(after.pending)}")
    if not after.ok:
        print(after.summary(), file=sys.stderr)
        return 1
    print("Setup complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
