# 评分算法说明

本文解释「分数是怎么算出来的」。代码在 `backend/scoring.py`，接口层在 `backend/app.py`。

一条铁律：**手机端只负责"疑似发生了什么"，扣不扣分由后端复核决定。** 端侧做得再粗，也不会冤枉骑手。

---

## 1. 数据流

```
手机 IMU 25–50 Hz + GPS ~1 点/秒
        │  端侧轻量规则粗筛（候选事件 + 原始特征）
        ▼
POST /api/events/batch   →  后端清洗 → 类型复核 → 定置信度 → 写 events
        │                                   （deduction / confidence / status）
        ▼
每日 0 点或手动 POST /api/score/recompute/{rider_id}  →  写 daily_scores
        ▼
GET /api/score/{rider_id}（骑手端）与 /api/station/rider/{id}（站长端）读同一份
```

上传的候选事件里必须带原始特征：加速度峰值、前后 3 秒 GPS 速度序列、`accuracy`、`screen_active`、`smooth_imu`。没有这些特征，后端无法复核，只能按低置信度处理。

## 2. 清洗：先扔掉垃圾数据

| 条件 | 处理 |
| --- | --- |
| `accuracy > 30 m` | `suppressed`（城区漂移点，位置不可信） |
| 速度 `> 120 km/h` | `suppressed`（GPS 跳点） |
| 重复 `event_id` | 不覆盖，只计入 `duplicated` |
| 事件已进入 `appealed` | 不覆盖，返回 `skipped`："已申诉，等待复核，不接受覆盖" |

## 3. 置信度语义

| status | 含义 | 是否扣分 |
| --- | --- | --- |
| `confirmed` | 复核确认 | 按表扣分 |
| `low_confidence` | 数据不足以判定，只提示骑手 | **不扣分** |
| `suppressed` | 被抑制（误报 / 豁免 / 粗差） | 不扣分 |
| `appealed` | 骑手已申诉，等待复核 | 暂时不扣分 |
| `pending` | 待复核 | 不扣分 |

`confirmed` 里还能看 `confidence`（`high` / `medium` / `low`）作为数据质量标记，例如车道类事件必须 `high` 才扣分。

## 4. 事件判据与扣分

### 行为安全（满分 40，单日扣分上限 20）

| 事件 | 判据 | 扣分 | 备注 |
| --- | --- | --- | --- |
| 急刹 `harsh_brake` | 纵向加速度峰值 > 3.3 m/s² 持续 ≥ 0.4 s，**且** `gps_drop_kmh ≥ 5` | −2 | 没有对应降速 → 判为减速带/颠簸，`suppressed` |
| 超速 `speeding` ≤ 25 | 最近 5 个有效点中 ≥ 4 点 > 25 km/h 且窗口 ≥ 3 s | 0（`suppressed`） | 未超速 |
| 超速 25–28 | 同上，均值落在容差区 | 0（`low_confidence`） | 执法 10% 容差 + 平台时限压力，只提示 |
| 超速 28–35 | 同上 | −2 | `medium` |
| 超速 > 35 | 同上 | −3 | `high` |
| 玩手机 `phone_use` | 速度 > 10 km/h + 陀螺仪方差突增 + 屏幕交互 > 3 s | −2 | 无 `screen_active` → `low_confidence`；速度 ≤ 10 → `suppressed`（停车看手机不算） |
| 机动车道 `motor_lane` | OSM 标注 `cycleway=lane`/`track` 或 `bicycle=designated`，连续 ≥ 5 点 ≥ 5 s，> 10 km/h，`accuracy < 15 m` | −1 | 无车道标注路段 → **借道豁免**，`suppressed` |
| 人行道 `sidewalk` | `highway=footway`/`pedestrian`，> 8 km/h 持续 5 s | −1 | **单日上限 2 分**；< 6 km/h 判推行豁免；`smooth_imu` 降为 `low_confidence` |
| 逆行 `reverse` | 航向与近 10 秒稳定航向夹角 > 120°，> 8 km/h 持续 5 s | 0（`low_confidence`） | 零成本方案拿不到稳定航向，只提示 |
| 闯红灯 `red_light_hint` | 路口急减速特征 | 0（`low_confidence`） | 无信号灯相位数据，不做自动判定 |
| 事故 `accident` | 由人明确标记 | 0 | 进趋势维扣分，行为维不扣 |

**连续 3 天无确认事件 +5**（封顶 40）。人行道先按单日上限截断再与其它项求和，然后整体 `min(20)`：

```python
score = 40 - min(behavior_deduction, 20)
if no_confirmed_event_in_last_3_days:
    score = min(40, score + 5)
```

### 疲劳健康（满分 30）

| 规则 | 扣分 |
| --- | --- |
| 单次连续骑行 > 2 h | −5 |
| 单次连续骑行 > 3 h | −10（与上一条取大者） |
| 日累计 > 8 h | −5 |
| 日累计 > 10 h | −10 |
| 夜间骑行（22:00–6:00）每次 | −3，单日封顶 −6 |
| 两次骑行间隔 < 15 min 且出现 ≥ 3 次 | −3 |

底线 0 分。设计意图：宁可盯"连续 4 小时没休息"，也别盯"今天骑了 8 单"。

### 风险趋势（满分 20）

基线 **15**，加减后 clamp 到 0–20：

- 近 7 天事件数 vs 前 7 天：下降 +5 / 持平 0 / 上升 −5
- 近 30 天有 `accident`：−10
- 近 7 天无确认急刹/超速：+5

### 稳定性（满分 10）

- 满分 10
- 近 7 天"既没有骑行记录也没有头盔打卡"的天数（保活中断）：≥ 3 天 −5，≥ 1 天 −2

## 5. 总分与等级

```
total = behavior + fatigue + trend + stability     # 0–100
```

| 总分 | 等级 |
| --- | --- |
| ≥ 85 | 优秀 |
| ≥ 70 | 良好 |
| ≥ 55 | 注意 |
| < 55 | 高风险 |

**样本不足**优先于分数：有效骑行天数 < 3 或有效骑行次数 < 5 → 等级 `样本不足`，不评级、不进站长端高风险列表。

有效骑行天数只从 `trips` 表按 `date(start_ts)` 去重统计 —— 事件再多，没有骑行记录也不算"骑过"。

## 6. 可解释性

`daily_scores.detail_json` 保留四维明细，前端直接展开：

```json
{
  "total": 50.0,
  "level": "高风险",
  "level_note": "建议约谈、调整排班或培训",
  "date": "2026-11-30",
  "dimensions": {
    "behavior": { "score": 20, "max": 40, "deducts": [{ "type": "harsh_brake", "label": "急刹", "v": 14 }], "note": "..." },
    "fatigue":  { "score": 10, "max": 30, "deducts": [{ "type": "long_trip", "label": "连续骑行 >3 小时", "v": 10 }] },
    "trend":    { "score": 10, "max": 20, "deducts": [{ "type": "trend_up", "label": "近 7 天事件 91→99，上升", "v": 5 }] },
    "stability":{ "score": 10, "max": 10, "deducts": [] }
  }
}
```

没有任何评分记录时返回 `total: null` + 四维空壳（`score: null`），前端显示"暂无评分"，**不伪造 0 分**。

## 7. 申诉如何影响分数

```
骑手提交申诉  → events.status = 'appealed'（该条扣分暂不生效）
站长 approve  → appeals.status = 'approved'
                events.deduction = 0, status = 'suppressed'
                review_note += "申诉通过，扣分已回滚"
                original_deduction 保留（可审计）
                → 重算该日分数 → 分数回滚
站长 reject   → appeals.status = 'rejected'，events 回到 'confirmed'
                理由必填（会展示给骑手）
```

因为行为维有单日封顶 20，回滚 2 分可能只让总分 +1 —— 这是设计结果，不是 bug：封顶之后多出来的扣分本来就没生效。

## 8. 已知局限

1. GPS 城区 `accuracy` 常在 10–30 m，而车道宽 2–3 m：无法可靠做车道级判断，所以机动车道/人行道只在 `accuracy < 15 m` 且 OSM 有标注时才扣分。
2. OSM 标签覆盖率因城市而异：缺标注 → 漏判（`suppressed`），不会误判。
3. IMU 路面识别只作降置信辅助，不单独成事件。
4. 逆行、闯红灯、头盔佩戴不做自动判定（法律与精度原因）。
5. 端侧粗筛会漏事件：后端复核只能提高精度，补不回召回。

## 端侧粗筛（`/collect` 真机采集页已实现）

浏览器侧只负责"够不够像"，真正定分在后台复核：

| 候选 | 端侧触发条件 | 上传的原始特征 |
| --- | --- | --- |
| 急刹 | 线性加速度峰值 > 3.3 m/s² 持续 ≥ 0.4 s，且触发后 2 s 内 GPS 降速 ≥ 5 km/h | `peak_accel`、`gps_drop_kmh` |
| 超速 | 最近 5 个有效点中 ≥ 4 个 > 25 km/h，且窗口跨度 ≥ 3 s | `avg_speed`、`points` |

后端收到后仍会重跑 `review_event()`：加速度有峰值但 GPS 没对应降速 → 判颠簸 `suppressed`；平均速度落在 25–28 容差区 → `low_confidence` 只提示不扣分。同类事件 60 秒冷却，用来合并减速带造成的连续冲击。

本页**不采集**机动车道 / 人行道（需 OSM 路网匹配）、玩手机（需屏幕交互事件）、逆行与闯红灯（本版本按设计不自动判定）。
