"""事件复核：置信度分级 + 扣分规则 + 借道/推行豁免。"""

from __future__ import annotations

from backend import db, scoring


def ev(**kw) -> dict:
    base = {
        "type": "harsh_brake",
        "speed_kmh": 18.0,
        "accuracy": 8.0,
        "raw_json": {},
    }
    base.update(kw)
    return base


# ---------------------------------------------------------------- 清洗

def test_粗差被抑制而不扣分(tmpdb):
    r = scoring.review_event(ev(type="harsh_brake", accuracy=45, raw_json={"gps_drop_kmh": 9}), tmpdb)
    assert r["status"] == "suppressed"
    assert r["deduction"] == 0


def test_速度跳点被抑制(tmpdb):
    r = scoring.review_event(ev(type="speeding", speed_kmh=180, raw_json={"avg_speed": 180}), tmpdb)
    assert r["status"] == "suppressed"


# ---------------------------------------------------------------- 急刹

def test_急刹需要GPS速度对应下降(tmpdb):
    ok = scoring.review_event(ev(raw_json={"gps_drop_kmh": 6.4}), tmpdb)
    assert (ok["confidence"], ok["deduction"], ok["status"]) == ("medium", 2.0, "confirmed")

    # 只有加速度尖峰、GPS 无降速 → 判颠簸，抑制
    bump = scoring.review_event(ev(raw_json={"gps_drop_kmh": 0.8}), tmpdb)
    assert bump["status"] == "suppressed"
    assert bump["deduction"] == 0
    assert "颠簸" in bump["review_note"]


# ---------------------------------------------------------------- 超速分档

def test_超速四档(tmpdb):
    def run(avg):
        return scoring.review_event(ev(type="speeding", speed_kmh=avg, raw_json={"avg_speed": avg}), tmpdb)

    assert run(24.0)["status"] == "suppressed"
    low = run(26.4)
    assert (low["deduction"], low["status"]) == (0.0, "low_confidence")
    assert "容差区" in low["review_note"]
    assert run(31.6)["deduction"] == 2.0
    assert run(41.0)["deduction"] == 3.0
    assert run(41.0)["confidence"] == "high"


# ---------------------------------------------------------------- 玩手机

def test_玩手机速度门控与屏幕证据(tmpdb):
    on_bike = scoring.review_event(
        ev(type="phone_use", speed_kmh=16, raw_json={"screen_active": True}), tmpdb
    )
    assert (on_bike["deduction"], on_bike["status"]) == (2.0, "confirmed")

    no_evidence = scoring.review_event(ev(type="phone_use", speed_kmh=16, raw_json={}), tmpdb)
    assert no_evidence["deduction"] == 0
    assert no_evidence["status"] == "low_confidence"

    stopped = scoring.review_event(
        ev(type="phone_use", speed_kmh=3, raw_json={"screen_active": True}), tmpdb
    )
    assert stopped["status"] == "suppressed"


# ---------------------------------------------------------------- 逆行 / 闯红灯 / 头盔

def test_逆行与闯红灯只提示(tmpdb):
    for etype in ("reverse", "red_light_hint"):
        r = scoring.review_event(ev(type=etype), tmpdb)
        assert r["deduction"] == 0
        assert r["status"] == "low_confidence"


def test_事故不扣行为分(tmpdb):
    r = scoring.review_event(ev(type="accident"), tmpdb)
    assert (r["deduction"], r["status"]) == (0.0, "confirmed")


# ---------------------------------------------------------------- 路网匹配

CENTER = (30.2605, 120.1600)


def _way(way_id, highway, bicycle, cycleway, lat, lon):
    geom = {
        "type": "LineString",
        "coordinates": [[lon - 0.0012, lat], [lon, lat], [lon + 0.0012, lat]],
    }
    db.execute(
        "INSERT INTO osm_ways(way_id,highway,bicycle,cycleway,geometry) VALUES (?,?,?,?,?)",
        (way_id, highway, bicycle, cycleway, __import__("json").dumps(geom)),
    )


def test_无路网缓存时车道类事件只提示(tmpdb):
    r = scoring.review_event(ev(type="motor_lane", lat=CENTER[0], lon=CENTER[1]), tmpdb)
    assert r["status"] == "low_confidence"
    assert r["deduction"] == 0


def test_机动车道有非机动车道才扣分(tmpdb):
    _way("w_lane", "secondary", None, "lane", CENTER[0], CENTER[1])
    r = scoring.review_event(
        ev(type="motor_lane", lat=CENTER[0], lon=CENTER[1], speed_kmh=18), tmpdb
    )
    assert (r["deduction"], r["confidence"]) == (1.0, "high")


def test_无车道标注时借道豁免(tmpdb):
    _way("w_plain", "residential", None, None, CENTER[0], CENTER[1])
    r = scoring.review_event(
        ev(type="motor_lane", lat=CENTER[0], lon=CENTER[1], speed_kmh=18), tmpdb
    )
    assert r["status"] == "suppressed"
    assert r["deduction"] == 0
    assert "借道" in r["review_note"]


def test_人行道推行豁免与骑行扣分(tmpdb):
    _way("w_foot", "footway", None, None, CENTER[0], CENTER[1])

    push = scoring.review_event(
        ev(type="sidewalk", lat=CENTER[0], lon=CENTER[1], speed_kmh=4), tmpdb
    )
    assert push["status"] == "suppressed"

    ride = scoring.review_event(
        ev(type="sidewalk", lat=CENTER[0], lon=CENTER[1], speed_kmh=11), tmpdb
    )
    assert (ride["deduction"], ride["status"]) == (1.0, "confirmed")


def test_非人行道路段不判人行道(tmpdb):
    _way("w_road", "residential", None, None, CENTER[0], CENTER[1])
    r = scoring.review_event(
        ev(type="sidewalk", lat=CENTER[0], lon=CENTER[1], speed_kmh=11), tmpdb
    )
    assert r["status"] == "suppressed"
