from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

try:
    from app.models import CheckinCreate, CheckinRecord, TASK_CATEGORIES
except ModuleNotFoundError:
    from models import CheckinCreate, CheckinRecord, TASK_CATEGORIES

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                points INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def add_checkin(payload: CheckinCreate) -> CheckinRecord:
    category = payload.category.strip()
    description = payload.description.strip()
    points = int(payload.points)

    if category not in TASK_CATEGORIES:
        raise ValueError("任务分类无效")
    if not description:
        raise ValueError("内容说明不能为空")
    if points <= 0:
        raise ValueError("获得积分必须大于 0")

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO checkins (category, description, points, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (category, description, points, created_at),
        )
        connection.commit()
        checkin_id = int(cursor.lastrowid)

    return CheckinRecord(
        id=checkin_id,
        category=category,
        description=description,
        points=points,
        created_at=created_at,
    )


def list_recent_checkins(limit: int = 10) -> list[CheckinRecord]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, category, description, points, created_at
            FROM checkins
            ORDER BY datetime(created_at) DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [
        CheckinRecord(
            id=int(row["id"]),
            category=str(row["category"]),
            description=str(row["description"]),
            points=int(row["points"]),
            created_at=str(row["created_at"]),
        )
        for row in rows
    ]


def get_today_total_points() -> int:
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT COALESCE(SUM(points), 0) AS total_points
            FROM checkins
            WHERE date(created_at) = date('now', 'localtime')
            """
        ).fetchone()

    return int(row["total_points"])
