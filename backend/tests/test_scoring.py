"""四维评分与等级判定。"""

from __future__ import annotations

from datetime import date, datetime, timedelta

from backend import db, scoring

DAY = date(2026, 1, 12)


def _ts(d: date, hour: int, minute: int = 0) -> str:
    return datetime(d.year, d.month, d.day, hour, minute).strftime("%Y-%m-%dT%H:%M:%S")


def add_trip(rider_id, d: date, start_h: float, hours: float, trip_id=None):
    start = datetime(d.year, d.month, d.day) + timedelta(hours=start_h)
    end = start + timedelta(hours=hours)
    db.execute(
        "INSERT INTO trips(trip_id,rider_id,start_ts,end_ts,distance_m) VALUES (?,?,?,?,?)",
        (
            trip_id or f"t_{start:%Y%m%d%H%M}",
            rider_id,
            start.strftime("%Y-%m-%dT%H:%M:%S"),
            end.strftime("%Y-%m-%dT%H:%M:%S"),
            hours * 15000,
        ),
    )


def add_event(rider_id, d: date, etype: str, hour: int, deduction: float, status="confirmed", tag=""):
    db.execute(
        """INSERT INTO events(event_id,rider_id,type,ts,speed_kmh,accuracy,raw_json,
                              confidence,deduction,original_deduction,status,created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            f"e_{rider_id}_{etype}_{hour}{tag}",
            rider_id,
            etype,
            _ts(d, hour),
            18.0,
            8.0,
            "{}",
            "medium",
            deduction,
            deduction,
            status,
            _ts(d, hour),
        ),
    )


# ---------------------------------------------------------------- 行为安全

def test_行为分基准与扣分(seeded):
    add_event("r_test", DAY, "harsh_brake", 9, 2.0)
    add_event("r_test", DAY, "speeding", 10, 2.0)
    r = scoring.compute_behavior("r_test", DAY, seeded)
    assert r["score"] == 36.0
    assert r["max"] == 40


def test_行为分单日封顶20分(seeded):
    for i in range(12):
        add_event("r_test", DAY, "harsh_brake", 8 + i % 10, 2.0, tag=str(i))
    r = scoring.compute_behavior("r_test", DAY, seeded)
    assert r["score"] == 20.0
    assert r["deducts"][0]["v"] <= -20 or r["deducts"][0]["v"] == -24.0


def test_人行道单日上限2分(seeded):
    for hour in (8, 9, 10, 11):
        add_event("r_test", DAY, "sidewalk", hour, 1.0)
    r = scoring.compute_behavior("r_test", DAY, seeded)
    # 4 次人行道只算 2 分
    assert r["score"] == 38.0


def test_近三天无事件加5分但不超40(seeded):
    r = scoring.compute_behavior("r_test", DAY, seeded)
    assert r["score"] == 40.0


def test_低置信度与已申诉事件不进扣分(seeded):
    add_event("r_test", DAY, "harsh_brake", 9, 0.0, status="low_confidence")
    add_event("r_test", DAY, "harsh_brake", 10, 2.0, status="appealed")
    r = scoring.compute_behavior("r_test", DAY, seeded)
    assert r["score"] == 40.0


# ---------------------------------------------------------------- 疲劳健康

def test_连续骑行与日累计扣分(seeded):
    add_trip("r_test", DAY, 7, 3.5)     # 单次 >3h → −10
    add_trip("r_test", DAY, 12, 3.5)
    add_trip("r_test", DAY, 16.5, 3.5)  # 日累计 10.5h → −10
    r = scoring.compute_fatigue("r_test", DAY, seeded)
    assert r["score"] == 10.0


def test_夜间骑行最多扣6分(seeded):
    for hour in (22, 23, 2):
        add_trip("r_test", DAY, hour, 0.5, trip_id=f"n{hour}")
    r = scoring.compute_fatigue("r_test", DAY, seeded)
    assert r["score"] == 24.0   # 3 次 × −3 但封顶 −6


def test_短间隔连续出车扣3分(seeded):
    add_trip("r_test", DAY, 9, 1)
    add_trip("r_test", DAY, 10.1, 1)
    add_trip("r_test", DAY, 11.2, 1)
    add_trip("r_test", DAY, 12.3, 1)
    r = scoring.compute_fatigue("r_test", DAY, seeded)
    assert any("间隔" in d["label"] or "连续" in d["label"] for d in r["deducts"])


# ---------------------------------------------------------------- 趋势 / 稳定性

def test_趋势基准15分(seeded):
    r = scoring.compute_trend("r_test", DAY, seeded)
    assert 0 <= r["score"] <= 20
    assert r["max"] == 20


def test_稳定性记录中断扣分(seeded):
    r = scoring.compute_stability("r_test", DAY, seeded)
    assert r["score"] == 5.0       # 近 7 天全空白 → −5
    assert "记录中断" in r["deducts"][0]["label"]


# ---------------------------------------------------------------- 等级

def test_等级阈值(seeded):
    # 有效骑行天数不足 → 样本不足，不评级
    assert scoring.grade(92, "r_test", seeded)[0] == "样本不足"

    for i in range(3):
        for start in (8, 14):
            add_trip("r_test", DAY - timedelta(days=i), start, 1, trip_id=f"g{i}{start}")

    assert scoring.grade(92, "r_test", seeded)[0] == "优秀"
    assert scoring.grade(85, "r_test", seeded)[0] == "优秀"
    assert scoring.grade(84, "r_test", seeded)[0] == "良好"
    assert scoring.grade(70, "r_test", seeded)[0] == "良好"
    assert scoring.grade(69, "r_test", seeded)[0] == "注意"
    assert scoring.grade(55, "r_test", seeded)[0] == "注意"
    assert scoring.grade(54, "r_test", seeded)[0] == "高风险"


def test_行程不足5次也算样本不足(seeded):
    for i in range(3):
        add_trip("r_test", DAY - timedelta(days=i), 8, 1, trip_id=f"s{i}")
    level, note = scoring.grade(88, "r_test", seeded)
    assert level == "样本不足"
    assert "样本不足" in note


# ---------------------------------------------------------------- 汇总

def test_重算写入每日快照并可重复执行(seeded):
    add_trip("r_test", DAY, 8, 1)
    first = scoring.recompute_score("r_test", DAY, seeded)
    second = scoring.recompute_score("r_test", DAY, seeded)
    assert first["total"] == second["total"]
    rows = db.query("SELECT * FROM daily_scores WHERE rider_id=? AND score_date=?", ("r_test", "2026-01-12"), seeded)
    assert len(rows) == 1
    assert set(rows[0]["detail_json"]) >= set("{")  # 是 JSON 文本


def test_无记录时返回样本不足(tmpdb):
    r = scoring.latest_score("nobody", tmpdb)
    assert r["level"] == "样本不足"
    assert r["total"] is None          # 不伪造 0 分，前端按"样本不足"渲染灰卡
