from __future__ import annotations

from pathlib import Path


def test_no_hardcoded_dev_db_ports_in_runtime_code() -> None:
    root = Path(__file__).resolve().parents[2]
    targets = [root / "app", root / "scripts", root / "frontend"]
    forbidden = ["127.0.0.1:55432", "localhost:55432"]
    offenders: list[str] = []
    for base in targets:
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in {".py", ".ps1", ".sh"}:
                continue
            # dev_db.py may contain local pgserver defaults/examples in docs/comments; it
            # must not be used as app connection logic. Allow file, but not 55432.
            text = path.read_text(encoding="utf-8", errors="ignore")
            for token in forbidden:
                if token in text:
                    offenders.append(f"{path.relative_to(root)}: {token}")
    assert not offenders, "Hardcoded dev DB references found:\n" + "\n".join(offenders)
