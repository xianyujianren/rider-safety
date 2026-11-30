"""追加 4 位演示骑手（人设见 opendesign素材包/08_演示人设.md）。

    python -m backend.add_demo_riders          # 缺谁补谁
    python -m backend.add_demo_riders --reset  # 先删掉这 4 位再重写

设计意图：
    马* 疲劳型（行为好、被工时拖分）  → 良好
    胡* 夜班型（夜间 + 记录中断）      → 注意
    郭* 队长（出过事故后 30 天零违规）  → 优秀，满分行为分
    邓* 暑期工（4 天，样本不足 + 一条待复核申诉）
"""

from __future__ import annotations

import json
import random
import sys
from datetime import date, datetime, time, timedelta

from . import db, scoring
from .seed import _insert_event, _offset, _ts

STATION_A = "XX站·中心城"
STATION_B = "XX站·高新"

DEMO_RIDERS = [
    # rider_id, name, phone, station, 人设
    ("r_ma", "马*", "13800000006", STATION_B, "fatigued"),
    ("r_hu", "胡*", "13800000007", STATION_A, "night"),
    ("r_guo", "郭*", "13800000008", STATION_B, "captain"),
    ("r_deng", "邓*", "13800000009", STATION_A, "rookie"),
]

# 每天骑几段（人设决定）
SEGMENTS = {
    "fatigued": [(time(7, 0), time(12, 0)), (time(13, 0), time(17, 30))],   # 9.5h，最长 5h
    "night": [(time(22, 0), time(23, 30)), (time(23, 40), time(23, 59))],       # 夜间 2 段
    "captain": [(time(9, 0), time(12, 0)), (time(14, 0), time(17, 0))],        # 6h，单段 ≤3h
    "rookie": [(time(15, 0), time(17, 0))],                                   # 2h
}

# 最近 7 天里哪几天不出车（制造"记录中断"）
SKIP = {
    "fatigued": set(),
    "night": {1, 3, 5},
    "captain": set(),
    "rookie": {3, 4, 5},   # 只有最近 4 天有记录 → 样本不足
}

HELMET_DAYS = {"fatigued": 2, "night": 0, "captain": 7, "rookie": 0}


def _insert_rider(rider_id: str, name: str, phone: str, station: str) -> None:
    db.execute(
        """INSERT OR REPLACE INTO riders(rider_id, name, phone, station_id, created_at)
           VALUES (?,?,?,?,?)""",
        (rider_id, name, phone, station, datetime.now().strftime("%Y-%m-%dT%H:%M:%S")),
    )


def _events_for(style: str, d: int, day: date, rnd: random.Random, emit) -> None:
    """d=0 是最近一天。"""
    if style == "fatigued":
        emit("harsh_brake", 8, 30, raw_json={"gps_drop_kmh": 6.1, "peak_accel": 3.8})
        emit("harsh_brake", 15, 10, raw_json={"gps_drop_kmh": 5.6, "peak_accel": 3.6})
        emit("speeding", 12, 40, speed_kmh=31.0, raw_json={"avg_speed": 30.4})
    elif style == "night":
        emit("harsh_brake", 22, 20, raw_json={"gps_drop_kmh": 6.4, "peak_accel": 3.9})
        emit("harsh_brake", 23, 5, raw_json={"gps_drop_kmh": 5.7, "peak_accel": 3.6})
        emit("harsh_brake", 23, 45, raw_json={"gps_drop_kmh": 5.9, "peak_accel": 3.7})
        emit("speeding", 22, 50, speed_kmh=30.5, raw_json={"avg_speed": 29.8})
        emit("speeding", 23, 20, speed_kmh=37.0, raw_json={"avg_speed": 36.4})
        # 夜间人行道 + 机动车道各一次（走 OSM 匹配）
        emit("sidewalk", 23, 10, latlon=_offset(day, 0.0020, 0.0), speed_kmh=9.6)
        emit("motor_lane", 22, 40, latlon=_offset(day, 0.0, 0.0), speed_kmh=19.0)
        if d == 8:
            # 上个月摔过一次 → 趋势 -10（0 分事件，但会一直挂 30 天）
            emit("accident", 23, 50, speed_kmh=22.0, raw_json={"impact": "minor"})
        if d <= 6:
            # 最近一周明显变密 → 趋势"上升" -5，行为分触到单日上限
            emit("harsh_brake", 22, 55, raw_json={"gps_drop_kmh": 5.4, "peak_accel": 3.5})
            emit("speeding", 23, 35, speed_kmh=33.0, raw_json={"avg_speed": 32.2})
    elif style == "captain":
        if d == 11:
            # 一个月内出过一次事故：0 分但趋势 -10
            emit("accident", 11, 20, speed_kmh=26.0, raw_json={"impact": "reported"})
        elif d == 9:
            emit("harsh_brake", 10, 5, raw_json={"gps_drop_kmh": 5.5, "peak_accel": 3.5})
    elif style == "rookie":
        if d == 0:
            emit("harsh_brake", 15, 40, raw_json={"gps_drop_kmh": 6.0, "peak_accel": 3.7})


def seed_activity(style: str, rider_id: str) -> None:
    rnd = random.Random(hash(rider_id) & 0xFFFF)
    today = date.today()
    event_seq = 0

    for back in range(14, 0, -1):
        day = today - timedelta(days=back)
        d = back - 1

        if d in SKIP[style]:
            continue
        if style == "rookie" and d > 3:
            continue

        for i, (start, end) in enumerate(SEGMENTS[style]):
            start_dt = datetime.combine(day, start)
            end_dt = datetime.combine(day, end)
            db.execute(
                """INSERT OR REPLACE INTO trips(trip_id, rider_id, start_ts, end_ts, distance_m, source)
                   VALUES (?,?,?,?,?,'gps')""",
                (
                    f"t_{rider_id}_{day.isoformat()}_{i}",
                    rider_id,
                    start_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                    end_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                    round((end_dt - start_dt).total_seconds() / 60 * 250, 1),
                ),
            )

        def emit(etype: str, hour: int, minute: int, **kw) -> None:
            nonlocal event_seq
            event_seq += 1
            lat, lon = kw.pop(
                "latlon",
                _offset(day, rnd.uniform(-0.0008, 0.0024), rnd.uniform(-0.0009, 0.0009)),
            )
            _insert_event(
                {
                    "event_id": f"e_{rider_id}_{day.isoformat()}_{event_seq}",
                    "rider_id": rider_id,
                    "type": etype,
                    "ts": _ts(day, hour, minute),
                    "lat": lat,
                    "lon": lon,
                    "accuracy": kw.pop("accuracy", 8.0),
                    "heading": round(rnd.uniform(0, 360), 1),
                    "speed_kmh": kw.pop("speed_kmh", 18.0),
                    **kw,
                }
            )

        _events_for(style, d, day, rnd, emit)

    for back in range(14, 0, -1):
        scoring.recompute_score(rider_id, today - timedelta(days=back))

    # 头盔打卡
    for back in range(HELMET_DAYS[style]):
        db.execute(
            """INSERT OR REPLACE INTO helmet_checks(rider_id, check_date, checked, created_at)
               VALUES (?,?,1,?)""",
            (
                rider_id,
                (today - timedelta(days=back)).isoformat(),
                datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            ),
        )


def seed_appeal() -> None:
    """邓* 的待复核申诉：前车突然并线，不该算急刹。"""
    target = db.query_one(
        """SELECT event_id, ts FROM events
           WHERE rider_id='r_deng' AND type='harsh_brake'
           ORDER BY ts DESC LIMIT 1"""
    )
    if not target:
        return
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    db.execute(
        """INSERT OR REPLACE INTO appeals(appeal_id, event_id, rider_id, reason, note, status, created_at)
           VALUES (?,?,?,?,?,?,?)""",
        (
            "ap_demo_3",
            target["event_id"],
            "r_deng",
            "事件误判",
            "前车突然并线，我刹得快但没贴上去",
            "pending",
            now,
        ),
    )
    db.execute(
        """UPDATE events SET status='appealed',
             review_note=COALESCE(review_note,'') || '（骑手已申诉，等待复核）'
           WHERE event_id=?""",
        (target["event_id"],),
    )


def run(reset: bool = False) -> None:
    db.init_db()
    ids = [r[0] for r in DEMO_RIDERS]
    if reset:
        for table in ("events", "trips", "daily_scores", "helmet_checks", "appeals"):
            db.execute(f"DELETE FROM {table} WHERE rider_id IN ({','.join('?' * len(ids))})", ids)
        db.execute(f"DELETE FROM riders WHERE rider_id IN ({','.join('?' * len(ids))})", ids)

    existing = {
        r["rider_id"] for r in db.query("SELECT rider_id FROM riders")
    }
    added = []
    for rider_id, name, phone, station, style in DEMO_RIDERS:
        if rider_id in existing:
            continue
        _insert_rider(rider_id, name, phone, station)
        seed_activity(style, rider_id)
        added.append((rider_id, name, style))

    seed_appeal()

    print(json.dumps({"added": added}, ensure_ascii=False))
    for row in db.query(
        """SELECT r.rider_id, r.name, r.station_id, s.total, s.level,
                  s.behavior, s.fatigue, s.trend, s.stability
           FROM riders r LEFT JOIN daily_scores s
             ON s.rider_id = r.rider_id
            AND s.score_date = (SELECT MAX(score_date) FROM daily_scores)
           ORDER BY s.total DESC"""
    ):
        print(dict(row))


if __name__ == "__main__":
    run(reset="--reset" in sys.argv)
