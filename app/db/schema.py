"""Database schema readiness checks.

Readiness is used by setup, startup guards, and health probes. It never logs or
returns credentials.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import psycopg

from app.config import Settings
from app.db.migrate import migration_status


class SchemaNotReadyError(RuntimeError):
    def __init__(self, status: SchemaReadiness) -> None:
        self.status = status
        super().__init__(status.summary())


@dataclass
class SchemaReadiness:
    ok: bool
    database: bool = False
    pgvector: bool = False
    schema_ready: bool = False
    applied: list[str] = field(default_factory=list)
    pending: list[str] = field(default_factory=list)
    checksum_mismatches: list[str] = field(default_factory=list)
    detail: str | None = None

    def summary(self) -> str:
        if self.detail:
            return self.detail
        if self.pending:
            return f"Pending migrations: {', '.join(self.pending)}"
        if self.checksum_mismatches:
            return f"Migration checksum mismatch: {', '.join(self.checksum_mismatches)}"
        if not self.database:
            return "Database is unavailable"
        if not self.pgvector:
            return "pgvector extension is not installed"
        if not self.schema_ready:
            return "Database schema is not ready"
        return "Database schema is ready"

    def as_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "database": self.database,
            "pgvector": self.pgvector,
            "schema_ready": self.schema_ready,
            "applied_count": len(self.applied),
            "pending_count": len(self.pending),
            "pending": self.pending,
            "checksum_mismatches": self.checksum_mismatches,
            "detail": self.detail,
        }


def inspect_schema_readiness(database_url: str) -> SchemaReadiness:
    try:
        with psycopg.connect(database_url, connect_timeout=5, autocommit=True) as conn:
            conn.execute("SELECT 1")
            ext = conn.execute(
                "SELECT 1 FROM pg_extension WHERE extname = 'vector'"
            ).fetchone()
            pgvector = ext is not None
            try:
                status = migration_status(conn)
            except Exception as exc:  # noqa: BLE001
                return SchemaReadiness(
                    ok=False,
                    database=True,
                    pgvector=pgvector,
                    detail=f"Could not inspect migration state: {type(exc).__name__}: {exc}",
                )
    except Exception as exc:  # noqa: BLE001
        return SchemaReadiness(
            ok=False,
            detail=f"Database connection failed: {type(exc).__name__}: {exc}",
        )

    mismatches = list(status.get("checksum_mismatches", []))
    pending = list(status.get("pending", []))
    applied = list(status.get("applied", []))
    schema_ready = pgvector and not pending and not mismatches
    detail = None
    if not pgvector:
        detail = "pgvector extension is not installed. Install pgvector for PostgreSQL 16."
    elif mismatches:
        detail = (
            "Applied migration checksums do not match files: "
            + ", ".join(mismatches)
        )
    elif pending:
        detail = "Pending migrations: " + ", ".join(pending)
    return SchemaReadiness(
        ok=schema_ready,
        database=True,
        pgvector=pgvector,
        schema_ready=schema_ready,
        applied=applied,
        pending=pending,
        checksum_mismatches=mismatches,
        detail=detail,
    )


def ensure_schema_ready(settings: Settings) -> SchemaReadiness:
    status = inspect_schema_readiness(settings.database_url)
    if not status.ok:
        raise SchemaNotReadyError(status)
    return status
