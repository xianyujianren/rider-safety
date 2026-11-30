# 安全画像 · 骑手安全状态评估

> 用数据回答一个问题：**这个骑手现在安全吗？** —— 给骑手本人和站长一个看得懂、能行动的风险提示。
> 可解释 · 可申诉 · 只关怀不处罚。

课程作业（互联网思维与实践）的可运行实现：Next.js 落地页 + 骑手端 + 站长端 + FastAPI 后端。
四维评分（行为安全 40 / 疲劳健康 30 / 风险趋势 20 / 稳定性 10），每个分数都能展开到具体事件。

---

## 目录

- [三分钟跑起来](#三分钟跑起来)
- [页面与技术栈](#页面与技术栈)
- [评分规则](#评分规则)
- [演示数据](#演示数据)
- [接口清单](#接口清单)
- [验收对照（9 条）](#验收对照9-条)
- [测试与自验](#测试与自验)
- [部署（笔记本 + 校园网）](#部署笔记本--校园网)
- [隐私与边界](#隐私与边界)
- [已知局限（先说清楚没做什么）](#已知局限先说清楚没做什么)
- [目录结构](#目录结构)

---

## 三分钟跑起来

需要 Node ≥ 20、Python ≥ 3.10。

```bash
git clone https://github.com/xianyujianren/rider-safety.git
cd rider-safety

# 1) 前端依赖
npm install

# 2) 后端依赖（国内建议加镜像：pip install -r backend/requirements.txt -i https://mirrors.aliyun.com/pypi/simple/）
pip install -r backend/requirements.txt

# 3) 造演示数据（6 名骑手 / 2 个站点 / 14 天记录）
python -m backend.seed

# 4) 起后端（http://127.0.0.1:8000，接口文档 /docs）
npm run backend

# 5) 另开一个终端起前端（http://localhost:3000）
npm run dev
```

三个入口：

| 入口 | 说明 | 登录 |
| --- | --- | --- |
| `/` | 落地页（11 个板块，Liquid Glass） | — |
| `/rider` | 骑手端（390×780 手机外框演示） | 手机号 `13800000000`，验证码 `1234`，站点「XX站·中心城」 |
| `/station` | 站长端（安全画像 / 总览 / 申诉 / 干预） | 演示环境免登 |

> 后端没起也能看：两个端都内置了与 seed 一致的离线快照，此时页面顶部/标题旁会明确标注「离线快照」，不假装是实时数据。

想重置数据：

```bash
RIDER_SAFETY_RESEED=1 python -m backend.seed     # PowerShell: $env:RIDER_SAFETY_RESEED=1; python -m backend.seed
```

## 页面与技术栈

**落地页 `/`**：Sticky 导航 / Hero（conic 渐变 + 产品 mockup + 浮动卡）/ 信任 Logo / 数字条 / 功能 2×3 / 深色产品演示 / 免费开放说明 / 评价轮播 / FAQ 手风琴 / 终版 CTA / 页脚。全部 `max-w-6xl mx-auto px-6`、板块 `py-24`、滚动进入动画 `useInView{once:true, margin:"-80px"}`、移动优先、`aria-expanded`/`aria-label`/44px 命中区/reduced-motion。

**骑手端 `/rider`**：登录 → 首页安全状态卡片（等级颜色 + 总分 + 一句话建议 + 数据日期）→ 我的安全状态（半圆仪表盘 + 四维横条 + 可展开扣分明细 + 事件列表 + 3 条建议）→ 评分申诉（选事件 + 原因 + 说明，可看申诉状态）→ 头盔自查（只打标记，不上传照片）。底部胶囊 Dock。

**真机采集 `/collect`**：手机浏览器打开就能用**真实传感器**采集——`Geolocation.watchPosition` 拿位置与速度，`DeviceMotionEvent` 拿线性加速度，端侧只做粗筛（急刹：峰值 > 3.3 m/s² 持续 ≥ 0.4 s 且 2 秒内 GPS 降速 ≥ 5 km/h；超速：最近 5 个有效点中 ≥ 4 点 > 25 km/h 且跨度 ≥ 3 s），合格才入队，每 15 秒批量 `POST /api/events/batch`，判定与扣分仍在后端复核。同一套页面可「添加到主屏幕」当 PWA 用（`app/manifest.ts` + `public/sw.js`）。

**站长端 `/station`**：总览（四维卡 + 四等级计数 + 环形分布 + 高风险表 + 14 天趋势）→ 骑手画像详情（雷达图 + 扣分明细 + 30 天趋势 + 事件明细含复核说明 + 系统建议 + 干预时间线 + 排班强度拖拽 + 记录干预菜单）→ 申诉复核（通过 → 扣分置 0 并回滚分数；驳回 → **必须写理由**）→ 干预记录（7 天效果：干预有效 / 暂无改善 / 建议升级）。键盘 `1`–`4` 切视图。

**技术栈**

| 层 | 选型 |
| --- | --- |
| 前端 | Next.js 15（App Router）+ React 19 + TypeScript 5.9 + Tailwind CSS 3.4 + framer-motion 11 |
| 视觉 | Liquid Glass：暖纸底 `#f3f2ed` / 墨色 `#202929` / 真实 SVG `feDisplacementMap` 背景折射（Chromium）/ tinted 短菜单 / solid 阅读卡 / reduced-motion 与 reduced-transparency 降级 |
| 后端 | FastAPI + SQLite（WAL）+ Pydantic |
| 测试 | pytest（39 个用例，接口 + 复核 + 评分全覆盖） |

## 评分规则

四维权重 **40 / 30 / 20 / 10**，总分 100。**扣分权在后台**：手机端只上报候选事件和原始特征，定稿扣分由后端复核后写入。

### 行为安全（40，单日扣分上限 20）

| 事件 | 条件 | 扣分 | 置信度 |
| --- | --- | --- | --- |
| 急刹 | 纵向加速度峰值 > 3.3 m/s² 持续 ≥ 0.4 s **且** GPS 2 秒内降速 ≥ 5 km/h | −2/次 | medium |
| 急刹（无对应降速） | 只有加速度尖峰，速度没掉 → 判为减速带/颠簸 | 0（抑制） | suppressed |
| 超速 25–28 km/h | 执法 10% 容差 + 平台时限压力 | 0，只提示 | low |
| 超速 28–35 km/h | — | −2 | medium |
| 超速 > 35 km/h | — | −3 | high |
| 玩手机 | 速度 > 10 km/h + 陀螺仪方差突增 + 屏幕交互 > 3 s | −2/次 | medium |
| 机动车道 | OSM 标注了 `cycleway=lane` / `bicycle=designated`，连续 ≥ 5 点 ≥ 5 s，> 10 km/h，accuracy < 15 m | −1/次 | high |
| 机动车道（无车道标注路段） | 法律允许靠右借道骑行 | 0（豁免） | suppressed |
| 人行道 | `footway` / `pedestrian` 上 > 8 km/h 持续 5 s | −1/次，**单日上限 2** | medium |
| 人行道推行 | < 6 km/h 判为推行 | 0（豁免） | suppressed |
| 疑似逆行 / 疑似闯红灯 | 零成本方案拿不到稳定航向与信号灯相位 | 0，只提示 | low |
| 头盔佩戴 | 只做自查打卡，不计分 | 0 | — |

连续 3 天无确认事件 +5（行为分封顶 40）。粗差直接丢弃：`accuracy > 30 m` 或速度 `> 120 km/h`。

### 疲劳健康（30）

| 规则 | 扣分 |
| --- | --- |
| 单次连续骑行 > 2 h / > 3 h | −5 / −10 |
| 日累计 > 8 h / > 10 h | −5 / −10 |
| 夜间骑行（22:00–6:00）每次 | −3（单日封顶 −6） |
| 两次骑行间隔 < 15 min 且出现 ≥ 3 次 | −3 |

### 风险趋势（20）与稳定性（10）

- 趋势基线 15：近 7 天事件数 vs 前 7 天 —— 下降 +5 / 持平 0 / 上升 −5；近 30 天有事故 −10；近 7 天无急刹/超速 +5。
- 稳定性满分 10：近 7 天记录中断 ≥ 1 天 −2、≥ 3 天 −5。

### 等级

| 总分 | 等级 | 颜色 |
| --- | --- | --- |
| 85–100 | 优秀 | `#4f8f6b` |
| 70–84 | 良好 | `#7fb08f` |
| 55–69 | 注意 | `#c98a2e` |
| < 55 | 高风险 | `#b6483f` |
| 有效骑行 < 3 天 或 < 5 次 | 样本不足（不评级、不进高风险列表） | `#8c9a99` |

更细的算法说明（含人情味规则与置信度语义）见 [`docs/scoring.md`](docs/scoring.md)。

## 演示数据

`python -m backend.seed` 生成 2 个站点、6 名骑手、14 天记录，**四档等级 + 样本不足全部覆盖**：

| 骑手 | 站点 | 分数 | 等级 | 设计意图 |
| --- | --- | --- | --- | --- |
| 王\* | XX站·中心城 | 50 | 高风险 | 疲劳 10h+、多次急刹/超速、车道违规 |
| 赵\* | XX站·中心城 | 66 | 注意 | 隔天出车（稳定性扣分）+ 夜间骑行 |
| 刘\* | XX站·中心城 | 88 | 优秀 | 偶发急刹 |
| 徐\* | XX站·高新 | 77 | 良好 | 记录有空白 + 轻度超速 |
| 陈\* | XX站·高新 | 93 | 优秀 | 几乎无扣分 |
| 孙\* | XX站·高新 | 83 | 样本不足 | 只有 1 天记录，不评级 |

另带 1 条**待复核**申诉（王\* 减速带误判）、1 条已驳回申诉（赵\*）、3 条干预记录（已约谈 / 已调班 / 已培训，含 7 天效果）。

> **数据只覆盖「昨天起往前 14 天」，不含今天。** 这是刻意的：如果按"含今天"生成，凌晨跑 seed 时今天的班次和事件还都在未来，同一份代码两次运行会得到不同分数。现在任何时刻跑 seed 分布都一样，页面统一显示"数据更新于 &lt;最近评分日&gt;"。

## 接口清单

后端：`python -m uvicorn backend.app:app --port 8000`，自动文档 `/docs`。

**骑手端**

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/login` | 手机号 + 验证码（演示固定 `1234`）+ 站点校验 |
| GET | `/api/score/{rider_id}` | 总分 / 等级 / 四维 + 扣分明细 + 该日事件数 |
| GET | `/api/events/{rider_id}?date=` | 事件列表（不传 date → 回落到最近一次评分日） |
| GET | `/api/trips/{rider_id}?date=` | 骑行段 |
| POST | `/api/events/batch` | 候选事件批量上传（幂等：重复 `event_id` 只计 duplicated，不覆盖已申诉事件） |
| POST | `/api/trips/batch` | 骑行段批量上传 |
| POST | `/api/helmet-check` | 头盔自查打卡（只存标记，永不接收照片） |
| GET | `/api/helmet/{rider_id}` | 连打天数 / 今天是否已打卡 |
| POST | `/api/appeal` | 提交申诉（重复 pending 直接返回已有） |
| GET | `/api/appeal/{rider_id}` | 我的申诉 |

**站长端**

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/station/overview?station=` | 等级分布 / 高风险名单 / 14 天趋势（按站点隔离） |
| GET | `/api/station/rider/{rider_id}` | 画像：评分 + 事件 + 历史 + 干预 + 3 条建议 |
| GET | `/api/station/appeals?station=` | 待复核 / 已处理申诉 |
| POST | `/api/appeal/{appeal_id}/resolve` | `approve`（扣分置 0、分数回滚、原始扣分留档）/ `reject`（**理由必填**） |
| POST | `/api/intervention` | 记录干预（已约谈 / 已调班 / 已培训 + 备注） |
| GET | `/api/station/interventions?station=` | 干预记录 + 7 天效果（effective / flat / not_effective / pending） |
| GET | `/api/station/helmet-stats?station=` | 头盔自查聚合率（不含个人信息） |
| POST | `/api/score/recompute/{rider_id}?date=` | 手动重算某天分数 |
| GET | `/api/health`、`/api/audit` | 健康检查、审计日志 |

## 验收对照（9 条）

| # | 验收标准 | 怎么验证 |
| --- | --- | --- |
| 1 | 评分可解释 | 骑手端「扣分明细」/ 站长端「扣分明细」逐条列出事件、次数、分数；事件明细含复核说明 |
| 2 | 数据不足不硬评 | 用孙\*（1 天记录）登录 → 灰卡「样本不足，多骑几天再来看看」，不进高风险列表 |
| 3 | 骑手可见 | `/rider` 登录王\* → 首页卡片 50 高风险 + 一句话建议 |
| 4 | 站长可见 | `/station` 总览 → 高风险 1 人（王\* 50，主要风险：急刹） |
| 5 | 干预闭环 | 画像详情 → 记录干预 → 干预记录页看到时间线与 7 天效果徽章 |
| 6 | 不处罚 | 全站无扣款/排名/曝光字段；页头文案「只做关怀预防，不做处罚排名」 |
| 7 | 可申诉 | 骑手端提交申诉 → 站长端复核通过 → 事件 `deduction=0`、分数回滚、`original_deduction` 留档 |
| 8 | 隐私 | 骑手只拉自己的数据；站长按 `station_id` 隔离；头盔只存标记；画像导出走浏览器打印 |
| 9 | 骑行零打扰 | 界面上无推送/弹窗/语音开关；文案「骑行中静默记录，不弹窗、不语音、不覆盖导航」 |

## 测试与自验

```bash
python -m pytest backend/tests -q       # 39 passed
npx tsc --noEmit                        # 0 error
npm run build                           # 4 条路由全部静态产出
```

测试覆盖：粗差抑制、急刹速度门控、超速四档、玩手机速度门控、OSM 三态（命中 / 借道豁免 / 无缓存降级）、人行道推行豁免与单日上限、四维计算与封顶、等级阈值、样本不足、评分幂等、事件上传幂等、申诉通过/驳回/重复复核、赢家只看到自己、站点隔离、干预效果、头盔统计不含个人信息、驳回必须写理由、事件列表日期回落。

## 部署（笔记本 + 校园网）

演示形态：笔记本同时跑前后端，Cloudflare Tunnel 把 8000 端口映射成临时 HTTPS，手机 4G 和老师课后都能访问。

```bash
# 1) 起后端（0.0.0.0 便于局域网访问）
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000

# 2) 起隧道（免注册，拿到 https://xxx.trycloudflare.com）
cloudflared tunnel --url http://localhost:8000

# 3) 前端指向隧道地址
NEXT_PUBLIC_API_BASE=https://xxx.trycloudflare.com npm run dev
```

上线前检查：本机 `/docs` 能开 → 隧道域名 `/docs` 能开 → 手机 4G 能拉到分数 → 站长端有数据 → 申诉闭环走通 → seed 3–5 名骑手 → 笔记本插电关休眠 → URL 写便签。

| 症状 | 原因 |
| --- | --- |
| 请求超时 | 隧道断了，重跑 cloudflared |
| 502 | uvicorn 没起来 / 端口不对 |
| 证书错误 | 用了 `http://` 而不是隧道给的 `https://` |
| 图表空白 | 前端把 `localhost` 写死了，用相对路径 + `NEXT_PUBLIC_API_BASE` |

详见 [`docs/deploy.md`](docs/deploy.md)。

## 隐私与边界

- **只关怀不处罚**：不扣款、不排名惩罚、不公开曝光；低置信度事件只提示不扣分。
- 骑手端只能看到自己的数据（按 `rider_id`）；站长端只看本站（按 `station_id`），**看不到**头盔自查照片与个人身份信息。
- 头盔自拍在本演示里**根本不采集**：`/api/helmet-check` 只写一条打卡标记，响应里 `photo_uploaded: false`，表里没有任何照片字段。
- 导出画像走浏览器打印（`window.print`），打印样式会去掉半透明背景；正式版应在 PDF 上加"仅限内部安全管理使用"水印。
- 申诉通过只回滚扣分，不改干预记录 —— 干预是"我们对骑手做过什么"，申诉是"这条数据对不对"，两件事分开记账。

## 已知局限（先说清楚没做什么）

1. **没有 Android 原生 APK**：骑手端是 Web（可装成 PWA），真机采集页 `/collect` 已经用浏览器真实传感器跑通「采集 → 粗筛 → 上传 → 后端复核 → 站长可见」整条链路（已用 Chromium 的定位/加速度注入做过端到端验证：`harsh_brake` 候选上报后后端判 `confirmed / medium / -2`，复核说明「GPS 2 秒内降速 47.4km/h，确认急刹」）。仍缺的是原生才能稳拿的部分：前台服务保活与静默通知栏、屏幕交互事件（玩手机检测）、离线补传队列。
2. **OSM 只预置 4 条演示路段**（机动车道 / 指定自行车道 / 人行道 / 无标注道路），没有包含 Overpass 预拉取脚本。真实城市应跑 Overpass 并写入 `osm_ways`；标签覆盖率低会导致**漏判**而不是误判。
3. **运营端 `/admin` 未实现**：申诉复核和干预记录目前放在站长端。
4. **PDF 导出 = 浏览器打印**，不是服务端生成带水印 PDF。
5. **没有鉴权体系**：登录返回的 `token` 是演示用的 `demo-<rider_id>`，站长端不分账号。上生产必须加 JWT + RBAC + 速率限制。
6. **SQLite 单机**：并发写入和大数据量请换 PostgreSQL + PostGIS。
7. 逆行、闯红灯、头盔佩戴**不做自动判定**（拿不到稳定航向与信号灯相位，误判成本高于收益），只做提示或自查打卡。
8. 端侧粗筛会漏事件：后端复核只能提高精度，补不回召回。

## 目录结构

```
rider-safety/
├─ app/                        # Next.js App Router
│  ├─ layout.tsx  globals.css  icon.svg
│  ├─ page.tsx                 # 落地页
│  ├─ rider/page.tsx           # 骑手端
│  └─ station/page.tsx         # 站长端
├─ components/
│  ├─ landing/LandingPage.tsx  # 11 个板块
│  ├─ rider/RiderApp.tsx       # 5 屏 + Dock
│  ├─ station/StationApp.tsx   # 4 视图
│  └─ liquid/                  # Surface / Tinted / Solid / Button / Input / Menu / Dock / Scene / OpticFilter
├─ lib/
│  ├─ api.ts                   # 类型化接口层
│  ├─ demo.ts                  # 离线兜底快照
│  ├─ format.ts                # 等级配色 / 事件文案 / 时间格式
│  ├─ utils.ts  liquid/optics.ts
├─ backend/
│  ├─ app.py                   # FastAPI 路由
│  ├─ scoring.py               # 复核 + 四维评分 + 分级
│  ├─ db.py                    # 表结构与连接
│  ├─ seed.py                  # 演示数据
│  └─ tests/                   # 39 个用例
├─ docs/                       # scoring.md / deploy.md / screenshots
└─ tailwind.config.ts  next.config.mjs  tsconfig.json
```

---

课程作业项目，MIT License。评分规则中的法律锚点（GB 17761—2024 最高设计车速 25 km/h、地方头盔条例）仅用于设计说明，不构成法律意见。
