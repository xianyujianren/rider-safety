"""FastAPI 后端：骑手安全状态评估。

启动：
    uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
文档：
    http://localhost:8000/docs

演示级实现：单用户 + 固定验证码，生产需接统一认证。
"""

from __future__ import annotations

import json
from datetime import date as date_cls, datetime, timedelta

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import db, scoring

@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="骑手安全状态评估",
    description="四维评分 · 可解释扣分 · 干预闭环（演示级）",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # 演示：Next 前端 3000 + 隧道域名都允许
    allow_methods=["*"],
    allow_headers=["*"],
)

DEMO_SMS_CODE = "1234"


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def audit(actor: str, action: str, target: str, detail: str = "") -> None:
    db.execute(
        "INSERT INTO audit_log(actor, action, target, detail, created_at) VALUES (?,?,?,?,?)",
        (actor, action, target, detail, now_iso()),
    )


# ---------------------------------------------------------------- 模型

class LoginPayload(BaseModel):
    phone: str
    code: str
    station_id: str | None = None


class EventItem(BaseModel):
    event_id: str
    rider_id: str
    type: str
    ts: str
    lat: float | None = None
    lon: float | None = None
    speed_kmh: float | None = None
    heading: float | None = None
    accuracy: float | None = None
    raw_json: dict | str | None = None


class EventBatch(BaseModel):
    events: list[EventItem] = Field(default_factory=list)


class TripItem(BaseModel):
    trip_id: str
    rider_id: str
    start_ts: str
    end_ts: str
    distance_m: float = 0


class TripBatch(BaseModel):
    trips: list[TripItem] = Field(default_factory=list)


class HelmetPayload(BaseModel):
    rider_id: str
    date: str
    checked: bool = True


class AppealPayload(BaseModel):
    appeal_id: str | None = None
    event_id: str
    rider_id: str
    reason: str
    note: str = ""


class ResolvePayload(BaseModel):
    action: str            # approve | reject
    resolver: str = "operator"
    note: str = ""


class InterventionPayload(BaseModel):
    rider_id: str
    method: str            # 已约谈 / 已调班 / 已培训
    operator: str = "station"
    note: str = ""


# ---------------------------------------------------------------- 健康检查

@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "time": now_iso()}


# ---------------------------------------------------------------- 骑手端

@app.post("/api/login")
def login(payload: LoginPayload) -> dict:
    """手机号 + 验证码登录。演示环境验证码固定 1234（文档第 4 部分对接表里的接口）。"""
    if payload.code != DEMO_SMS_CODE:
        raise HTTPException(status_code=401, detail="验证码错误（演示环境固定 1234）")
    rider = db.query_one("SELECT * FROM riders WHERE phone=?", (payload.phone,))
    if rider is None:
        raise HTTPException(status_code=404, detail="该手机号未绑定骑手，请联系站长")
    if payload.station_id and payload.station_id != rider["station_id"]:
        raise HTTPException(status_code=403, detail="所选站点与绑定站点不一致")
    return {
        "rider_id": rider["rider_id"],
        "name": rider["name"],
        "station_id": rider["station_id"],
        "token": f"demo-{rider['rider_id']}",   # 演示用，生产换真 JWT
    }


@app.post("/api/events/batch")
def upload_events(payload: EventBatch) -> dict:
    """批量上传候选事件。

    幂等：同一 event_id 重复上传 **不覆盖** 已定稿记录 —— 否则骑手重试会把
    申诉清零的扣分"复活"。已申诉（appealed）的事件也不接受覆盖。
    """
    accepted, duplicated, skipped = 0, 0, []
    touched: set[str] = set()

    for ev in payload.events:
        existing = db.query_one("SELECT * FROM events WHERE event_id=?", (ev.event_id,))
        if existing is not None:
            duplicated += 1
            if existing["status"] == "appealed":
                skipped.append({"event_id": ev.event_id, "reason": "已申诉，等待复核，不接受覆盖"})
            continue

        raw = ev.raw_json
        raw_str = json.dumps(raw, ensure_ascii=False) if isinstance(raw, (dict, list)) else (raw or "{}")
        ev_dict = {
            "event_id": ev.event_id,
            "rider_id": ev.rider_id,
            "type": ev.type,
            "ts": ev.ts,
            "lat": ev.lat,
            "lon": ev.lon,
            "speed_kmh": ev.speed_kmh,
            "heading": ev.heading,
            "accuracy": ev.accuracy,
            "raw_json": raw_str,
        }
        reviewed = scoring.review_event(ev_dict)

        db.execute(
            """INSERT INTO events
                 (event_id, rider_id, type, ts, lat, lon, speed_kmh, heading, accuracy,
                  raw_json, confidence, deduction, original_deduction, status, review_note, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                ev.event_id, ev.rider_id, ev.type, ev.ts, ev.lat, ev.lon,
                ev.speed_kmh, ev.heading, ev.accuracy, raw_str,
                reviewed["confidence"], reviewed["deduction"], reviewed["deduction"],
                reviewed["status"], reviewed["review_note"], now_iso(),
            ),
        )
        accepted += 1
        touched.add(ev.ts[:10])

    for day in touched:
        for rid in {ev.rider_id for ev in payload.events}:
            scoring.recompute_score(rid, day)

    return {"ok": True, "accepted": accepted, "duplicated": duplicated, "skipped": skipped}


@app.post("/api/trips/batch")
def upload_trips(payload: TripBatch) -> dict:
    """上传骑行段（GPS >5km/h 连续段切分结果），用于疲劳分与"有效骑行天数"。"""
    added = 0
    days: set[tuple[str, str]] = set()
    for t in payload.trips:
        db.execute(
            """INSERT OR IGNORE INTO trips(trip_id, rider_id, start_ts, end_ts, distance_m, source)
               VALUES (?,?,?,?,?,'gps')""",
            (t.trip_id, t.rider_id, t.start_ts, t.end_ts, t.distance_m),
        )
        added += 1
        days.add((t.rider_id, t.start_ts[:10]))
    for rid, day in days:
        scoring.recompute_score(rid, day)
    return {"ok": True, "accepted": added}


@app.post("/api/helmet-check")
def helmet_check(payload: HelmetPayload) -> dict:
    """只存"今天自查过"这个标记。照片留手机本地，永不进后端。"""
    db.execute(
        """INSERT INTO helmet_checks(rider_id, check_date, checked, created_at)
           VALUES (?,?,?,?)
           ON CONFLICT(rider_id, check_date) DO UPDATE SET checked=excluded.checked""",
        (payload.rider_id, payload.date, 1 if payload.checked else 0, now_iso()),
    )
    return {"ok": True, "stored": "marker-only", "photo_uploaded": False}


@app.get("/api/helmet/{rider_id}")
def helmet_status(rider_id: str) -> dict:
    rows = db.query(
        """SELECT check_date FROM helmet_checks
           WHERE rider_id=? AND checked=1 ORDER BY check_date DESC""",
        (rider_id,),
    )
    dates = {r["check_date"] for r in rows}
    streak = 0
    cursor = date_cls.today()
    while cursor.isoformat() in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return {"rider_id": rider_id, "streak": streak, "checked_today": date_cls.today().isoformat() in dates}


@app.get("/api/score/{rider_id}")
def get_score(rider_id: str) -> dict:
    rider = db.query_one("SELECT * FROM riders WHERE rider_id=?", (rider_id,))
    if rider is None:
        raise HTTPException(status_code=404, detail="骑手不存在")
    latest = scoring.latest_score(rider_id)

    # 统计口径跟随「这条评分自己的日期」，而不是服务器今天：
    # 演示数据是 pre 前生成的，跨过零点后仍要和展示的分数对得上。
    day = latest.get("score_date") or scoring.parse_day(None).isoformat()
    events = db.query(
        """SELECT event_id, type, ts, speed_kmh, confidence, deduction, status, review_note
           FROM events WHERE rider_id=? AND date(ts)=?
           ORDER BY ts DESC""",
        (rider_id, day),
    )
    hints = [e for e in events if e["status"] == "low_confidence" or e["deduction"] == 0]
    latest["rider"] = {
        "rider_id": rider["rider_id"],
        "name": rider["name"],
        "station_id": rider["station_id"],
    }
    latest["hint_count"] = len(hints)
    latest["event_count"] = len(events)
    latest["date"] = day
    return latest


@app.get("/api/events/{rider_id}")
def list_events(rider_id: str, date: str | None = Query(default=None)) -> dict:
    if date is None:
        # 不传日期时看「最近一次有评分的那天」，而不是服务器今天 ——
        # 否则演示数据跨过零点就变成空白页，看起来像功能坏了。
        latest = scoring.latest_score(rider_id)
        day = latest.get("score_date") or scoring.parse_day(None).isoformat()
    else:
        day = scoring.parse_day(date).isoformat()
    rows = db.query(
        """SELECT event_id, type, ts, lat, lon, speed_kmh, accuracy, confidence,
                  deduction, status, review_note
           FROM events WHERE rider_id=? AND date(ts)=? ORDER BY ts DESC""",
        (rider_id, day),
    )
    for r in rows:
        r["label"] = scoring.EVENT_LABEL.get(r["type"], r["type"])
    return {"rider_id": rider_id, "date": day, "events": rows}


@app.get("/api/trips/{rider_id}")
def list_trips(rider_id: str, date: str | None = Query(default=None)) -> dict:
    day = scoring.parse_day(date).isoformat()
    rows = db.query(
        """SELECT * FROM trips WHERE rider_id=? AND date(start_ts)=? ORDER BY start_ts""",
        (rider_id, day),
    )
    return {"rider_id": rider_id, "date": day, "trips": rows, "count": len(rows)}


@app.post("/api/appeal")
def submit_appeal(payload: AppealPayload) -> dict:
    ev = db.query_one("SELECT * FROM events WHERE event_id=?", (payload.event_id,))
    if ev is None:
        raise HTTPException(status_code=404, detail="事件不存在")
    if ev["rider_id"] != payload.rider_id:
        raise HTTPException(status_code=403, detail="只能申诉自己的事件")

    existing = db.query_one(
        "SELECT * FROM appeals WHERE event_id=? AND status='pending'", (payload.event_id,)
    )
    if existing:
        return {"ok": True, "appeal_id": existing["appeal_id"], "message": "已有待复核申诉"}

    appeal_id = payload.appeal_id or f"ap_{payload.event_id}"
    db.execute(
        """INSERT INTO appeals(appeal_id, event_id, rider_id, reason, note, status, created_at)
           VALUES (?,?,?,?,?,'pending',?)""",
        (appeal_id, payload.event_id, payload.rider_id, payload.reason, payload.note, now_iso()),
    )
    # 关键：把事件标成 appealed —— 扣分保留但不生效，复核通过才清零
    db.execute("UPDATE events SET status='appealed' WHERE event_id=?", (payload.event_id,))
    audit(payload.rider_id, "appeal_submit", payload.event_id, payload.reason)
    return {"ok": True, "appeal_id": appeal_id, "message": "已提交，等待运营复核"}


@app.get("/api/appeal/{rider_id}")
def my_appeals(rider_id: str) -> dict:
    rows = db.query(
        """SELECT a.*, e.type, e.ts, e.deduction, e.original_deduction
           FROM appeals a LEFT JOIN events e ON e.event_id = a.event_id
           WHERE a.rider_id=? ORDER BY a.created_at DESC""",
        (rider_id,),
    )
    for r in rows:
        r["label"] = scoring.EVENT_LABEL.get(r.get("type"), r.get("type") or "")
    return {"rider_id": rider_id, "appeals": rows}


# ---------------------------------------------------------------- 站长端 / 运营端

@app.get("/api/station/overview")
def station_overview(station: str | None = Query(default=None)) -> dict:
    """总览：等级分布 + 高风险列表 + 30 天高风险趋势。按站点隔离。"""
    where, args = ("WHERE r.station_id = ?", (station,)) if station else ("", ())

    riders = db.query(
        f"""SELECT r.rider_id, r.name, r.station_id,
                  s.total, s.level, s.score_date, s.behavior, s.fatigue, s.trend, s.stability
           FROM riders r
           LEFT JOIN daily_scores s
             ON s.rider_id = r.rider_id
            AND s.score_date = (SELECT MAX(score_date) FROM daily_scores x WHERE x.rider_id = r.rider_id)
           {where}
           ORDER BY COALESCE(s.total, 999) ASC""",
        args,
    )

    dist: dict[str, int] = {lv: 0 for lv in scoring.LEVELS}
    for r in riders:
        dist[r["level"] or "样本不足"] = dist.get(r["level"] or "样本不足", 0) + 1
    total_riders = len(riders)

    def count_level(lv: str) -> int:
        return sum(1 for r in riders if r["level"] == lv)

    high_risk = []
    for r in riders:
        if r["level"] != "高风险":
            continue
        main = db.query_one(
            """SELECT type, COUNT(*) AS n FROM events
               WHERE rider_id=? AND status='confirmed' AND deduction>0
                 AND date(ts) >= date('now','-7 day','localtime')
               GROUP BY type ORDER BY n DESC LIMIT 1""",
            (r["rider_id"],),
        )
        high_risk.append(
            {
                "rider_id": r["rider_id"],
                "name": r["name"],
                "total": r["total"],
                "level": r["level"],
                "main_risk": scoring.EVENT_LABEL.get((main or {}).get("type", ""), "多项风险"),
                "main_risk_count": (main or {}).get("n", 0),
            }
        )

    trend = db.query(
        """SELECT score_date AS date, COUNT(*) AS n FROM daily_scores
           WHERE level='高风险' GROUP BY score_date ORDER BY score_date DESC LIMIT 30"""
    )
    trend.reverse()

    return {
        "station": station,
        "total_riders": total_riders,
        "rated_riders": sum(1 for r in riders if r["level"] != "样本不足"),
        "distribution": dist,
        "high_risk": high_risk,
        "trend": trend,
        "levels": [
            {"level": lv, "n": count_level(lv), "pct": round(count_level(lv) / total_riders * 100) if total_riders else 0}
            for lv in ("优秀", "良好", "注意", "高风险")
        ],
    }


@app.get("/api/station/rider/{rider_id}")
def station_rider_detail(rider_id: str) -> dict:
    rider = db.query_one("SELECT * FROM riders WHERE rider_id=?", (rider_id,))
    if rider is None:
        raise HTTPException(status_code=404, detail="骑手不存在")

    score = scoring.latest_score(rider_id)
    events = db.query(
        """SELECT event_id, type, ts, lat, lon, speed_kmh, accuracy, confidence,
                  deduction, status, review_note
           FROM events WHERE rider_id=? ORDER BY ts DESC LIMIT 50""",
        (rider_id,),
    )
    for e in events:
        e["label"] = scoring.EVENT_LABEL.get(e["type"], e["type"])

    history = db.query(
        """SELECT score_date, total FROM daily_scores
           WHERE rider_id=? AND total IS NOT NULL
           ORDER BY score_date DESC LIMIT 30""",
        (rider_id,),
    )
    history.reverse()

    interventions = db.query(
        "SELECT * FROM interventions WHERE rider_id=? ORDER BY created_at DESC", (rider_id,)
    )

    return {
        "rider": rider,
        "score": score,
        "events": events,
        "history": history,
        "interventions": interventions,
        "suggestions": build_suggestions(score, events),
    }


def build_suggestions(score: dict, events: list[dict]) -> list[str]:
    tips: list[str] = []
    dims = score.get("detail", {}).get("dimensions", {})
    fatigue = dims.get("fatigue", {})
    behavior = dims.get("behavior", {})

    if fatigue.get("deducts"):
        tips.append("疲劳分下滑：优先调整连续骑行时长与夜间班次")
    if any(e["type"] == "harsh_brake" for e in events[:20]):
        tips.append("急刹集中在近 7 天：可提示保持车距、提前观察路口")
    if behavior.get("deducts"):
        tips.append("行为分有扣分事件：建议结合详情页逐条复盘，而非直接处罚")
    if not tips:
        tips.append("暂无明确风险点，保持每周查看一次画像即可")
    if len(tips) < 3:
        tips.append("低置信度事件只做提示，不进入扣分，可在详情页核对")
    return tips[:3]


@app.get("/api/station/appeals")
def station_appeals(station: str | None = Query(default=None)) -> dict:
    where, args = ("WHERE r.station_id = ?", (station,)) if station else ("", ())
    rows = db.query(
        f"""SELECT a.*, r.name AS rider_name, e.type, e.ts, e.deduction, e.original_deduction
            FROM appeals a
            JOIN riders r ON r.rider_id = a.rider_id
            LEFT JOIN events e ON e.event_id = a.event_id
            {where}
            ORDER BY CASE a.status WHEN 'pending' THEN 0 ELSE 1 END, a.created_at DESC""",
        args,
    )
    for r in rows:
        r["label"] = scoring.EVENT_LABEL.get(r.get("type"), r.get("type") or "")
    return {"appeals": rows, "pending": sum(1 for r in rows if r["status"] == "pending")}


@app.post("/api/appeal/{appeal_id}/resolve")
def resolve_appeal(appeal_id: str, payload: ResolvePayload) -> dict:
    appeal = db.query_one("SELECT * FROM appeals WHERE appeal_id=?", (appeal_id,))
    if appeal is None:
        raise HTTPException(status_code=404, detail="申诉不存在")
    if appeal["status"] != "pending":
        raise HTTPException(status_code=409, detail=f"该申诉已处理（{appeal['status']}）")
    if payload.action not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="action 只能是 approve 或 reject")
    # 驳回必须写理由：骑手要能看懂"为什么不算误判"，否则申诉就变成了黑箱
    if payload.action == "reject" and not payload.note.strip():
        raise HTTPException(status_code=400, detail="驳回需要填写理由，骑手会看到这段话")

    if payload.action == "approve":
        db.execute(
            """UPDATE appeals SET status='approved', resolved_at=?, resolver=?, resolution_note=?
               WHERE appeal_id=?""",
            (now_iso(), payload.resolver, payload.note, appeal_id),
        )
        # 扣分清零，但 original_deduction 保留 → 可审计"这分为什么变过"
        db.execute(
            """UPDATE events SET deduction=0, status='suppressed',
                                review_note=COALESCE(review_note,'') || ' | 申诉通过，扣分已回滚'
               WHERE event_id=?""",
            (appeal["event_id"],),
        )
        ev = db.query_one("SELECT ts FROM events WHERE event_id=?", (appeal["event_id"],))
        if ev:
            scoring.recompute_score(appeal["rider_id"], ev["ts"][:10])
        audit(payload.resolver, "appeal_approve", appeal["event_id"], payload.note)
    elif payload.action == "reject":
        db.execute(
            """UPDATE appeals SET status='rejected', resolved_at=?, resolver=?, resolution_note=?
               WHERE appeal_id=?""",
            (now_iso(), payload.resolver, payload.note, appeal_id),
        )
        db.execute(
            "UPDATE events SET status='confirmed' WHERE event_id=?", (appeal["event_id"],)
        )
        audit(payload.resolver, "appeal_reject", appeal["event_id"], payload.note)
    else:
        raise HTTPException(status_code=400, detail="action 只能是 approve / reject")

    return {"ok": True, "appeal_id": appeal_id, "status": payload.action}


@app.post("/api/intervention")
def record_intervention(payload: InterventionPayload) -> dict:
    db.execute(
        """INSERT INTO interventions(rider_id, method, operator, note, created_at, follow_up_result)
           VALUES (?,?,?,?,?,'pending')""",
        (payload.rider_id, payload.method, payload.operator, payload.note, now_iso()),
    )
    audit(payload.operator, "intervention", payload.rider_id, f"{payload.method} {payload.note}".strip())
    return {"ok": True}


@app.get("/api/station/interventions")
def station_interventions(station: str | None = Query(default=None)) -> dict:
    """干预记录 + 7 天效果判定：介入后 7 天等级是否回升。"""
    where, args = ("WHERE r.station_id = ?", (station,)) if station else ("", ())
    rows = db.query(
        f"""SELECT i.*, r.name AS rider_name FROM interventions i
            JOIN riders r ON r.rider_id = i.rider_id
            {where}
            ORDER BY i.created_at DESC LIMIT 50""",
        args,
    )
    for r in rows:
        r["effect"] = intervention_effect(r)
    return {
        "interventions": rows,
        "effective": sum(1 for r in rows if r["effect"]["result"] == "effective"),
        "pending": sum(1 for r in rows if r["effect"]["result"] == "pending"),
    }


def intervention_effect(record: dict) -> dict:
    """对比干预当天与 7 天后的总分/等级。数据不足时返回 pending。"""
    created = record["created_at"][:10]
    before = db.query_one(
        """SELECT total, level FROM daily_scores WHERE rider_id=? AND score_date <= ?
           ORDER BY score_date DESC LIMIT 1""",
        (record["rider_id"], created),
    )
    after = db.query_one(
        """SELECT total, level FROM daily_scores WHERE rider_id=? AND score_date > ?
           ORDER BY score_date ASC LIMIT 1""",
        (record["rider_id"], created),
    )
    if not before or not after:
        return {"result": "pending", "note": "干预后尚无新评分，7 天后再看"}
    delta = (after["total"] or 0) - (before["total"] or 0)
    if delta >= 5:
        return {"result": "effective", "note": f"干预后总分 {before['total']}→{after['total']}", "delta": delta}
    if delta <= -5:
        return {"result": "not_effective", "note": f"总分继续下降 {before['total']}→{after['total']}", "delta": delta}
    return {"result": "flat", "note": f"总分基本持平 {before['total']}→{after['total']}", "delta": delta}


@app.get("/api/station/helmet-stats")
def helmet_stats(station: str | None = Query(default=None)) -> dict:
    """只给聚合完成率，不给任何个人记录 —— 隐私边界。"""
    where, args = ("AND r.station_id = ?", (station,)) if station else ("", ())
    row = db.query_one(
        f"""SELECT
              (SELECT COUNT(*) FROM riders r WHERE 1=1 {where}) AS riders,
              (SELECT COUNT(*) FROM helmet_checks h JOIN riders r ON r.rider_id=h.rider_id
                WHERE h.check_date=date('now','localtime') AND h.checked=1 {where}) AS checked""",
        args + args,
    ) or {"riders": 0, "checked": 0}
    riders = int(row["riders"] or 0)
    checked = int(row["checked"] or 0)
    return {
        "riders": riders,
        "checked_today": checked,
        "rate": round(checked / riders * 100) if riders else 0,
        "note": "仅聚合统计，不含个人照片或记录",
    }


@app.post("/api/score/recompute/{rider_id}")
def recompute(rider_id: str, date: str | None = Query(default=None)) -> dict:
    return scoring.recompute_score(rider_id, date)


@app.get("/api/audit")
def audit_log(limit: int = 50) -> dict:
    return {"logs": db.query("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,))}
