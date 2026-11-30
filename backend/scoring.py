"""事件复核 + 四维评分。

设计要点（对应报告第 2 部分）：
1. 端侧只产"候选事件"，**扣分权在后台**，手机端与站长端读同一份 daily_scores。
2. 低置信度只提示不扣分；逆行/闯红灯在零成本方案下固定不扣分。
3. 数据不足（有效骑行 <3 天 或 行程 <5 次）不评级，等级只有一个来源 grade()。
"""

from __future__ import annotations

import json
import math
from datetime import date as date_cls, datetime, timedelta
from pathlib import Path

from . import db

# ---------------------------------------------------------------- 常量

SPEED_LIMIT_KMH = 25.0          # GB 17761—2024 电动自行车最高设计车速
MAX_ACCURACY_M = 30.0           # 粗差清洗：精度差于 30m 直接抑制
MAX_PLAUSIBLE_KMH = 120.0       # 粗差清洗：不可能的速度跳点
ROAD_MATCH_MAX_ACCURACY = 20.0  # 路网匹配要求精度优于 20m
ROAD_MATCH_MAX_DIST_M = 20.0

LEVELS = ("优秀", "良好", "注意", "高风险", "样本不足")

# 事件权重表：单一来源，前端展示与后端扣分都从这里取
DEDUCTION_TABLE = {
    "harsh_brake": 2.0,
    "speeding": 3.0,       # 实际按分档在 review_event 内改
    "phone_use": 2.0,
    "motor_lane": 1.0,
    "sidewalk": 1.0,
    "reverse": 0.0,
    "red_light_hint": 0.0,
    "accident": 0.0,
}

SIDEWALK_DAILY_CAP = 2.0
BEHAVIOR_DAILY_CAP = 20.0


# ---------------------------------------------------------------- 工具

def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def parse_day(day: str | date_cls | None) -> date_cls:
    if day is None:
        return date_cls.today()
    if isinstance(day, date_cls):
        return day
    return datetime.strptime(str(day)[:10], "%Y-%m-%d").date()


def _dt(ts: str) -> datetime:
    """容忍 `2026-01-12T08:42:00` / `2026-01-12 08:42:00` / 带毫秒 / 带 Z。"""
    s = str(ts).strip().replace("Z", "").replace(" ", "T")
    if "." in s:
        s = s.split(".")[0]
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[: len(fmt) + 2].rstrip("T:"), fmt)
        except ValueError:
            continue
    return datetime.strptime(s[:10], "%Y-%m-%d")


def _num(v, default: float = 0.0) -> float:
    try:
        f = float(v)
        return f if math.isfinite(f) else default
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------- 事件复核

def review_event(ev: dict, db_path: Path | None = None) -> dict:
    """把一条候选事件复核成 {confidence, deduction, status, review_note}。

    status 语义：
      pending     刚落库、待复核（正常流程里不会停留，仅为兜底）
      confirmed   已确认，按 deduction 扣分
      suppressed  被抑制（粗差 / 信号矛盾 / 借道豁免），不扣分
      low_confidence 采信但低置信度，deduction=0，只做提示
      appealed    骑手已申诉，等待运营复核，扣分暂不生效
    """
    acc = _num(ev.get("accuracy"), 999.0)
    spd = _num(ev.get("speed_kmh"), 0.0)
    etype = str(ev.get("type") or "")
    raw = ev.get("raw_json")
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            raw = {}
    raw = raw or {}

    # 1) 粗差清洗
    if acc > MAX_ACCURACY_M or spd > MAX_PLAUSIBLE_KMH:
        return {
            "confidence": "suppressed",
            "deduction": 0.0,
            "status": "suppressed",
            "review_note": f"粗差清洗：accuracy={acc:.0f}m speed={spd:.0f}km/h",
        }

    # 2) 急刹：加速度尖峰必须伴随 GPS 速度下降，否则是颠簸/手机抖动
    if etype == "harsh_brake":
        gps_drop = _num(raw.get("gps_drop_kmh"), 0.0)
        if gps_drop >= 5:
            return {
                "confidence": "medium" if acc <= 20 else "low",
                "deduction": DEDUCTION_TABLE["harsh_brake"],
                "status": "confirmed",
                "review_note": f"GPS 2 秒内降速 {gps_drop:.1f}km/h，确认急刹",
            }
        return {
            "confidence": "suppressed",
            "deduction": 0.0,
            "status": "suppressed",
            "review_note": "仅有加速度尖峰、GPS 无对应降速，判为颠簸",
        }

    # 3) 超速：25–28 只提示，28–35 扣 2，>35 扣 3
    if etype == "speeding":
        avg = _num(raw.get("avg_speed"), spd)
        if avg <= SPEED_LIMIT_KMH:
            return {
                "confidence": "suppressed",
                "deduction": 0.0,
                "status": "suppressed",
                "review_note": f"平均 {avg:.1f}km/h 未超 25km/h",
            }
        if avg <= 28:
            return {
                "confidence": "low",
                "deduction": 0.0,
                "status": "low_confidence",
                "review_note": f"平均 {avg:.1f}km/h 处于 25–28 容差区，仅提示",
            }
        if avg <= 35:
            return {
                "confidence": "medium",
                "deduction": 2.0,
                "status": "confirmed",
                "review_note": f"平均 {avg:.1f}km/h，28–35 档扣 2 分",
            }
        return {
            "confidence": "high",
            "deduction": 3.0,
            "status": "confirmed",
            "review_note": f"平均 {avg:.1f}km/h，超过 35km/h 安全边际过薄",
        }

    # 4) 玩手机：速度门控 + 屏幕交互
    if etype == "phone_use":
        if spd > 10 and raw.get("screen_active"):
            return {
                "confidence": "medium",
                "deduction": DEDUCTION_TABLE["phone_use"],
                "status": "confirmed",
                "review_note": f"速度 {spd:.0f}km/h 且有屏幕交互",
            }
        if spd > 10:
            return {
                "confidence": "low",
                "deduction": 0.0,
                "status": "low_confidence",
                "review_note": "速度符合但无屏幕交互证据，仅提示",
            }
        return {
            "confidence": "suppressed",
            "deduction": 0.0,
            "status": "suppressed",
            "review_note": f"速度 {spd:.0f}km/h，停车/低速不计入",
        }

    # 5) 机动车道 / 人行道：调 OSM 路网匹配
    if etype in ("motor_lane", "sidewalk"):
        return review_road(ev, raw, db_path)

    # 6) 逆行 / 闯红灯：零成本下固定只提示
    if etype in ("reverse", "red_light_hint"):
        return {
            "confidence": "low",
            "deduction": 0.0,
            "status": "low_confidence",
            "review_note": "无路网方向/信号灯相位数据，仅提示不扣分",
        }

    # 7) 事故记录：不扣分，只进趋势
    if etype == "accident":
        return {
            "confidence": "high",
            "deduction": 0.0,
            "status": "confirmed",
            "review_note": "事故记录，只影响风险趋势，不扣行为分",
        }

    return {
        "confidence": "low",
        "deduction": 0.0,
        "status": "low_confidence",
        "review_note": f"未知事件类型 {etype!r}，仅记录",
    }


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def match_road(
    lat: float | None,
    lon: float | None,
    accuracy: float,
    db_path: Path | None = None,
) -> dict | None:
    """暴力最近路段匹配。演示区域小够用；生产要 R-tree / PostGIS。

    OSM 缓存为空时返回 None —— 所有车道类事件自动降级为"仅提示"。
    """
    if lat is None or lon is None:
        return None
    if accuracy > ROAD_MATCH_MAX_ACCURACY:
        return None

    ways = db.query("SELECT * FROM osm_ways", (), db_path)
    if not ways:
        return None

    best, best_dist = None, float("inf")
    for w in ways:
        try:
            coords = json.loads(w["geometry"])["coordinates"]
        except (TypeError, ValueError, KeyError):
            continue
        for i in range(len(coords) - 1):
            (x1, y1), (x2, y2) = coords[i], coords[i + 1]
            # 用两端点距离近似线段距离（演示级）
            d = min(
                _haversine_m(lat, lon, y1, x1),
                _haversine_m(lat, lon, y2, x2),
            )
            if d < best_dist:
                best, best_dist = w, d
    if best is None or best_dist > ROAD_MATCH_MAX_DIST_M:
        return None
    best["_distance_m"] = round(best_dist, 1)
    return best


def review_road(ev: dict, raw: dict, db_path: Path | None = None) -> dict:
    acc = _num(ev.get("accuracy"), 999.0)
    spd = _num(ev.get("speed_kmh"), 0.0)
    way = match_road(_num(ev.get("lat"), 0.0) or None, _num(ev.get("lon"), 0.0) or None, acc, db_path)

    if way is None:
        return {
            "confidence": "low",
            "deduction": 0.0,
            "status": "low_confidence",
            "review_note": "无路网匹配或无 OSM 缓存，仅提示不扣分",
        }

    if ev.get("type") == "motor_lane":
        has_bike_lane = way.get("cycleway") in ("lane", "track") or way.get("bicycle") == "designated"
        if not has_bike_lane:
            # 法律允许"无非机动车道时靠右行驶" → 借道豁免
            return {
                "confidence": "suppressed",
                "deduction": 0.0,
                "status": "suppressed",
                "review_note": f"{way.get('highway')} 无非机动车道标注，借道豁免",
            }
        if acc < 15 and spd > 10:
            return {
                "confidence": "high",
                "deduction": DEDUCTION_TABLE["motor_lane"],
                "status": "confirmed",
                "review_note": f"{way.get('highway')} 有非机动车道，accuracy={acc:.0f}m",
            }
        return {
            "confidence": "low",
            "deduction": 0.0,
            "status": "low_confidence",
            "review_note": f"有非机动车道但精度/速度不足（acc={acc:.0f}m spd={spd:.0f}）",
        }

    # sidewalk
    if way.get("highway") not in ("footway", "pedestrian"):
        return {
            "confidence": "suppressed",
            "deduction": 0.0,
            "status": "suppressed",
            "review_note": f"{way.get('highway')} 非人行道，不成立",
        }
    if spd < 6:
        return {
            "confidence": "suppressed",
            "deduction": 0.0,
            "status": "suppressed",
            "review_note": f"速度 {spd:.1f}km/h，判为推行/步行",
        }
    if raw.get("smooth_imu"):
        return {
            "confidence": "low",
            "deduction": 0.0,
            "status": "low_confidence",
            "review_note": "IMU 振动特征接近推行，降级只记录",
        }
    if spd > 8:
        return {
            "confidence": "medium",
            "deduction": DEDUCTION_TABLE["sidewalk"],
            "status": "confirmed",
            "review_note": f"人行道骑行 {spd:.1f}km/h，扣 1 分（单日上限 2 分）",
        }
    return {
        "confidence": "low",
        "deduction": 0.0,
        "status": "low_confidence",
        "review_note": f"速度 {spd:.1f}km/h 处于 6–8 过渡区，仅提示",
    }


# ---------------------------------------------------------------- 四维评分

def _events_confirmed(rider_id: str, day: date_cls, db_path: Path | None = None) -> list[dict]:
    return db.query(
        """SELECT * FROM events
           WHERE rider_id=? AND date(ts)=? AND status='confirmed' AND deduction > 0""",
        (rider_id, day.isoformat()),
        db_path,
    )


def _valid_days(rider_id: str, db_path: Path | None = None) -> tuple[int, int]:
    """有效骑行天数与行程数 —— 口径唯一：trips 表（GPS >5km/h 连续段）。"""
    row = db.query_one(
        """SELECT COUNT(DISTINCT date(start_ts)) AS days, COUNT(*) AS trips
           FROM trips WHERE rider_id=?""",
        (rider_id,),
        db_path,
    ) or {"days": 0, "trips": 0}
    return int(row["days"] or 0), int(row["trips"] or 0)


def compute_behavior(rider_id: str, day: date_cls, db_path: Path | None = None) -> dict:
    evs = _events_confirmed(rider_id, day, db_path)

    sidewalk_total = sum(e["deduction"] for e in evs if e["type"] == "sidewalk")
    sidewalk_effective = min(sidewalk_total, SIDEWALK_DAILY_CAP)

    raw_deduct = sum(e["deduction"] for e in evs if e["type"] != "sidewalk") + sidewalk_effective
    capped = min(BEHAVIOR_DAILY_CAP, raw_deduct)
    score = 40.0 - capped

    # 连续 3 天（含当天）无确认扣分事件 → +5
    row = db.query_one(
        """SELECT COUNT(*) AS n FROM events
           WHERE rider_id=? AND status='confirmed' AND deduction > 0
             AND date(ts) BETWEEN date(?, '-2 day') AND ?""",
        (rider_id, day.isoformat(), day.isoformat()),
        db_path,
    )
    streak_bonus = 0.0
    if (row or {}).get("n", 0) == 0:
        streak_bonus = 5.0
        score = min(40.0, score + streak_bonus)

    # 明细：按类型聚合
    grouped: dict[str, dict] = {}
    for e in evs:
        g = grouped.setdefault(e["type"], {"n": 0, "v": 0.0})
        g["n"] += 1
        g["v"] += e["deduction"]
    deducts = []
    for etype, g in sorted(grouped.items(), key=lambda kv: -kv[1]["v"]):
        v = g["v"]
        if etype == "sidewalk":
            v = min(v, SIDEWALK_DAILY_CAP)
        deducts.append({"type": etype, "label": f"{EVENT_LABEL.get(etype, etype)} {g['n']} 次", "v": -round(v, 1)})

    return {
        "score": round(score, 1),
        "max": 40,
        "deducts": deducts,
        "note": (
            f"单日扣分上限 {BEHAVIOR_DAILY_CAP:.0f} 分"
            + ("，连续 3 天无事件 +5" if streak_bonus else "")
        ),
        "raw_deduct": round(raw_deduct, 1),
        "capped_deduct": round(capped, 1),
    }


EVENT_LABEL = {
    "harsh_brake": "急刹",
    "speeding": "超速",
    "phone_use": "玩手机",
    "motor_lane": "机动车道骑行",
    "sidewalk": "人行道骑行",
    "reverse": "疑似逆行",
    "red_light_hint": "路口减速提示",
    "accident": "事故记录",
}


def compute_fatigue(rider_id: str, day: date_cls, db_path: Path | None = None) -> dict:
    trips = db.query(
        "SELECT * FROM trips WHERE rider_id=? AND date(start_ts)=? ORDER BY start_ts",
        (rider_id, day.isoformat()),
        db_path,
    )
    deducts: list[dict] = []
    penalty = 0.0

    durations = []
    for t in trips:
        try:
            dur = (_dt(t["end_ts"]) - _dt(t["start_ts"])).total_seconds() / 3600
        except ValueError:
            continue
        durations.append(max(0.0, dur))

    # 单次连续骑行
    if durations:
        longest = max(durations)
        n_long2 = sum(1 for d in durations if d > 2)
        if longest > 3:
            penalty += 10
            deducts.append({"label": f"连续骑行 >3 小时 {sum(1 for d in durations if d > 3)} 次", "v": -10})
        elif longest > 2:
            penalty += 5
            deducts.append({"label": f"连续骑行 >2 小时 {n_long2} 次", "v": -5})

        total_h = sum(durations)
        if total_h > 10:
            penalty += 10
            deducts.append({"label": f"日累计骑行 {total_h:.1f} 小时（>10h）", "v": -10})
        elif total_h > 8:
            penalty += 5
            deducts.append({"label": f"日累计骑行 {total_h:.1f} 小时（>8h）", "v": -5})

    # 夜间骑行 22:00–6:00，每次 -3，上限 -6
    night = 0
    for t in trips:
        try:
            h = _dt(t["start_ts"]).hour
        except ValueError:
            continue
        if h >= 22 or h < 6:
            night += 1
    if night:
        v = min(6, 3 * night)
        penalty += v
        deducts.append({"label": f"夜间骑行 {night} 次", "v": -v})

    # 间隔 <15 分钟连续 3 次以上 -3
    gaps = 0
    for prev, cur in zip(trips, trips[1:]):
        try:
            gap = (_dt(cur["start_ts"]) - _dt(prev["end_ts"])).total_seconds() / 60
        except ValueError:
            continue
        if 0 <= gap < 15:
            gaps += 1
    if gaps >= 3:
        penalty += 3
        deducts.append({"label": f"休息间隔 <15 分钟 {gaps} 次", "v": -3})

    return {
        "score": round(max(0.0, 30.0 - penalty), 1),
        "max": 30,
        "deducts": deducts,
        "note": f"当日 {len(trips)} 段骑行" if trips else "当日无骑行段",
    }


def compute_trend(rider_id: str, day: date_cls, db_path: Path | None = None) -> dict:
    def count(start: date_cls, end: date_cls) -> int:
        row = db.query_one(
            """SELECT COUNT(*) AS n FROM events
               WHERE rider_id=? AND status IN ('confirmed','low_confidence')
                 AND date(ts) BETWEEN ? AND ?""",
            (rider_id, start.isoformat(), end.isoformat()),
            db_path,
        )
        return int((row or {}).get("n", 0) or 0)

    recent = count(day - timedelta(days=6), day)
    previous = count(day - timedelta(days=13), day - timedelta(days=7))

    score = 15.0
    notes = []
    if recent < previous:
        score += 5
        notes.append(f"近 7 天事件 {previous}→{recent}，下降")
    elif recent > previous:
        score -= 5
        notes.append(f"近 7 天事件 {previous}→{recent}，上升")
    else:
        notes.append(f"近 7 天事件持平（{recent} 条）")

    # 近 30 天事故
    acc_row = db.query_one(
        """SELECT COUNT(*) AS n FROM events
           WHERE rider_id=? AND type='accident' AND date(ts) BETWEEN ? AND ?""",
        (rider_id, (day - timedelta(days=29)).isoformat(), day.isoformat()),
        db_path,
    )
    if int((acc_row or {}).get("n", 0) or 0) > 0:
        score -= 10
        notes.append("近 30 天有事故记录")

    # 连续 7 天无急刹/超速
    bad_row = db.query_one(
        """SELECT COUNT(*) AS n FROM events
           WHERE rider_id=? AND type IN ('harsh_brake','speeding')
             AND status='confirmed' AND date(ts) BETWEEN ? AND ?""",
        (rider_id, (day - timedelta(days=6)).isoformat(), day.isoformat()),
        db_path,
    )
    if int((bad_row or {}).get("n", 0) or 0) == 0:
        score += 5
        notes.append("近 7 天无急刹/超速")

    return {
        "score": round(max(0.0, min(20.0, score)), 1),
        "max": 20,
        "deducts": [],
        "note": "；".join(notes),
    }


def compute_stability(rider_id: str, day: date_cls, db_path: Path | None = None) -> dict:
    """记录中断 = 近 7 天里既无骑行段也无头盔记录的空白天数。"""
    interruptions = 0
    for i in range(7):
        d = (day - timedelta(days=i)).isoformat()
        row = db.query_one(
            """SELECT
                 (SELECT COUNT(*) FROM trips WHERE rider_id=? AND date(start_ts)=?) AS trips,
                 (SELECT COUNT(*) FROM helmet_checks WHERE rider_id=? AND check_date=?) AS helmet""",
            (rider_id, d, rider_id, d),
            db_path,
        ) or {"trips": 0, "helmet": 0}
        if int(row["trips"] or 0) == 0 and int(row["helmet"] or 0) == 0:
            interruptions += 1

    penalty = 0.0
    deducts = []
    if interruptions >= 1:
        penalty = 5.0 if interruptions >= 3 else 2.0
        deducts.append({"label": f"记录中断 {interruptions} 天", "v": -penalty})

    return {
        "score": round(max(0.0, 10.0 - penalty), 1),
        "max": 10,
        "deducts": deducts,
        "note": "保活与数据完整性" + ("，数据不完整评分可能不准" if penalty else ""),
    }


def grade(total: float, rider_id: str, db_path: Path | None = None) -> tuple[str, str]:
    """等级判定 —— **唯一**入口，骑手端/站长端不再自行算等级。"""
    valid_days, trips = _valid_days(rider_id, db_path)
    if valid_days < 3 or trips < 5:
        return "样本不足", f"有效骑行 {valid_days} 天 / {trips} 次，样本不足不评级"
    if total >= 85:
        return "优秀", "安全习惯好，可做站点榜样"
    if total >= 70:
        return "良好", "整体可控，关注个别事件"
    if total >= 55:
        return "注意", "有风险苗头，建议沟通与自查"
    return "高风险", "建议约谈、调整排班或培训"


def recompute_score(rider_id: str, day: str | date_cls | None = None, db_path: Path | None = None) -> dict:
    d = parse_day(day)
    behavior = compute_behavior(rider_id, d, db_path)
    fatigue = compute_fatigue(rider_id, d, db_path)
    trend = compute_trend(rider_id, d, db_path)
    stability = compute_stability(rider_id, d, db_path)

    total = round(behavior["score"] + fatigue["score"] + trend["score"] + stability["score"], 1)
    level, level_note = grade(total, rider_id, db_path)

    detail = {
        "total": total,
        "level": level,
        "level_note": level_note,
        "date": d.isoformat(),
        "dimensions": {
            "behavior": behavior,
            "fatigue": fatigue,
            "trend": trend,
            "stability": stability,
        },
    }

    db.execute(
        """INSERT INTO daily_scores
             (rider_id, score_date, behavior, fatigue, trend, stability, total, level, detail_json, computed_at)
           VALUES (?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(rider_id, score_date) DO UPDATE SET
             behavior=excluded.behavior, fatigue=excluded.fatigue,
             trend=excluded.trend, stability=excluded.stability,
             total=excluded.total, level=excluded.level,
             detail_json=excluded.detail_json, computed_at=excluded.computed_at""",
        (
            rider_id, d.isoformat(),
            behavior["score"], fatigue["score"], trend["score"], stability["score"],
            total, level, json.dumps(detail, ensure_ascii=False), _iso(datetime.now()),
        ),
        db_path,
    )
    return detail


def latest_score(rider_id: str, db_path: Path | None = None) -> dict:
    row = db.query_one(
        """SELECT * FROM daily_scores WHERE rider_id=?
           ORDER BY score_date DESC LIMIT 1""",
        (rider_id,),
        db_path,
    )
    if not row:
        detail = {
            "total": None,
            "level": "样本不足",
            "level_note": "尚无评分，先跑一段骑行",
            # 四维给出空壳结构，前端不必为"无分数"单独写分支
            "dimensions": {
                name: {"score": None, "max": full, "deducts": [], "note": "尚无评分"}
                for name, full in (
                    ("behavior", 40),
                    ("fatigue", 30),
                    ("trend", 20),
                    ("stability", 10),
                )
            },
        }
        return {"rider_id": rider_id, "score_date": None, **detail, "detail": detail}
    detail = json.loads(row["detail_json"] or "{}")
    return {
        "rider_id": rider_id,
        "score_date": row["score_date"],
        "total": row["total"],
        "level": row["level"],
        "behavior": row["behavior"],
        "fatigue": row["fatigue"],
        "trend": row["trend"],
        "stability": row["stability"],
        "detail": detail,
    }
