# -*- coding: utf-8 -*-
"""长滚动叙事版演示（学习 Gemini 宣传片 + 21 个网页动效的做法）。

结构：scroll-snap 一段一屏，手机用 sticky 跟随并在段落间左/中/右换位；
文字按字符/按行显现、图片裁剪蒙版擦除、数字滚动、背景视差、横向画廊、
无限跑马灯；视频段落滚到即自动全屏播放。
"""

from __future__ import annotations

import os

from .build_html import MEMBERS, b64_jpeg, esc

COURSE = r"D:\CollegeCourses\Internet Thinking and Practice"
OUT = os.path.join(COURSE, "演示_安骑链SafeRide.html")

SECTIONS = [
    dict(kind="hero", id="hero", tone="teal",
         kicker="互联网思维与实践 · 小组项目",
         title="安全，才是最快的送达。",
         lead="四维评分 · 可解释扣分 · 可申诉回滚 · 站长干预闭环",
         meta="第六组 · " + "、".join(MEMBERS)),
    dict(kind="split", id="p1", tone="red", pos="left", shot="rider-home.png",
         num="01", kicker="骑手端 · 首页",
         title="一屏就给出结论",
         lead="50 分 / 高风险 / 一句能行动的建议。不推送、不弹窗、不打断骑行。",
         facts=[("16", "条今日事件"), ("3", "条仅提示"), ("11-30", "数据日期")]),
    dict(kind="split", id="p2", tone="amber", pos="right", shot="rider-status.png",
         num="02", kicker="骑手端 · 安全状态",
         title="每扣一分都翻得到证据",
         lead="四维加权 100 分：行为 40 · 疲劳 30 · 趋势 20 · 稳定 10。点开明细，能看到事件、时间、速度与复核说明。",
         facts=[("20/40", "行为安全"), ("10/30", "疲劳健康"), ("10/20", "风险趋势")]),
    dict(kind="split", id="p3", tone="green", pos="center", shot="rider-appeal.png",
         num="03", kicker="骑手端 · 申诉",
         title="不服就申诉，分数可以回滚",
         lead="选事件、选原因、写一句说明；待复核 → 已通过 · 分数已回滚，原始扣分留档可审计。",
         facts=[("待复核", "提交即冻结扣分"), ("原扣分", "留档可追溯"), ("已回滚", "通过即刻生效")]),
    dict(kind="split", id="p4", tone="teal", pos="left", shot="collector.png",
         num="04", kicker="真机采集 · 端侧粗筛",
         title="规则在端侧跑，定稿权在后台",
         lead="浏览器读真实定位与加速度；端侧只挑「可能的事件」上传，判定与扣分全在后端复核。",
         facts=[("3.3", "m/s² 急刹阈值"), ("5", "km/h 降速确认"), ("60s", "冷却合并")]),
    dict(kind="split", id="p5", tone="violet", pos="right", shot="station-overview.png",
         num="05", kicker="站长端 · 总览",
         title="这周该找谁聊",
         lead="等级分布、高风险名单、14 天趋势；点开任一个人就是完整画像。",
         facts=[("3", "本站骑手"), ("1", "高风险"), ("14 天", "趋势窗口")]),
    dict(kind="split", id="p6", tone="teal", pos="center", shot="station-detail.png",
         num="06", kicker="站长端 · 画像",
         title="雷达图、明细、趋势、时间线",
         lead="扣分逐条可核；排班强度可拖拽调整，记录成「已调班」，7 天后自动算效果。",
         facts=[("40/30/20/10", "四维权重"), ("7 天", "效果观察"), ("3 条", "系统建议")]),
    dict(kind="gallery", id="gallery", tone="violet",
         kicker="真实界面 · 9 张",
         title="横向滑一遍，全是跑起来的截图"),
    dict(kind="split", id="p7", tone="amber", pos="left", shot="station-appeals.png",
         num="07", kicker="站长端 · 申诉复核",
         title="通过即回滚，驳回必须写理由",
         lead="通过 → 扣分置 0、分数重算；驳回 → 必填理由，这段话骑手看得到。",
         facts=[("通过", "扣分归零"), ("驳回", "必填理由"), ("留痕", "审计可查")]),
    dict(kind="split", id="p8", tone="green", pos="right", shot="station-interventions.png",
         num="08", kicker="站长端 · 干预",
         title="7 天后自己会回答有没有用",
         lead="已约谈 / 已调班 / 已培训 + 备注；系统比对干预前后总分，给出「干预有效 / 暂无改善」。",
         facts=[("3 种", "干预方式"), ("7 天", "自动回看"), ("0 罚款", "只关怀不处罚")]),
    dict(kind="slug", id="slug1", text="四维评分　·　可解释扣分　·　可申诉回滚　·　站长干预闭环　·　只关怀不处罚　·"),
    dict(kind="split", id="p9", tone="violet", pos="left", shot="landing.png",
         num="09", kicker="对外 · 落地页",
         title="把承诺写在最显眼的地方",
         lead="两个入口分别进骑手端与站长端；全部功能免费，不设付费套餐。",
         facts=[("免费", "全部功能"), ("2 个", "演示入口"), ("0 元", "不设套餐")]),
    dict(kind="video", id="video", tone="teal",
         kicker="真实操作 · 50 秒",
         title="从登录走到分数回滚",
         lead="不是 PPT 动画：真实点击、真实接口、真实入库。滚到这里会自动播放。"),
    dict(kind="stats", id="stats", tone="teal",
         kicker="落地验证", title="不是概念稿",
         items=[("39", "自动化测试全绿"), ("20", "后端接口"), ("6", "演示骑手"), ("0", "前端控制台报错"),
                ("5,900", "行代码"), ("9", "真实界面截图")]),
    dict(kind="close", id="close", tone="green",
         kicker="结语", title="让每一次平安送达，都有迹可循、有利可图",
         lead="可解释、可申诉、可干预——三条都做到了，安全才不是口号。"),
]

TONES = {
    "teal": ("#1d4a4b", "#0b1a1d"),
    "red": ("#4a2320", "#0b1a1d"),
    "amber": ("#43331a", "#0b1a1d"),
    "green": ("#1a4230", "#0b1a1d"),
    "violet": ("#2b2450", "#0b1a1d"),
}

GALLERY = [
    ("rider-home.png", "骑手端首页"), ("rider-status.png", "四维与明细"),
    ("rider-appeal.png", "申诉"), ("collector.png", "真机采集"),
    ("station-overview.png", "站长总览"), ("station-detail.png", "骑手画像"),
    ("station-appeals.png", "申诉复核"), ("station-interventions.png", "干预记录"),
    ("landing.png", "落地页"),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#0b1a1d;--paper:#f4f3ee;--grey:#93a6a3;--accent:#7fd3c6;--line:rgba(140,160,157,.16)}
html{scroll-behavior:smooth}
body{background:var(--ink);color:var(--paper);overflow-x:hidden;
font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
#bg{position:fixed;inset:0;z-index:0;transition:background 1.1s ease;
background:radial-gradient(60% 54% at 62% 26%,#1f5354 0%,#12302f 38%,#0b1a1d 72%)}
#bg::after{content:'';position:absolute;inset:0;
background:linear-gradient(160deg,rgba(255,255,255,.05),transparent 46%),
repeating-linear-gradient(90deg,rgba(255,255,255,.025) 0 1px,transparent 1px 92px)}
#bgpar{position:fixed;inset:-10%;z-index:0;pointer-events:none;opacity:.55;will-change:transform}
#bgpar::before,#bgpar::after{content:'';position:absolute;border-radius:50%;filter:blur(60px)}
#bgpar::before{width:52vw;height:52vw;left:-8vw;top:8vh;
background:radial-gradient(circle,rgba(127,211,198,.26),transparent 68%);
animation:drift1 26s ease-in-out infinite alternate}
#bgpar::after{width:46vw;height:46vw;right:-6vw;bottom:2vh;
background:radial-gradient(circle,rgba(196,85,74,.20),transparent 68%);
animation:drift2 34s ease-in-out infinite alternate}
@keyframes drift1{from{transform:translate3d(0,0,0) scale(1)}to{transform:translate3d(6vw,-6vh,0) scale(1.12)}}
@keyframes drift2{from{transform:translate3d(0,0,0) scale(1.05)}to{transform:translate3d(-5vw,5vh,0) scale(.95)}}
#bar{position:fixed;top:0;left:0;height:2px;background:var(--accent);z-index:90;width:0}
#fsbtn{position:fixed;right:20px;top:18px;z-index:95;border:1px solid rgba(200,220,216,.3);
background:rgba(11,26,29,.55);color:var(--paper);border-radius:99px;padding:8px 14px;
font-size:.78rem;cursor:pointer;backdrop-filter:blur(6px)}
#fsbtn:hover{border-color:var(--accent)}
section{position:relative;z-index:2;min-height:100vh;display:flex;flex-direction:column;
justify-content:center;padding:12vh 7vw}
.kicker{color:var(--accent);font-size:.76rem;letter-spacing:.24em;text-transform:uppercase;
font-weight:700;margin-bottom:1.1rem}
h1{font-size:clamp(2.4rem,6vw,5.4rem);line-height:1.02;letter-spacing:-.035em;font-weight:800}
h2{font-size:clamp(1.6rem,3.4vw,3rem);line-height:1.12;letter-spacing:-.025em;font-weight:800}
p.lead{margin-top:1.3rem;color:#b3c3c0;font-size:clamp(.95rem,1.1vw,1.08rem);line-height:1.78;
max-width:46ch}
.mask{display:block;overflow:hidden}
.mask>span{display:block;transform:translateY(105%);transition:transform 1s cubic-bezier(.16,.86,.3,1)}
.in .mask>span{transform:none}
.ch{display:inline-block;opacity:0;transform:translateY(.5em);
transition:opacity .5s ease,transform .7s cubic-bezier(.2,1.3,.4,1)}
.in .ch{opacity:1;transform:none}
.fade{opacity:0;transform:translateY(16px);transition:opacity .8s ease,transform .8s ease}
.in .fade{opacity:1;transform:none}
.hero{min-height:100vh;justify-content:center}
.hero .lead{margin-top:1.6rem;color:#9fd8cc;font-size:clamp(1rem,1.5vw,1.35rem)}
.hero .meta{margin-top:3rem;color:#6f827f;font-size:.86rem}
.split{display:grid;grid-template-columns:1fr 1fr;gap:5vw;align-items:center}
.split.center{grid-template-columns:1fr;justify-items:center;text-align:center}
.split.center .txt{max-width:820px}
.split.center .slot{height:min(46vh,430px)}
.split .txt{order:1}
.split.left .txt{order:2}
.split .slot{order:2;width:100%;height:min(74vh,660px)}
.split.left .slot{order:1}
.num{font-family:ui-monospace,monospace;font-size:.8rem;color:#7fd3c6;letter-spacing:.2em}
.facts{display:flex;gap:2.4rem;margin-top:2.2rem;flex-wrap:wrap}
.rail{display:flex;align-items:center;gap:1rem;margin-top:2.4rem;color:#6f827f;font-size:.74rem;
letter-spacing:.14em}
.rail .rnum{font-family:ui-monospace,monospace;color:#7fd3c6;font-size:.9rem}
.rail .rline{flex:var(--rail-grow,1);height:1px;background:linear-gradient(90deg,rgba(127,211,198,.55),transparent);
max-width:180px;min-width:60px}
.rail .rtag{padding:.22rem .6rem;border:1px solid rgba(127,211,198,.28);border-radius:99px}
.rail .dim{color:#5f7370;border-color:rgba(140,160,157,.18)}
.facts b{display:block;font-family:ui-monospace,monospace;font-size:clamp(1.1rem,1.8vw,1.6rem)}
.facts span{color:#7d928f;font-size:.78rem}
#phone{position:fixed;left:0;top:0;z-index:3;pointer-events:none;opacity:0;will-change:transform;
transform-origin:top left;transition:transform 1s cubic-bezier(.19,1.1,.24,1),opacity .5s ease}
#phone img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;
border-radius:24px;box-shadow:0 50px 110px -60px #000;opacity:0;transition:opacity .45s ease}
#phone img.on{opacity:1}
.gallery{overflow:hidden}
.gal{display:flex;gap:2.2rem;overflow-x:auto;scroll-snap-type:x mandatory;
padding:3vh 0 4vh;scrollbar-width:none}
.gal::-webkit-scrollbar{display:none}
.gal figure{flex:0 0 auto;scroll-snap-align:center;width:min(46vw,520px)}
.gal img{width:100%;border-radius:16px;box-shadow:0 40px 90px -60px #000;
transition:transform .9s cubic-bezier(.2,.8,.2,1);transform:scale(.94)}
.gal figure.in img{transform:scale(1)}
.gal figcaption{margin-top:.8rem;color:#8fa4a1;font-size:.82rem}
.slug{border-top:1px solid var(--line);border-bottom:1px solid var(--line);overflow:hidden;
padding:2.2vh 0;display:block}
.slug .track{display:flex;gap:3rem;white-space:nowrap;font-size:clamp(1rem,1.6vw,1.5rem);
color:#9fd8cc;animation:slide 26s linear infinite;will-change:transform}
@keyframes slide{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.video{width:100%;max-width:1120px;margin:2.2rem auto 0;border-radius:14px;overflow:hidden;
box-shadow:0 50px 110px -60px #000;background:#000}
.video video{display:block;width:100%;aspect-ratio:16/9;background:#000}
.stats .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:2rem 3rem;margin-top:2.4rem}
.stats b{display:block;font-family:ui-monospace,monospace;font-size:clamp(1.8rem,3vw,2.8rem);
letter-spacing:-.02em;color:var(--paper)}
.stats span{color:#7d928f;font-size:.82rem}
.close{text-align:center;align-items:center}
@media (max-width:900px){
  section{padding:10vh 7vw}
  .split{grid-template-columns:1fr;gap:2vh}
  .split .txt,.split.left .txt{order:1}
  #phone{display:none}
  .split .slot{display:none}
  .gal figure{width:78vw}
  .stats .grid{grid-template-columns:repeat(2,1fr)}
}
@media (prefers-reduced-motion:reduce){
  *{transition:none!important;animation:none!important}
}
"""

JS = """
const secs = [...document.querySelectorAll('section')];
const bg = document.getElementById('bg');
const bgpar = document.getElementById('bgpar');
const bar = document.getElementById('bar');
const phone = document.getElementById('phone');
const imgs = [...phone.querySelectorAll('img')];
let active = 0;

function chars(el) {
  if (el.dataset.c) return;
  el.dataset.c = '1';
  el.innerHTML = el.innerHTML.replace(/([^<\\s])/g, '<i class="ch">$1</i>');
}

function reveal(s) {
  s.classList.add('in');
  s.querySelectorAll('.fade,.mask').forEach((el, i) => {
    el.style.transitionDelay = (0.1 + i * 0.09) + 's';
  });
  const v = s.querySelector('video');
  if (v) { v.muted = true; v.play().catch(() => {}); }
}
function hide(s) {
  const v = s.querySelector('video');
  if (v) v.pause();
}
const io = new IntersectionObserver((es) => {
  es.forEach((e) => {
    if (e.isIntersecting) {
      reveal(e.target);
      const t = e.target.dataset.tone || 'teal';
      bg.style.background = 'radial-gradient(60% 54% at 62% 26%,' + t + ' 0%,#12302f 38%,#0b1a1d 72%)';
    } else hide(e.target);
  });
}, { threshold: 0.45 });
secs.forEach((s) => io.observe(s));

/* 手机：粘性跟随 + 段落间换位 */
function slotOf(s) { return s.querySelector('.slot'); }
function place(anim) {
  const s = secs.find((x) => x.getBoundingClientRect().top > -window.innerHeight * 0.4 &&
                            x.getBoundingClientRect().top < window.innerHeight * 0.4);
  if (!s) return;
  const slot = slotOf(s);
  if (!slot) { phone.style.opacity = '0'; return; }
  const r = slot.getBoundingClientRect();
  if (r.width < 8) { phone.style.opacity = '0'; return; }
  const im = imgs[active];
  const nw = im.naturalWidth || r.width, nh = im.naturalHeight || r.height;
  const k = Math.min(r.width / nw, r.height / nh);
  phone.style.opacity = '1';
  phone.style.width = nw + 'px';
  phone.style.height = nh + 'px';
  phone.style.transform = `translate(${r.left + (r.width - nw * k) / 2}px,${r.top + (r.height - nh * k) / 2}px) scale(${k})`;
}
function setShot(name) {
  if (!name) { phone.style.opacity = '0'; return; }
  const src = SHOTS[name];
  if (!src) { phone.style.opacity = '0'; return; }
  const i = src ? src : '';
  if (imgs[active].getAttribute('src') === i) { phone.style.opacity = '1'; return; }
  const nx = 1 - active;
  imgs[nx].src = i;
  imgs[nx].classList.add('on');
  imgs[active].classList.remove('on');
  active = nx;
}
const shotsIO = new IntersectionObserver((es) => {
  es.forEach((e) => {
    if (e.isIntersecting) {
      const n = e.target.dataset.shot;
      if (n) setShot(n);
      requestAnimationFrame(() => place(true));
    }
  });
}, { threshold: 0.3 });
secs.forEach((s) => shotsIO.observe(s));

addEventListener('scroll', () => {
  const y = window.scrollY;
  const max = document.body.scrollHeight - window.innerHeight;
  bar.style.width = (y / max * 100) + '%';
  bgpar.style.transform = 'translate3d(0,' + (-y * 0.06) + 'px,0)';
  place(true);
}, { passive: true });
addEventListener('resize', () => place(false));

/* 键盘 */
addEventListener('keydown', (e) => {
  const i = secs.findIndex((s) => Math.abs(s.getBoundingClientRect().top) < window.innerHeight * 0.4);
  const go = (n) => secs[Math.max(0, Math.min(secs.length - 1, n))].scrollIntoView({ behavior: 'smooth' });
  if (['ArrowDown', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); go(i + 1); }
  else if (['ArrowUp', 'PageUp'].includes(e.key)) { e.preventDefault(); go(i - 1); }
  else if (e.key === 'Home') { e.preventDefault(); go(0); }
  else if (e.key === 'End') { e.preventDefault(); go(secs.length - 1); }
});
document.getElementById('fsbtn').onclick = () => {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen();
  else document.exitFullscreen();
};
addEventListener('keydown', (e) => {
  if (e.key === 'f' || e.key === 'F') document.getElementById('fsbtn').click();
});
place(false);
"""


def shots_js() -> str:
    items = []
    for name, _ in GALLERY:
        src = b64_jpeg(name, width=1200)
        items.append('"%s":"%s"' % (name, src))
    return "const SHOTS={" + ",".join(items) + "};"


def sec_html(s, idx):
    kind = s["kind"]
    tone = TONES.get(s.get("tone", "teal"), TONES["teal"])[0]
    kick = '<div class="kicker mask fade"><span>%s</span></div>' % esc(s.get("kicker", ""))
    num = '<div class="num fade">%s</div>' % esc(s["num"]) if s.get("num") else ""
    title = s.get("title", "")
    if not title:
        t1 = ""
    elif kind in ("hero", "close"):
        t1 = '<h1 class="mask"><span>%s</span></h1>' % esc(title)
    else:
        t1 = '<h2 class="mask"><span>%s</span></h2>' % esc(title)
    lead = '<p class="lead fade">%s</p>' % esc(s.get("lead", "")) if s.get("lead") else ""

    if kind == "hero":
        return ('<section class="hero" id="%s" data-tone="%s">%s%s%s'
                '<p class="meta fade">%s</p></section>'
                % (s["id"], tone, kick, t1, lead, esc(s.get("meta", ""))))

    if kind == "split":
        facts = ""
        if s.get("facts"):
            facts = '<div class="facts fade">' + "".join(
                "<div><b>%s</b><span>%s</span></div>" % (esc(a), esc(b)) for a, b in s["facts"]
            ) + "</div>"
        rail = ('<div class="rail fade"><div class="rnum">%s</div><div class="rline"></div>'
                '<div class="rtag">%s</div><div class="rtag dim">%s</div></div>'
                % (esc(s.get("num", "")), esc(s.get("kicker", "")), esc((s.get("facts") or [("", "")])[0][1])))
        cls = "split " + s.get("pos", "right")
        return ('<section class="%s" id="%s" data-tone="%s" data-shot="%s">'
                '<div class="txt">%s%s%s%s%s</div><div class="slot"></div></section>'
                % (cls, s["id"], tone, esc(s.get("shot", "")), kick, num + t1, lead, facts, rail))

    if kind == "gallery":
        figs = "".join(
            '<figure><img loading="lazy" alt="%s" src="%s"><figcaption>%s</figcaption></figure>'
            % (esc(cap), b64_jpeg(name, 1400), esc(cap)) for name, cap in GALLERY
        )
        return ('<section class="gallery" id="%s" data-tone="%s">%s%s'
                '<div class="gal">%s</div></section>'
                % (s["id"], tone, kick, t1, figs))

    if kind == "slug":
        track = ('<div class="track"><span>%s</span><span>%s</span></div>'
                 % (esc(s["text"]), esc(s["text"])))
        return '<section class="slug" id="%s" data-tone="%s">%s</section>' % (s["id"], tone, track)

    if kind == "video":
        return ('<section class="video-sec" id="%s" data-tone="%s">%s%s%s'
                '<div class="video"><video playsinline controls preload="metadata" '
                'src="演示视频_安骑链SafeRide.mp4"></video></div></section>'
                % (s["id"], tone, kick, t1, lead))

    if kind == "stats":
        cells = "".join('<div class="fade"><b>%s</b><span>%s</span></div>' % (esc(a), esc(b))
                        for a, b in s["items"])
        return ('<section class="stats" id="%s" data-tone="%s">%s%s<div class="grid">%s</div></section>'
                % (s["id"], tone, kick, t1, cells))

    return ('<section class="close" id="%s" data-tone="%s">%s%s%s</section>'
            % (s["id"], tone, kick, t1, lead))


def build() -> str:
    body = "\n".join(sec_html(s, i) for i, s in enumerate(SECTIONS))
    parts = [
        "<!doctype html>",
        '<html lang="zh-CN"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        "<title>安骑链 SafeRide · 演示</title>",
        "<style>" + CSS + "</style></head>",
        "<body>",
        '<div id="bg"></div><div id="bgpar"></div><div id="bar"></div>',
        '<button id="fsbtn">全屏演示</button>',
        body,
        '<div id="phone"><img alt=""><img alt=""></div>',
        "<script>" + shots_js() + JS + "</script>",
        "</body></html>",
    ]
    doc = chr(10).join(parts)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return OUT


if __name__ == "__main__":
    path = build()
    print("已生成：", path, "%.2f MB" % (os.path.getsize(path) / 1048576))
