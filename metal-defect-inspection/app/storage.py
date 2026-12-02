from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .inspection import InspectionResult


class InspectionStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS inspections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    part_id TEXT NOT NULL,
                    operator TEXT NOT NULL,
                    verdict TEXT NOT NULL,
                    defect_ratio REAL NOT NULL,
                    defect_pixels INTEGER NOT NULL,
                    score REAL NOT NULL,
                    defect_count INTEGER NOT NULL,
                    config_json TEXT NOT NULL,
                    artifact_directory TEXT
                )
                """
            )

    def add(
        self,
        part_id: str,
        operator: str,
        result: InspectionResult,
        artifact_directory: str | None = None,
    ) -> int:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO inspections (
                    created_at, part_id, operator, verdict, defect_ratio,
                    defect_pixels, score, defect_count, config_json, artifact_directory
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    datetime.now(timezone.utc).isoformat(),
                    part_id,
                    operator,
                    result.verdict,
                    result.defect_ratio,
                    result.defect_pixels,
                    result.score,
                    len(result.regions),
                    json.dumps(result.to_dict(include_images=False)["config"]),
                    artifact_directory,
                ),
            )
            return int(cursor.lastrowid)

    def recent(self, limit: int = 25) -> list[dict[str, Any]]:
        limit = max(1, min(limit, 200))
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, created_at, part_id, operator, verdict, defect_ratio,
                       defect_pixels, score, defect_count, artifact_directory
                FROM inspections ORDER BY id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

