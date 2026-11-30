# -*- coding: utf-8 -*-
"""生成「延续性动画」翻页版 HTML 演示。

核心：手机上只有一个常驻的 #mover，页面里只放空的 slot；
翻页时把 mover 的 transform 从上一页 slot 的位置/尺寸补间到下一页 slot——
看起来就是同一台手机从这页"飞"到下一页，而不是整页硬切。
键盘 ← → ↑ ↓ / 空格 / PageUp、PageDown / Home、End 翻页，F 全屏。

产物 `演示_安骑链SafeRide.html`（单文件，图片内嵌，视频相对路径）。
"""

from __future__ import annotations

import os

from .build_html import MEMBERS, b64_jpeg, esc
from .deck_fx import CSS_FX, JS_FX_ALL

COURSE = r"D:\CollegeCourses\Internet Thinking and Practice"
OUT = os.path.join(COURSE, "演示_安骑链SafeRide.html")

PAGES = [
    dict(id="cover", kind="cover", eyebrow="互联网思维与实践 · 小组项目",
         title="安全，<br>才是最快的送达。",
         lead="用「行为安全 · 疲劳健康 · 风险趋势 · 稳定性」四维评分，给骑手和站长一个可解释、可申诉、只关怀不处罚的安全状态。",
         shot=None),
    dict(id="s1", eyebrow="01 / 问题", title="骑手在「快」的赛道上，<br>没有人为「稳」买单",
         lead="三条来源不同的痛点，指向同一个结构性缺口：安全行为没有被计量、没有被定价、没有被交易。",
         stats=[("1,000 万+", "外卖骑手规模"), ("7—15 天", "小额事故结案"), ("0 元", "安全行为的收益")],
         shot=None),
    dict(id="s2", eyebrow="02 / 骑手端", title="首页只回答一个问题：<br>我今天安不安全",
         lead="登录后第一屏就是结论——等级、总分、一句能行动的建议。不推送、不弹窗、不打断骑行。",
         shot="rider-home.png", pos="left", tone="teal"),
    dict(id="s3", eyebrow="03 / 骑手端", title="每扣一分，<br>都能翻到证据",
         lead="四维加权 100 分；点开扣分明细，能看到是哪一条事件、什么时间、什么速度、后端为什么这么判。",
         shot="rider-status.png", pos="right", tone="red"),
    dict(id="s4", eyebrow="04 / 骑手端", title="不服就申诉，<br>分数可以回滚",
         lead="选事件、选原因、写一句说明；状态从「待复核」到「已通过 · 分数已回滚」，原始扣分留档可审计。",
         shot="rider-appeal.png", pos="center", tone="amber"),
    dict(id="s5", eyebrow="05 / 真机采集", title="规则在端侧跑，<br>定稿权在后台",
         lead="浏览器直接读定位与加速度，端侧只挑「可能的事件」上传，以免伪造扣分；判定与扣分全在后端复核。",
         shot="collector.png", pos="left", tone="teal"),
    dict(id="s6", eyebrow="06 / 站长端", title="站长要的不是报表，<br>是这周该找谁聊",
         lead="等级分布、高风险名单、14 天趋势，点开任一个人就是完整画像。",
         shot="station-overview.png", pos="right", tone="violet"),
    dict(id="s7", eyebrow="07 / 站长端", title="画像：雷达图、明细、<br>趋势、干预时间线",
         lead="扣分明细逐条可核；排班强度可直接拖拽调整，记录成「已调班」，7 天后自动算效果。",
         shot="station-detail.png", pos="center", tone="teal"),
    dict(id="s8", eyebrow="08 / 站长端", title="申诉复核：通过即回滚，<br>驳回必须写理由",
         lead="通过 → 扣分置 0、分数重算；驳回 → 必须填写理由，这段话骑手看得到。",
         shot="station-appeals.png", pos="left", tone="amber"),
    dict(id="s9", eyebrow="09 / 站长端", title="干预记录：<br>7 天后自己会回答有没有用",
         lead="已约谈 / 已调班 / 已培训 + 备注；系统比对干预前后的总分，给出「干预有效 / 暂无改善」。",
         shot="station-interventions.png", pos="right", tone="green"),
    dict(id="s10", eyebrow="10 / 对外", title="给骑手一个看得懂的入口",
         lead="落地页把「只做关怀预防、不做处罚排名」写在最显眼的地方，两个入口分别进骑手端与站长端。",
         shot="landing.png", pos="center", tone="violet"),
    dict(id="s11", kind="video", eyebrow="11 / 真实操作", title="50 秒，<br>从登录走到分数回滚",
         lead="不是 PPT 动画：真实点击、真实接口、真实入库。"),
    dict(id="s12", kind="closing", eyebrow="12 / 结语", title="让每一次平安送达，<br>都有迹可循、有利可图",
         lead="可解释、可申诉、可干预——三条都做到了，安全才不再是口号。",
         stats=[("39", "自动化测试"), ("20", "后端接口"), ("6", "演示骑手"), ("0", "前端报错")]),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#0b1a1d;--paper:#f5f4ef;--grey:#93a6a3;--accent:#5ea89e;--line:rgba(140,160,157,.18)}
html,body{height:100%}
body{background:var(--ink);color:var(--paper);overflow:hidden;
font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
#bar{position:fixed;top:0;left:0;height:2px;width:0;background:#5ea89e;z-index:90;transition:width .5s ease}
#dots{position:fixed;right:20px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;
gap:9px;z-index:80}
#dots button{width:7px;height:7px;border-radius:99px;border:0;background:rgba(200,220,216,.26);
cursor:pointer;transition:.3s;padding:0}
#dots button.on{background:#9ed8cb;height:20px}
#deck{position:relative;height:100%;width:100%}
.page{position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr;gap:4vw;
align-items:center;padding:0 7vw;opacity:0;visibility:hidden;transition:opacity .5s ease}
.page.pos-left{grid-template-columns:.9fr 1.1fr}
.page.pos-left .txt{order:2}
.page.pos-center{grid-template-columns:1fr;justify-items:center;text-align:center;padding:0 4vw}
.page.pos-center .txt{max-width:900px}
.page.pos-center .slot{width:min(92vw,1180px);height:min(56vh,530px)}
.page.on{opacity:1;visibility:visible}
.page.solo{grid-template-columns:1fr;max-width:1180px;margin:0 auto}
.eyebrow{color:#7fd3c6;font-size:.78rem;letter-spacing:.22em;text-transform:uppercase;
font-weight:700;margin-bottom:1rem}
h1{font-size:clamp(2.2rem,5.4vw,4.6rem);line-height:1.04;letter-spacing:-.03em;font-weight:800}
h2{font-size:clamp(1.6rem,3.2vw,2.9rem);line-height:1.14;letter-spacing:-.02em;font-weight:800}
p.lead{margin-top:1.3rem;color:#aebebb;font-size:clamp(.95rem,1.15vw,1.1rem);line-height:1.75;max-width:44ch}
.stats{display:flex;gap:3rem;margin-top:2.6rem;flex-wrap:wrap}
.stats b{display:block;font-family:ui-monospace,monospace;font-size:clamp(1.5rem,2.4vw,2.2rem);
letter-spacing:-.02em}
.stats span{color:var(--accent);font-size:.8rem;font-weight:700}
.meta{margin-top:2.4rem;color:#6f827f;font-size:.86rem;line-height:1.9}
.slot{position:relative;width:100%;height:min(74vh,680px)}
.cue{position:fixed;left:7vw;bottom:4vh;color:#5f7370;font-size:.74rem;letter-spacing:.18em;z-index:70}
#stage{position:fixed;inset:0;pointer-events:none;z-index:40}
#tone{position:fixed;inset:0;z-index:0;pointer-events:none;transition:background 1.1s ease;
background:radial-gradient(70% 60% at 78% 22%,#1d4a4b 0%,#0b1a1d 60%)}
#tone::after{content:'';position:absolute;inset:0;
background:linear-gradient(160deg,rgba(255,255,255,.05),transparent 46%),
repeating-linear-gradient(90deg,rgba(255,255,255,.028) 0 1px,transparent 1px 96px)}
#grain{position:fixed;inset:0;z-index:1;pointer-events:none;opacity:.35;
background-image:radial-gradient(rgba(255,255,255,.045) 1px,transparent 1px);
background-size:3px 3px}
#mover{position:absolute;top:0;left:0;transform-origin:top left;will-change:transform;
transition:transform .72s cubic-bezier(.22,.75,.15,1),opacity .3s ease}
#mover img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain;
border-radius:26px;box-shadow:0 40px 90px -50px #000;opacity:0;transition:opacity .38s ease}
#mover img.on{opacity:1}
.video{grid-column:1/-1;width:100%;max-width:1080px;margin:0 auto;border-radius:16px;overflow:hidden;
box-shadow:0 40px 90px -60px #000}
.video video{display:block;width:100%;aspect-ratio:16/9;background:#000}
@media (max-width:900px){
  .page{grid-template-columns:1fr;padding:82px 7vw 96px;align-content:center;overflow-y:auto}
  .slot{height:min(46vh,420px);width:100%}
  #mover{display:none}
  .page .inline{display:block}
}
@media (prefers-reduced-motion:reduce){#mover{transition:none}}
"""

JS = """
const pages = [...document.querySelectorAll('.page')];
const mover = document.getElementById('mover');
const imgs = [...mover.querySelectorAll('img')];
const bar = document.getElementById('bar');
const dots = [...document.querySelectorAll('#dots button')];
const cue = document.querySelector('.cue');
const toneEl = document.getElementById('tone');
const TONES = {
  teal:  'radial-gradient(58% 52% at 82% 18%,#2b6f70 0%,#123a3c 34%,#0a191c 68%),radial-gradient(50% 46% at 12% 88%,#1b4a4a 0%,transparent 70%)',
  red:   'radial-gradient(58% 52% at 16% 22%,#7d3a33 0%,#3a1f1d 36%,#0a191c 70%),radial-gradient(50% 46% at 88% 86%,#4a2a26 0%,transparent 70%)',
  amber: 'radial-gradient(56% 50% at 50% 16%,#8a6526 0%,#3d2f18 36%,#0a191c 72%),radial-gradient(50% 46% at 82% 88%,#3f3320 0%,transparent 70%)',
  green: 'radial-gradient(58% 52% at 80% 20%,#2f6d4d 0%,#153527 36%,#0a191c 70%),radial-gradient(50% 46% at 14% 86%,#1e4534 0%,transparent 70%)',
  violet:'radial-gradient(58% 52% at 20% 20%,#4b3e86 0%,#241f45 36%,#0a191c 72%),radial-gradient(50% 46% at 86% 88%,#2f2957 0%,transparent 70%)',
  base:  'radial-gradient(60% 54% at 62% 26%,#1f5354 0%,#12302f 38%,#0a191c 72%),radial-gradient(50% 46% at 18% 90%,#173a3c 0%,transparent 70%)',
};
let cur = 0, busy = false, active = 0;   // active = 当前生效的 img 索引

function slotOf(page) {
  const s = page.querySelector('.slot');
  if (!s) return null;
  const r = s.getBoundingClientRect();
  if (r.width < 8 || r.height < 8) return null;
  return r;
}
function place(rect, animate) {
  if (!rect) { mover.style.opacity = '0'; mover.style.visibility = 'hidden'; return; }
  const natural = imgs[active].naturalWidth ? imgs[active] : null;
  const w = natural ? natural.naturalWidth : rect.width;
  const h = natural ? natural.naturalHeight : rect.height;
  const scale = Math.min(rect.width / w, rect.height / h);
  const x = rect.left + (rect.width - w * scale) / 2;
  const y = rect.top + (rect.height - h * scale) / 2;
  if (!animate) mover.style.transition = 'none';
  mover.style.visibility = 'visible';
  mover.style.opacity = '1';
  mover.style.width = w + 'px';
  mover.style.height = h + 'px';
  mover.style.transform = `translate(${x}px,${y}px) scale(${scale})`;
  if (!animate) requestAnimationFrame(() => { mover.style.transition = ''; });
}
function setImage(src) {
  if (!src) { mover.style.opacity = '0'; mover.style.visibility = 'hidden'; return; }
  if (imgs[active].getAttribute('src') === src) { mover.style.visibility = 'visible'; mover.style.opacity = '1'; return; }
  const next = 1 - active;
  imgs[next].src = src;
  imgs[next].classList.add('on');
  imgs[active].classList.remove('on');
  active = next;
}
function go(n, animate = true) {
  n = Math.max(0, Math.min(pages.length - 1, n));
  if (n === cur && animate) return;
  const target = pages[n];
  pages[cur].classList.remove('on');
  target.classList.add('on');
  cur = n;
  bar.style.width = ((n + 1) / pages.length * 100) + '%';
  dots.forEach((d, i) => d.classList.toggle('on', i === n));
  if (cue) cue.style.opacity = n === 0 ? '1' : '0';
  const tn = target.dataset.tone || 'base';
  toneEl.style.background = TONES[tn] || TONES.base;
  const rect = slotOf(target);
  const src = target.dataset.shot;
  if (!animate || !rect) {
    mover.style.transition = 'none';
    setImage(src || '');
    place(rect, false);
    return;
  }
  setImage(src || '');
  requestAnimationFrame(() => requestAnimationFrame(() => place(rect, true)));
}
function step(d) {
  if (busy) return;
  busy = true;
  setTimeout(() => { busy = false; }, 380);
  go(cur + d);
}
addEventListener('keydown', (e) => {
  const k = e.key;
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(k)) { e.preventDefault(); step(1); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(k)) { e.preventDefault(); step(-1); }
  else if (k === 'Home') { e.preventDefault(); go(0); }
  else if (k === 'End') { e.preventDefault(); go(pages.length - 1); }
  else if (k === 'f' || k === 'F') {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
    else document.exitFullscreen && document.exitFullscreen();
  }
});
let wLock = 0;
addEventListener('wheel', (e) => {
  const now = Date.now();
  if (now - wLock < 620) return;
  if (Math.abs(e.deltaY) < 12) return;
  wLock = now;
  step(e.deltaY > 0 ? 1 : -1);
}, { passive: true });
addEventListener('resize', () => { const r = slotOf(pages[cur]); if (r) place(r, false); });
dots.forEach((d, i) => d.addEventListener('click', () => go(i)));
imgs.forEach((im) => im.addEventListener('load', () => {
  const r = slotOf(pages[cur]);
  if (r) place(r, false);
}));
imgs[0].classList.add('on');
go(0, false);
"""


def page_html(p, idx: int) -> str:
    kind = p.get("kind", "shot")
    shot = p.get("shot")
    src = b64_jpeg(shot, width=1000) if shot else ""
    stats = ""
    if p.get("stats"):
        stats = '<div class="stats">' + "".join(
            "<div><b>%s</b><span>%s</span></div>" % (esc(a), esc(b)) for a, b in p["stats"]
        ) + "</div>"
    tag = "h1" if kind == "cover" else "h2"
    head = (
        '<div><div class="eyebrow">%s</div>' % esc(p.get("eyebrow", ""))
        + "<%s>%s</%s>" % (tag, p["title"], tag)
        + '<p class="lead">%s</p>' % esc(p["lead"])
        + stats
        + ('<p class="meta">第六组 · %s</p>' % esc("、".join(MEMBERS)) if kind == "cover" else "")
        + "</div>"
    )
    if kind in ("cover", "closing"):
        return '<section class="page solo" data-index="%d" style="align-content:center">%s</section>' % (idx, head)
    if kind == "video":
        return (
            '<section class="page solo" data-index="%d">%s'
            '<div class="video"><video controls playsinline preload="metadata" '
            'src="演示视频_安骑链SafeRide.mp4"></video></div></section>' % (idx, head)
        )
    if not src:
        return ('<section class="page solo" data-index="%d" data-tone="%s">'
                '<div class="txt"><div class="eyebrow">%s</div><h2>%s</h2>'
                '<p class="lead">%s</p>%s</div></section>'
                % (idx, esc(p.get("tone", "")), esc(p.get("eyebrow", "")),
                   p["title"], esc(p["lead"]), stats))
    pos = p.get("pos", "right")
    cls = "pos-left" if pos == "left" else ("pos-center" if pos == "center" else "")
    return (
        '<section class="page %s" data-index="%d" data-shot="%s" data-tone="%s">'
        '<div class="txt"><div class="eyebrow">%s</div><h2>%s</h2><p class="lead">%s</p></div>'
        '<div class="slot"></div></section>'
        % (cls, idx, src, esc(p.get("tone", "")), esc(p.get("eyebrow", "")), p["title"], esc(p["lead"]))
    )


def build() -> str:
    body = "\n".join(page_html(p, i) for i, p in enumerate(PAGES))
    dots = "".join('<button aria-label="第 %d 页"></button>' % (i + 1) for i in range(len(PAGES)))
    parts = [
        '<!doctype html>',
        '<html lang="zh-CN"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>安骑链 SafeRide · 演示</title>',
        '<style>' + CSS + '</style></head>',
        '<body>',
        '<div id="tone"></div><div id="grain"></div><div id="bar"></div>',
        '<nav id="dots">' + dots + '</nav>',
        '<main id="deck">' + body + '</main>',
        '<div id="stage"><div id="mover"><img alt=""><img alt=""></div></div>',
        '<div class="cue">← → 翻页 ｜ F 全屏</div>',
        '<script>' + JS + JS_FX_ALL + '</script>',
        '</body></html>',
    ]
    doc = chr(10).join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return OUT


if __name__ == "__main__":
    path = build()
    print("已生成：", path, "%.2f MB" % (os.path.getsize(path) / 1048576))
