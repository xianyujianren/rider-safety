"""SQLite 连接与建表。

演示级：单文件 SQLite，零配置。生产换 PostgreSQL + PostGIS。
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parent / "safety.db"
DB_PATH = Path(os.environ.get("RIDER_SAFETY_DB", DEFAULT_DB))


SCHEMA = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS riders (
    rider_id   TEXT PRIMARY KEY,
    name       TEXT,
    phone      TEXT,
    station_id TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- 骑行段：由 GPS >5km/h 连续段切分而来，是"有效骑行天数"的唯一口径来源
CREATE TABLE IF NOT EXISTS trips (
    trip_id    TEXT PRIMARY KEY,
    rider_id   TEXT NOT NULL,
    start_ts   TEXT NOT NULL,
    end_ts     TEXT NOT NULL,
    distance_m REAL DEFAULT 0,
    source     TEXT DEFAULT 'gps'
);
CREATE INDEX IF NOT EXISTS idx_trips_rider ON trips(rider_id, start_ts);

-- 事件：手机端上传候选，后端复核后定稿
CREATE TABLE IF NOT EXISTS events (
    event_id          TEXT PRIMARY KEY,
    rider_id          TEXT NOT NULL,
    type              TEXT NOT NULL,
    ts                TEXT NOT NULL,
    lat REAL, lon REAL, speed_kmh REAL, heading REAL, accuracy REAL,
    raw_json          TEXT,
    confidence        TEXT,
    deduction         REAL DEFAULT 0,
    original_deduction REAL DEFAULT 0,   -- 申诉清零前的扣分值，用于审计
    status            TEXT DEFAULT 'pending',
    review_note       TEXT,
    created_at        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_rider_ts ON events(rider_id, ts);
CREATE INDEX IF NOT EXISTS idx_events_status ON events(status);

-- 头盔自查：只存标记，不存照片、不存路径
CREATE TABLE IF NOT EXISTS helmet_checks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    rider_id   TEXT NOT NULL,
    check_date TEXT NOT NULL,
    checked    INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(rider_id, check_date)
);

-- 每日评分快照：分数与等级的**唯一**事实来源，骑手端/站长端都读这里
CREATE TABLE IF NOT EXISTS daily_scores (
    rider_id   TEXT NOT NULL,
    score_date TEXT NOT NULL,
    behavior   REAL, fatigue REAL, trend REAL, stability REAL,
    total      REAL, level TEXT,
    detail_json TEXT,
    computed_at TEXT,
    PRIMARY KEY (rider_id, score_date)
);
CREATE INDEX IF NOT EXISTS idx_scores_rider_date ON daily_scores(rider_id, score_date);

CREATE TABLE IF NOT EXISTS appeals (
    appeal_id   TEXT PRIMARY KEY,
    event_id    TEXT NOT NULL,
    rider_id    TEXT NOT NULL,
    reason      TEXT,
    note        TEXT,
    status      TEXT DEFAULT 'pending',
    created_at  TEXT NOT NULL,
    resolved_at TEXT,
    resolver    TEXT,
    resolution_note TEXT
);
CREATE INDEX IF NOT EXISTS idx_appeals_status ON appeals(status);
CREATE INDEX IF NOT EXISTS idx_appeals_rider ON appeals(rider_id);

CREATE TABLE IF NOT EXISTS interventions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    rider_id   TEXT NOT NULL,
    method     TEXT,
    operator   TEXT,
    note       TEXT,
    created_at TEXT NOT NULL,
    follow_up_result TEXT DEFAULT 'pending',
    follow_up_at TEXT,
    follow_up_score REAL
);
CREATE INDEX IF NOT EXISTS idx_interventions_rider ON interventions(rider_id, created_at);

-- OSM 路段缓存（scripts/prefetch_osm.py 预拉取；空表时车道类事件全部降级为提示）
CREATE TABLE IF NOT EXISTS osm_ways (
    way_id   TEXT PRIMARY KEY,
    highway  TEXT,
    bicycle  TEXT,
    cycleway TEXT,
    geometry TEXT
);

-- 操作审计：申诉复核、干预记录都留痕，回答"这分为什么变了"
CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    actor      TEXT,
    action     TEXT,
    target     TEXT,
    detail     TEXT,
    created_at TEXT NOT NULL
);
"""


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    """每次调用返回独立连接，适合 FastAPI 线程池。"""
    path = Path(db_path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def query(sql: str, args: tuple = (), db_path: Path | None = None) -> list[dict]:
    conn = connect(db_path)
    try:
        rows = conn.execute(sql, args).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def query_one(sql: str, args: tuple = (), db_path: Path | None = None) -> dict | None:
    rows = query(sql, args, db_path)
    return rows[0] if rows else None


def execute(sql: str, args: tuple = (), db_path: Path | None = None) -> int:
    conn = connect(db_path)
    try:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
