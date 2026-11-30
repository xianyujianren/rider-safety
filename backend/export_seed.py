"""把 SQLite 导出成前端引擎用的 seed.json。

    python -m backend.export_seed [输出路径]

默认写到 ../rider-safety-app/lib/data/seed.json。
"""

from __future__ import annotations

import io
import json
import os
import sys

from . import db

TABLES = [
    "riders",
    "trips",
    "events",
    "appeals",
    "interventions",
    "helmet_checks",
    "osm_ways",
    "daily_scores",
]

DEFAULT_OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "rider-safety-app",
    "lib",
    "data",
    "seed.json",
)


def export(path: str = DEFAULT_OUT) -> str:
    db.init_db()
    payload = {}
    for table in TABLES:
        payload[table] = [dict(row) for row in db.query(f"SELECT * FROM {table}")]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(",", ":"))
    return path


if __name__ == "__main__":
    out = export(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT)
    print(json.dumps({"written": out, "bytes": os.path.getsize(out)}, ensure_ascii=False))
