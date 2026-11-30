"""测试夹具：每个用例一份独立 SQLite 文件，互不污染。"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import db  # noqa: E402


@pytest.fixture()
def tmpdb(tmp_path, monkeypatch):
    """把 db.DB_PATH 指到临时文件，并建表。"""
    path = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()
    return path


@pytest.fixture()
def seeded(tmpdb):
    """最小种子：1 个骑手 + 1 个站点，够算分即可。"""
    db.execute(
        "INSERT INTO riders(rider_id,name,phone,station_id,created_at) VALUES (?,?,?,?,?)",
        ("r_test", "测试*", "13900000000", "站点A", "2026-01-01T00:00:00"),
    )
    return tmpdb


@pytest.fixture()
def client(seeded):
    from fastapi.testclient import TestClient

    from backend.app import app

    with TestClient(app) as c:
        yield c
