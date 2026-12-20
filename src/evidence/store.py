"""JSONL + SQLite event store with ordering and redaction."""

import json
import sqlite3
import threading
from collections.abc import Iterable
from pathlib import Path

from .schema import ExecutionEvent, redact


class EventStore:
    def __init__(self, run_dir: Path, db_path: Path):
        self.run_dir = run_dir
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.jsonl_path = run_dir / "events.jsonl"
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS events (run_id TEXT, sequence INTEGER, payload TEXT, "
            "PRIMARY KEY(run_id, sequence))"
        )
        self._conn.commit()

    def append(self, events: Iterable[ExecutionEvent]) -> None:
        with self._lock:
            with self.jsonl_path.open("a", encoding="utf-8") as fh:
                for event in events:
                    safe = event.model_copy(deep=True)
                    safe.content = redact(safe.content)
                    safe.metadata = redact(safe.metadata)
                    line = safe.model_dump_json()
                    fh.write(line + "\n")
                    self._conn.execute(
                        "INSERT OR REPLACE INTO events(run_id, sequence, payload) VALUES (?,?,?)",
                        (safe.run_id, safe.sequence, line),
                    )
            self._conn.commit()

    def read(self, run_id: str) -> list[ExecutionEvent]:
        rows = self._conn.execute(
            "SELECT payload FROM events WHERE run_id=? ORDER BY sequence", (run_id,)
        ).fetchall()
        return [ExecutionEvent.model_validate_json(row[0]) for row in rows]

    def close(self) -> None:
        self._conn.close()
