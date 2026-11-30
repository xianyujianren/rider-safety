# 部署与演示

目标是零成本演示：**一台笔记本跑前后端，Cloudflare Tunnel 把 8000 端口映射成一个临时 HTTPS 域名**，手机用 4G、老师课后在自己电脑上都能打开。

## 1. 本地起服务

```bash
# 终端 A：后端（0.0.0.0 便于局域网访问）
python -m backend.seed                       # 第一次先造数据
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000

# 终端 B：前端
npm run dev                                  # http://localhost:3000
```

确认：`http://127.0.0.1:8000/api/health` 返回 `{"ok": true}`，`http://127.0.0.1:8000/docs` 能打开接口文档。

## 2. 开隧道

安装 cloudflared 后（Windows：`winget install Cloudflare.cloudflared`）：

```bash
cloudflared tunnel --url http://localhost:8000
```

输出里会有一行：

```
https://random-words-1234.trycloudflare.com
```

这就是临时公网地址，免注册、免域名、自带 HTTPS，关掉终端就失效。

> 隧道只需要映射**后端 8000**。前端页面在本机跑或者另行部署；让前端指向隧道地址，避免浏览器直连 `127.0.0.1`。

## 3. 前端指向隧道

```bash
# Windows PowerShell
$env:NEXT_PUBLIC_API_BASE="https://random-words-1234.trycloudflare.com"
npm run dev

# bash
NEXT_PUBLIC_API_BASE=https://random-words-1234.trycloudflare.com npm run dev
```

也可以写进 `.env.local`（参考 `.env.example`）。改完**必须重启**前端，`NEXT_PUBLIC_*` 是构建期注入的。

三个环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NEXT_PUBLIC_API_BASE` | `http://127.0.0.1:8000` | 前端请求后端的基地址 |
| `RIDER_SAFETY_DB` | `backend/safety.db` | SQLite 文件路径（换库/测试用） |
| `RIDER_SAFETY_RESEED` | — | 设为 `1` 时 `python -m backend.seed` 会清空重写 |

## 4. 演示前检查清单

1. 本机 `http://127.0.0.1:8000/docs` 能开
2. 隧道域名 `https://xxx.trycloudflare.com/docs` 能开（手机 4G 也试一次）
3. 手机 4G 打开前端，能拉到分数（不是"离线快照"）
4. 站长端总览有数据（≥ 3 名骑手，四档等级齐全）
5. 申诉闭环走通：骑手提交 → 站长通过 → 事件扣分归零、分数回滚
6. `python -m backend.seed` 已跑（3–5 名骑手够讲）
7. 笔记本插电、关休眠（`powercfg /change standby-timeout-ac 0`）
8. 隧道 URL 写在便签上，别现找

## 5. 常见故障

| 症状 | 原因 | 处理 |
| --- | --- | --- |
| 请求超时 | 隧道断了 / 笔记本断网 | 重跑 `cloudflared tunnel --url ...`，换新 URL 记得改前端 |
| 502 Bad Gateway | uvicorn 没起来或端口不对 | `curl 127.0.0.1:8000/api/health` 自查 |
| 证书错误 | 用了 `http://` 访问隧道域名 | 隧道只给 `https://` |
| 图表/列表空白，控制台 CORS 报错 | 前端写死了 `localhost` 或未重启 | 用 `NEXT_PUBLIC_API_BASE`，改完重启 `npm run dev` |
| 页面显示"离线快照" | 前端连不上后端，自动降级到内置快照 | 这是保护机制，不是 bug；先修后端 |
| 分数全变 / 和昨天不一样 | 数据库是旧的或重跑过 seed | `RIDER_SAFETY_RESEED=1 python -m backend.seed` 重置 |

## 6. 兜底方案（现场翻车时）

1. **纯静态演示**：`npm run build && npx next start -p 3000`，前端照常；后端挂了页面仍能显示离线快照。
2. **本机截图**：`docs/screenshots/` 里已存好两端全部界面，投影直接看图讲。
3. **接口手测**：`/docs` 里逐个 Try it out，比讲页面更直观地说明"扣分由后端定稿"。

## 7. 如果要上生产

演示版刻意做了简化，正式上线至少要补：

- 换 PostgreSQL + PostGIS（并发写入、空间索引）
- 加 JWT + RBAC（现在 `token` 是 `demo-<rider_id>`，站长端不分账号）
- 消息队列 + 定时任务（现在是请求内同步重算）
- Overpass 定时拉取 OSM 路网（现在只预置 4 条演示路段）
- 服务端 PDF 生成，并在页面上加"仅限内部安全管理使用"水印
- 审计日志落独立存储（现在写在同库 `audit_log` 表）
