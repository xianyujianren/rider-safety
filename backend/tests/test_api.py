"""API 端到端：上传幂等、申诉闭环、站点隔离、隐私边界。"""

from __future__ import annotations

from backend import db


def _event(event_id="e1", etype="harsh_brake", ts="2026-01-12T09:00:00", **kw):
    body = {
        "event_id": event_id,
        "rider_id": "r_test",
        "type": etype,
        "ts": ts,
        "speed_kmh": 18.0,
        "accuracy": 8.0,
        "raw_json": {"gps_drop_kmh": 6.4},
    }
    body.update(kw)
    return body


def test_健康检查(client):
    assert client.get("/api/health").json()["ok"] is True


def test_登录校验手机号与站点(client):
    ok = client.post("/api/login", json={"phone": "13900000000", "code": "1234"})
    assert ok.status_code == 200
    assert ok.json()["rider_id"] == "r_test"

    bad_code = client.post("/api/login", json={"phone": "13900000000", "code": "9999"})
    assert bad_code.status_code == 401

    bad_station = client.post(
        "/api/login", json={"phone": "13900000000", "code": "1234", "station_id": "别的站"}
    )
    assert bad_station.status_code == 403


def test_事件上传幂等且不覆盖已申诉事件(client):
    first = client.post("/api/events/batch", json={"events": [_event()]}).json()
    assert first["accepted"] == 1

    again = client.post("/api/events/batch", json={"events": [_event()]}).json()
    assert again["duplicated"] == 1
    assert again["accepted"] == 0

    row = db.query_one("SELECT deduction FROM events WHERE event_id='e1'")
    assert row["deduction"] == 2.0

    # 提交申诉后，重传同一 event_id 不得把扣分复活
    client.post(
        "/api/appeal",
        json={"event_id": "e1", "rider_id": "r_test", "reason": "事件误判", "note": "减速带"},
    )
    replay = client.post("/api/events/batch", json={"events": [_event()]}).json()
    assert len(replay["skipped"]) == 1
    assert "已申诉" in replay["skipped"][0]["reason"]
    row = db.query_one("SELECT status,deduction FROM events WHERE event_id='e1'")
    assert row["status"] == "appealed"


def test_申诉通过后扣分回滚且保留原始扣分(client):
    client.post("/api/events/batch", json={"events": [_event()]})
    appeal = client.post(
        "/api/appeal",
        json={"event_id": "e1", "rider_id": "r_test", "reason": "事件误判", "note": "减速带"},
    ).json()
    appeal_id = appeal["appeal_id"]

    # 重复提交同一事件不再新建
    dup = client.post(
        "/api/appeal",
        json={"event_id": "e1", "rider_id": "r_test", "reason": "事件误判"},
    ).json()
    assert dup["appeal_id"] == appeal_id

    res = client.post(
        f"/api/appeal/{appeal_id}/resolve", json={"action": "approve", "resolver": "运营"}
    )
    assert res.status_code == 200

    row = db.query_one("SELECT status,deduction,original_deduction,review_note FROM events WHERE event_id='e1'")
    assert row["status"] == "suppressed"
    assert row["deduction"] == 0
    assert row["original_deduction"] == 2.0      # 审计可查
    assert "申诉通过" in row["review_note"]

    # 已处理的申诉不能重复复核
    again = client.post(f"/api/appeal/{appeal_id}/resolve", json={"action": "reject"})
    assert again.status_code == 409


def test_申诉驳回维持原判(client):
    client.post("/api/events/batch", json={"events": [_event()]})
    appeal_id = client.post(
        "/api/appeal", json={"event_id": "e1", "rider_id": "r_test", "reason": "数据错误"}
    ).json()["appeal_id"]
    client.post(f"/api/appeal/{appeal_id}/resolve", json={"action": "reject", "note": "证据充分"})
    row = db.query_one("SELECT status,deduction FROM events WHERE event_id='e1'")
    assert row["status"] == "confirmed"
    assert row["deduction"] == 2.0


def test_驳回必须写理由且不改变事件状态(client):
    client.post("/api/events/batch", json={"events": [_event()]})
    appeal_id = client.post(
        "/api/appeal", json={"event_id": "e1", "rider_id": "r_test", "reason": "事件误判"}
    ).json()["appeal_id"]

    # 空理由 → 400，且申诉仍是待复核（骑手要能看懂"为什么不算误判"）
    r = client.post(f"/api/appeal/{appeal_id}/resolve", json={"action": "reject", "note": "   "})
    assert r.status_code == 400
    assert "理由" in r.json()["detail"]
    row = db.query_one("SELECT status FROM appeals WHERE appeal_id=?", (appeal_id,))
    assert row["status"] == "pending"

    # 非法 action → 400，不改状态
    r = client.post(f"/api/appeal/{appeal_id}/resolve", json={"action": "maybe", "note": "x"})
    assert r.status_code == 400

    # 写了理由才允许驳回
    r = client.post(
        f"/api/appeal/{appeal_id}/resolve",
        json={"action": "reject", "note": "GPS 连续 4 点 >28km/h，维持原判"},
    )
    assert r.status_code == 200
    row = db.query_one("SELECT status,resolution_note FROM appeals WHERE appeal_id=?", (appeal_id,))
    assert row["status"] == "rejected"
    assert "维持原判" in row["resolution_note"]


def test_事件列表不传日期时回落到最近评分日(client):
    # 只造「过去某天」的数据：不传 date 也必须能看到那天的记录，而不是空白
    client.post("/api/events/batch", json={"events": [_event(ts="2026-01-05T09:00:00")]})
    client.post("/api/score/recompute/r_test", params={"date": "2026-01-05"})
    r = client.get("/api/events/r_test").json()
    assert r["date"] == "2026-01-05"
    assert len(r["events"]) == 1
    score = client.get("/api/score/r_test").json()
    assert score["event_count"] == 1


def test_头盔自查只存标记不传照片(client):
    today = __import__("datetime").date.today().isoformat()
    r = client.post("/api/helmet-check", json={"rider_id": "r_test", "date": today}).json()
    assert r["photo_uploaded"] is False
    row = db.query_one("SELECT * FROM helmet_checks WHERE rider_id='r_test'")
    assert "photo" not in row and "image" not in row
    status = client.get("/api/helmet/r_test").json()
    assert status["streak"] >= 1


def test_骑手只看到自己的申诉(client):
    client.post("/api/events/batch", json={"events": [_event()]})
    client.post(
        "/api/appeal",
        json={"event_id": "e1", "rider_id": "r_test", "reason": "事件误判"},
    )
    mine = client.get("/api/appeal/r_test").json()
    assert len(mine["appeals"]) == 1
    other = client.get("/api/appeal/r_other").json()
    assert other["appeals"] == []


def test_站长端按站点隔离(client):
    db.execute(
        "INSERT INTO riders(rider_id,name,phone,station_id,created_at) VALUES (?,?,?,?,?)",
        ("r_b", "外站*", "13900000001", "站点B", "2026-01-01T00:00:00"),
    )
    a = client.get("/api/station/overview", params={"station": "站点A"}).json()
    b = client.get("/api/station/overview", params={"station": "站点B"}).json()
    assert a["total_riders"] == 1
    assert b["total_riders"] == 1
    assert [x["name"] for x in a["high_risk"]] == ["测试*"] or a["high_risk"] == []


def test_干预记录与7天效果(client):
    posted = client.post(
        "/api/intervention",
        json={"rider_id": "r_test", "method": "已约谈", "note": "注意车距"},
    )
    assert posted.status_code == 200
    rows = client.get("/api/station/interventions", params={"station": "站点A"}).json()
    assert rows["interventions"][0]["method"] == "已约谈"
    assert rows["interventions"][0]["effect"]["result"] in ("pending", "effective", "flat", "not_effective")


def test_头像自查统计只给聚合(client):
    client.post("/api/helmet-check", json={"rider_id": "r_test", "date": "2026-01-12"})
    stats = client.get("/api/station/helmet-stats", params={"station": "站点A"}).json()
    assert "rate" in stats
    assert "rider_id" not in str(stats)      # 不暴露个人记录


def test_分数接口返回四维与等级说明(client):
    body = client.get("/api/score/r_test").json()
    assert body["level"] == "样本不足"
    assert body["detail"]["level_note"]
    assert set(body["detail"]["dimensions"]) == {"behavior", "fatigue", "trend", "stability"}
