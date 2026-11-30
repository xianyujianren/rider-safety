"""演示数据 seed。

    python -m backend.seed            # riders 表空才写
    RIDER_SAFETY_RESEED=1 python -m backend.seed   # 清空重写

写入内容：2 个站点 · 5 名骑手 · 近 14 天骑行段与事件 · 评分快照 ·
头盔打卡 · 1 条待复核申诉 · 2 条干预记录 · 少量 OSM 路段（让车道类事件可判）。
"""

from __future__ import annotations

import json
import os
import random
from datetime import date, datetime, time, timedelta

from . import db, scoring

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STATION_A = "XX站·中心城"
STATION_B = "XX站·高新"

# 演示坐标：杭州西湖东侧一小块，配合下面的 OSM 假路段做最近邻匹配
CENTER = (30.2605, 120.1600)


def _ts(day: date, hour: int, minute: int = 0) -> str:
    return datetime.combine(day, time(hour, minute)).strftime("%Y-%m-%dT%H:%M:%S")


def _offset(day: date, lat: float = 0.0, lon: float = 0.0) -> tuple[float, float]:
    return round(CENTER[0] + lat, 6), round(CENTER[1] + lon, 6)


RIDERS = [
    # rider_id, name, phone, station, 风格
    ("r_wang", "王*", "13800000000", STATION_A, "high_risk"),
    ("r_zhao", "赵*", "13800000001", STATION_A, "watch"),
    ("r_liu", "刘*", "13800000002", STATION_A, "good"),
    ("r_chen", "陈*", "13800000003", STATION_B, "excellent"),
    ("r_xu", "徐*", "13800000005", STATION_B, "fair"),
    ("r_sun", "孙*", "13800000004", STATION_B, "sparse"),
]


def seed_osm() -> None:
    """预置几条带标签的路段，模拟 prefetch_osm.py 的产物。

    折线经过演示事件点，这样最近邻匹配能真的命中（演示区域很小）。
    生产/真实演示请跑 `python -m backend.scripts.prefetch_osm` 拉真实 OSM。
    """
    def polyline(points: list[tuple[float, float]]) -> str:
        coords = []
        for dlat, dlon in points:
            lat, lon = _offset(date.today(), dlat, dlon)
            coords.append([lon, lat])          # GeoJSON: [lon, lat]
        return json.dumps({"type": "LineString", "coordinates": coords})

    ways = [
        # 有非机动车道：骑手驶入机动车道 → 高置信度扣 1 分
        ("w_cycle_lane", "secondary", None, "lane",
         polyline([(0.0, -0.0012), (0.0, 0.0), (0.0, 0.0012)])),
        # bicycle=designated 的 path：同样视为可骑行
        ("w_designated", "path", "designated", None,
         polyline([(0.0010, -0.0012), (0.0010, 0.0), (0.0010, 0.0012)])),
        # 人行道：footway，速度 >8km/h 才算骑行
        ("w_footway", "footway", None, None,
         polyline([(0.0020, -0.0012), (0.0020, 0.0), (0.0020, 0.0012)])),
        # 普通道路且无车道标注 → 借道豁免，不生成事件
        ("w_plain", "residential", None, None,
         polyline([(-0.0010, -0.0012), (-0.0010, 0.0), (-0.0010, 0.0012)])),
    ]
    for way in ways:
        db.execute(
            """INSERT OR REPLACE INTO osm_ways(way_id, highway, bicycle, cycleway, geometry)
               VALUES (?,?,?,?,?)""",
            way,
        )


def seed_riders() -> None:
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    for rider_id, name, phone, station, _style in RIDERS:
        db.execute(
            """INSERT OR REPLACE INTO riders(rider_id, name, phone, station_id, created_at)
               VALUES (?,?,?,?,?)""",
            (rider_id, name, phone, station, now),
        )


def _insert_event(ev: dict) -> None:
    reviewed = scoring.review_event(ev | {"raw_json": json.dumps(ev.get("raw_json") or {}, ensure_ascii=False)})
    db.execute(
        """INSERT OR REPLACE INTO events
             (event_id, rider_id, type, ts, lat, lon, speed_kmh, heading, accuracy,
              raw_json, confidence, deduction, original_deduction, status, review_note, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            ev["event_id"], ev["rider_id"], ev["type"], ev["ts"],
            ev.get("lat"), ev.get("lon"), ev.get("speed_kmh"), ev.get("heading"), ev.get("accuracy"),
            json.dumps(ev.get("raw_json") or {}, ensure_ascii=False),
            reviewed["confidence"], reviewed["deduction"], reviewed["deduction"],
            reviewed["status"], reviewed["review_note"],
            datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        ),
    )


def seed_activity() -> None:
    """按风格生成近 14 天的骑行段与事件，然后逐日重算评分。"""
    rnd = random.Random(20260112)
    today = date.today()

    for rider_id, _name, _phone, _station, style in RIDERS:
        event_seq = 0
        # back=1 是昨天，back=14 是两周前：**不含今天**。
        # 理由：如果按"含今天"生成，凌晨跑 seed 时今天的班次和事件都还在未来，
        # 生成的分数就会随运行时刻漂移（同一份代码两次数值不同），演示不可复现。
        for back in range(14, 0, -1):
            day = today - timedelta(days=back)
            d = back - 1          # 0 = 最近一天（骑手端首页看到的那天）

            # --- 骑行段 ---
            if style == "sparse":
                # 只有 1 天有记录 → 演示"样本不足"
                if back != 1:
                    continue
                segs = [(time(9, 0), time(9, 40))]
            elif style == "high_risk":
                # 三段共 11 小时 → 日累计 >10h(-10) + 单次 >3h(-10) = 疲劳分 10
                segs = [
                    (time(7, 30), time(11, 30)),
                    (time(12, 0), time(15, 30)),
                    (time(17, 30), time(21, 0)),
                ]
            elif style == "watch":
                # 隔天出车 → 近 7 天有天空白，稳定性扣 5 分（演示"数据不完整"）
                if d % 2 == 1:
                    continue
                segs = [(time(9, 0), time(12, 30)), (time(22, 5), time(23, 55))]
            elif style == "fair":
                # 有天有记录、有天没记录 → 稳定性扣分，落"良好"档
                if back == 6:
                    continue
                segs = [(time(8, 0), time(10, 20)), (time(16, 0), time(18, 0))]
            elif style == "excellent":
                segs = [(time(9, 30), time(10, 40))]
            else:  # good
                segs = [(time(8, 30), time(10, 0)), (time(15, 0), time(16, 10))]

            for i, (start, end) in enumerate(segs):
                start_dt = datetime.combine(day, start)
                end_dt = datetime.combine(day, end)
                trip_id = f"t_{rider_id}_{day.isoformat()}_{i}"
                db.execute(
                    """INSERT OR REPLACE INTO trips(trip_id, rider_id, start_ts, end_ts, distance_m, source)
                       VALUES (?,?,?,?,?,'gps')""",
                    (
                        trip_id, rider_id,
                        start_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                        end_dt.strftime("%Y-%m-%dT%H:%M:%S"),
                        round((end_dt - start_dt).total_seconds() / 60 * 250, 1),
                    ),
                )

            # --- 事件 ---
            def ev(etype: str, hour: int, minute: int, **kw) -> None:
                nonlocal event_seq
                event_seq += 1
                lat, lon = kw.pop("latlon", _offset(day, rnd.uniform(-0.0008, 0.0024), rnd.uniform(-0.0009, 0.0009)))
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

            if style == "high_risk":
                # 5 次确认急刹（每次 -2）→ 行为分 23，总分为"高风险"
                ev("harsh_brake", 8, 12, raw_json={"gps_drop_kmh": 6.4, "peak_accel": 3.9})
                ev("harsh_brake", 13, 5, raw_json={"gps_drop_kmh": 7.1, "peak_accel": 4.2})
                ev("harsh_brake", 15, 40, raw_json={"gps_drop_kmh": 5.8, "peak_accel": 3.7})
                ev("harsh_brake", 18, 20, raw_json={"gps_drop_kmh": 6.9, "peak_accel": 4.0})
                ev("harsh_brake", 20, 5, raw_json={"gps_drop_kmh": 5.1, "peak_accel": 3.5})
                # 减速带颠簸：加速度尖峰但 GPS 速度没掉 → 后端复核应 suppressed
                ev("harsh_brake", 19, 30, raw_json={"gps_drop_kmh": 0.8, "peak_accel": 3.6}, speed_kmh=20.0)
                ev("speeding", 14, 20, speed_kmh=32.0, raw_json={"avg_speed": 31.6})
                ev("speeding", 16, 50, speed_kmh=30.2, raw_json={"avg_speed": 30.2})
                ev("speeding", 20, 40, speed_kmh=27.0, raw_json={"avg_speed": 26.4})
                ev("motor_lane", 9, 50, latlon=_offset(day, 0.0, 0.0), speed_kmh=19.0)
                ev("sidewalk", 12, 40, latlon=_offset(day, 0.0020, 0.0), speed_kmh=11.0)
                ev("sidewalk", 17, 10, latlon=_offset(day, 0.0020, 0.0), speed_kmh=9.5)
                ev("sidewalk", 21, 30, latlon=_offset(day, 0.0020, 0.0), speed_kmh=10.2)
                ev("reverse", 2, 55, raw_json={"heading_delta": 141})
                if d <= 3:
                    # 最近几天继续恶化 → 风险趋势"上升"，趋势分从 15 掉到 10
                    ev("harsh_brake", 11, 20, raw_json={"gps_drop_kmh": 6.0, "peak_accel": 3.8})
                    ev("harsh_brake", 16, 5, raw_json={"gps_drop_kmh": 5.5, "peak_accel": 3.6})
            elif style == "watch":
                ev("harsh_brake", 22, 30, raw_json={"gps_drop_kmh": 5.6, "peak_accel": 3.5})
                ev("harsh_brake", 10, 15, raw_json={"gps_drop_kmh": 6.2, "peak_accel": 3.8})
                ev("speeding", 23, 10, speed_kmh=29.0, raw_json={"avg_speed": 28.7})
                ev("reverse", 22, 55, raw_json={"heading_delta": 138})
            elif style == "fair":
                ev("harsh_brake", 8, 40, raw_json={"gps_drop_kmh": 5.4, "peak_accel": 3.4})
                if d % 2 == 0:
                    ev("harsh_brake", 16, 25, raw_json={"gps_drop_kmh": 6.1, "peak_accel": 3.6})
                if d % 3 == 0:
                    ev("speeding", 17, 10, speed_kmh=30.0, raw_json={"avg_speed": 29.4})
                    ev("speeding", 9, 5, speed_kmh=26.2, raw_json={"avg_speed": 26.0})
            elif style == "good":
                if d % 4 == 0:
                    ev("harsh_brake", 9, 20, raw_json={"gps_drop_kmh": 5.2, "peak_accel": 3.4})
                if d % 5 == 0:
                    ev("speeding", 15, 30, speed_kmh=26.0, raw_json={"avg_speed": 26.1})
            elif style == "excellent":
                if d % 7 == 0:
                    ev("phone_use", 10, 5, speed_kmh=12.0, raw_json={"screen_active": False})
                if d % 9 == 0:
                    ev("harsh_brake", 9, 45, raw_json={"gps_drop_kmh": 5.4, "peak_accel": 3.3})
            elif style == "sparse" and back == 1:
                ev("harsh_brake", 9, 15, raw_json={"gps_drop_kmh": 5.9, "peak_accel": 3.7})

        # --- 逐日重算（与上面的生成范围一致：昨天起往前 14 天）---
        for back in range(14, 0, -1):
            scoring.recompute_score(rider_id, today - timedelta(days=back))


def seed_extras() -> None:
    today = date.today()
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    # 头盔打卡（只存标记，不存照片）
    for rider_id, offsets in [
        ("r_wang", [0, 1, 2]),
        ("r_zhao", [0, 2]),
        ("r_liu", [0, 1, 2, 3, 4, 5, 6]),
        ("r_chen", [0, 1]),
    ]:
        for back in offsets:
            d = (today - timedelta(days=back)).isoformat()
            db.execute(
                """INSERT OR REPLACE INTO helmet_checks(rider_id, check_date, checked, created_at)
                   VALUES (?,?,1,?)""",
                (rider_id, d, now),
            )

    # 一条待复核申诉（王* 的减速带误判）
    target = db.query_one(
        """SELECT event_id FROM events
           WHERE rider_id='r_wang' AND type='harsh_brake' AND status='confirmed'
           ORDER BY ts DESC LIMIT 1"""
    )
    if target:
        db.execute(
            """INSERT OR REPLACE INTO appeals
                 (appeal_id, event_id, rider_id, reason, note, status, created_at)
               VALUES (?,?,?,?,?,'pending',?)""",
            (
                "ap_demo_1", target["event_id"], "r_wang",
                "事件误判", "当时过减速带，不是急刹", now,
            ),
        )
        db.execute("UPDATE events SET status='appealed' WHERE event_id=?", (target["event_id"],))

    # 一条已驳回申诉，展示历史状态
    target2 = db.query_one(
        """SELECT event_id FROM events
           WHERE rider_id='r_zhao' AND type='speeding' AND status='confirmed'
           ORDER BY ts ASC LIMIT 1"""
    )
    if target2:
        db.execute(
            """INSERT OR REPLACE INTO appeals
                 (appeal_id, event_id, rider_id, reason, note, status, created_at, resolved_at, resolver, resolution_note)
               VALUES (?,?,?,?,?,'rejected',?,?,?,?)""",
            (
                "ap_demo_2", target2["event_id"], "r_zhao",
                "数据错误", "觉得速度没到 28", now, now, "operator", "GPS 连续 4 点 >28km/h，维持原判",
            ),
        )

    # 干预记录
    created_recent = (today - timedelta(days=6)).isoformat() + "T10:00:00"
    created_old = (today - timedelta(days=2)).isoformat() + "T15:30:00"
    db.execute(
        """INSERT INTO interventions(rider_id, method, operator, note, created_at, follow_up_result)
           VALUES (?,?,?,?,?,'pending')""",
        ("r_wang", "已约谈", "站长", "提醒注意车距，谈到减速带误判", created_recent),
    )
    db.execute(
        """INSERT INTO interventions(rider_id, method, operator, note, created_at, follow_up_result)
           VALUES (?,?,?,?,?,'pending')""",
        ("r_wang", "已调班", "站长", "减少夜间班次，日累计控制在 8 小时内", created_old),
    )
    db.execute(
        """INSERT INTO interventions(rider_id, method, operator, note, created_at, follow_up_result)
           VALUES (?,?,?,?,?,'pending')""",
        ("r_liu", "已培训", "站长", "安全课程第 2 期", created_old),
    )


def main() -> None:
    db.init_db()
    reseed = os.environ.get("RIDER_SAFETY_RESEED") == "1"
    existing = db.query("SELECT COUNT(*) AS n FROM riders")
    if existing and existing[0]["n"] and not reseed:
        print(f"已有 {existing[0]['n']} 名骑手，跳过 seed。要重写请设 RIDER_SAFETY_RESEED=1")
        return

    if reseed:
        for table in ("audit_log", "appeals", "interventions", "helmet_checks",
                      "daily_scores", "events", "trips", "osm_ways", "riders"):
            db.execute(f"DELETE FROM {table}")
        print("已清空旧数据")

    seed_osm()
    seed_riders()
    seed_activity()
    seed_extras()

    print(f"seed 完成，数据库：{db.DB_PATH}")
    for rider_id, name, _p, station, _s in RIDERS:
        latest = scoring.latest_score(rider_id)
        print(f"  {rider_id:8} {name} {station:12} 总分 {latest['total']} · {latest['level']}")


if __name__ == "__main__":
    main()
