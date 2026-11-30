# -*- coding: utf-8 -*-
"""生成 Apple 风格的滚动式 HTML 演示（视差、粘性区段、逐段浮现、视频内嵌）。

产物是单文件：图片压成 JPEG 内嵌，视频用同目录相对路径引用（拷走时连 mp4 一起拷）。
"""

from __future__ import annotations

import base64
import html
import io
import os

from PIL import Image

from .slides import SLIDES, BRAND, MEMBERS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(ROOT, "docs", "screenshots")
COURSE = os.path.dirname(ROOT)

SHOT_ORDER = [
    ("rider-home.png", "骑手端 · 首页安全状态卡"),
    ("rider-status.png", "骑手端 · 四维构成与扣分明细"),
    ("rider-appeal.png", "骑手端 · 申诉与复核状态"),
    ("collector.png", "真机采集 · 端侧粗筛"),
    ("station-overview.png", "站长端 · 全站总览"),
    ("station-detail.png", "站长端 · 骑手画像"),
    ("station-appeals.png", "站长端 · 申诉复核"),
    ("station-interventions.png", "站长端 · 干预记录"),
    ("landing.png", "Web 端 · 落地页"),
]


def b64_jpeg(name: str, width: int = 900) -> str:
    path = os.path.join(SHOTS, name)
    if not os.path.exists(path):
        return ""
    im = Image.open(path).convert("RGB")
    ratio = width / im.width
    if ratio < 1:
        im = im.resize((width, int(im.height * ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def esc(x) -> str:
    return html.escape(str(x))


def slide(n: int) -> dict:
    return next(s for s in SLIDES if s["n"] == n)


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#0b1a1d;--ink2:#12282c;--paper:#f5f4ef;--grey:#8ca09d;--accent:#5ea89e;
--good:#4f8f6b;--warn:#d99a3c;--danger:#c4554a;--line:rgba(140,160,157,.18)}
html{scroll-behavior:smooth}
body{background:var(--ink);color:var(--paper);font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;
-webkit-font-smoothing:antialiased;overflow-x:hidden}
#bar{position:fixed;top:0;left:0;height:2px;width:0;background:linear-gradient(90deg,#5ea89e,#9ed8cb);
z-index:99;box-shadow:0 0 12px #5ea89e}
nav#dots{position:fixed;right:18px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;
gap:9px;z-index:60}
nav#dots a{width:7px;height:7px;border-radius:99px;background:rgba(200,220,216,.28);transition:.3s}
nav#dots a.on{background:#9ed8cb;box-shadow:0 0 10px #5ea89e;height:20px}
section{position:relative;padding:14vh 6vw;overflow:hidden}
.eyebrow{color:var(--accent);font-size:.82rem;letter-spacing:.22em;text-transform:uppercase;font-weight:700}
h2{font-size:clamp(2rem,4.6vw,4rem);line-height:1.1;letter-spacing:-.02em;margin:.6rem 0 1rem;font-weight:800}
p.lead{color:#b9c8c5;font-size:clamp(1rem,1.4vw,1.28rem);line-height:1.75;max-width:52ch}
.hero{min-height:100vh;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;
background:radial-gradient(80% 60% at 78% 18%,#1d4749 0%,#0b1a1d 62%)}
.hero h1{font-size:clamp(2.6rem,7.4vw,6.4rem);line-height:1.02;letter-spacing:-.035em;font-weight:800;
background:linear-gradient(96deg,#fff 30%,#9ed8cb 62%,#5ea89e 92%);-webkit-background-clip:text;
background-clip:text;color:transparent}
.hero .sub{color:#a9bab7;font-size:clamp(1rem,1.7vw,1.5rem);margin-top:1.4rem;max-width:34ch;line-height:1.6}
.hero .meta{margin-top:2.6rem;color:#6f827f;font-size:.9rem;line-height:2}
.hero-glow{position:absolute;inset:auto -10% -20% auto;width:52vw;height:52vw;border-radius:50%;
background:radial-gradient(circle,rgba(94,168,158,.32),transparent 66%);filter:blur(24px);
animation:float 12s ease-in-out infinite}
@keyframes float{50%{transform:translate3d(-3%,-4%,0) scale(1.06)}}
.scroll-cue{position:absolute;left:6vw;bottom:5vh;color:#6f827f;font-size:.78rem;letter-spacing:.2em;
animation:bob 2.4s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(8px)}}
.reveal{opacity:0;transform:translateY(32px);transition:opacity .9s cubic-bezier(.2,.7,.2,1),
transform .9s cubic-bezier(.2,.7,.2,1)}
.reveal.in{opacity:1;transform:none}
.reveal.d1{transition-delay:.1s}.reveal.d2{transition-delay:.2s}.reveal.d3{transition-delay:.3s}
.reveal.d4{transition-delay:.42s}
.grid{display:grid;gap:1.1rem}
.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}
.g4{grid-template-columns:repeat(4,1fr)}
.card{background:linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02));
border:1px solid var(--line);border-radius:1.4rem;padding:1.5rem 1.6rem;transition:.45s}
.card:hover{transform:translateY(-6px);border-color:rgba(158,216,203,.45);
box-shadow:0 30px 60px -40px rgba(94,168,158,.85)}
.card h3{font-size:1.06rem;margin-bottom:.55rem}
.card p{color:#a9bab7;font-size:.92rem;line-height:1.72}
.card .num{font-family:ui-monospace,monospace;color:var(--accent);font-size:.82rem;letter-spacing:.1em}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1.1rem}
.stat b{display:block;font-size:clamp(2.1rem,3.6vw,3.4rem);font-family:ui-monospace,monospace;
letter-spacing:-.03em;background:linear-gradient(180deg,#fff,#8fb8b1);-webkit-background-clip:text;
background-clip:text;color:transparent}
.stat span{color:var(--accent);font-size:.84rem;font-weight:700}
.stat small{display:block;color:#7b8f8c;font-size:.78rem;margin-top:.2rem}
.sticky-wrap{display:grid;grid-template-columns:.9fr 1.1fr;gap:4vw;align-items:start}
.sticky-side{position:sticky;top:16vh;height:fit-content}
.phone-shell{position:relative;border-radius:2rem;overflow:hidden;border:1px solid rgba(158,216,203,.28);
display:flex;justify-content:center;background:#0a181b;box-shadow:0 60px 120px -60px rgba(0,0,0,.95)}
.phone-shell img{display:block;max-height:74vh;width:auto;max-width:100%}
.shots{gap:2.2rem}
.shot{display:grid;grid-template-columns:1fr 1fr;gap:3vw;align-items:center;padding:6vh 0;min-height:88vh}
.shot:nth-child(even) .text{order:2}
.shot .text h3{font-size:clamp(1.3rem,2.2vw,1.9rem);margin-bottom:.7rem}
.shot .tag{display:inline-block;color:var(--accent);border:1px solid rgba(158,216,203,.35);
border-radius:99px;padding:.24rem .8rem;font-size:.74rem;margin-bottom:.9rem}
.bars{display:flex;flex-direction:column;gap:1.15rem;margin-top:1.4rem}
.bar{display:grid;grid-template-columns:1fr auto;gap:.35rem .8rem}
.bar b{font-weight:600}.bar i{grid-column:1/-1;height:.34rem;border-radius:99px;
background:linear-gradient(90deg,#5ea89e,#9ed8cb)}
.bar em{grid-column:1/-1;color:#7b8f8c;font-size:.78rem;font-style:normal}
.levels{display:flex;flex-direction:column;gap:.6rem}
.lv{display:grid;grid-template-columns:.24rem 8.6rem 1fr;gap:.9rem;align-items:center;
background:rgba(255,255,255,.045);border-radius:.9rem;padding:.7rem 1rem;border:1px solid var(--line)}
.lv i{height:1.5rem;border-radius:99px}.lv span{color:#a9bab7;font-size:.84rem}
.rules{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}
.rule{background:var(--paper);color:#1b2a29;border-radius:1.2rem;padding:1.2rem 1.3rem;
transform:translateY(0);transition:.4s}
.rule:hover{transform:translateY(-5px)}
.rule h4{font-size:.98rem;margin-bottom:.4rem}
.rule p{font-size:.86rem;line-height:1.66;color:#4c5c5a}
.rule span{display:block;margin-top:.5rem;color:#2f6b62;font-weight:700;font-size:.82rem}
.flow{display:grid;grid-auto-flow:column;gap:.8rem}
.node{background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:1rem;padding:.9rem 1rem;
font-size:.9rem;line-height:1.5}
.node b{display:block;color:var(--accent);font-family:ui-monospace,monospace;font-size:.74rem;
margin-bottom:.3rem}
.compare{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem}
.side{background:var(--paper);color:#1b2a29;border-radius:1.5rem;padding:1.6rem 1.7rem}
.side.dark{background:linear-gradient(160deg,#2b6b63,#173d3d);color:#eaf5f1}
.side h3{font-size:.95rem;opacity:.72;font-weight:600}
.side b{display:block;font-size:clamp(1.8rem,3vw,2.6rem);margin:.5rem 0 .9rem}
.side li{list-style:none;padding:.28rem 0;font-size:.9rem;opacity:.92}
.side li::before{content:"·";margin-right:.5rem;opacity:.6}
.video-wrap{background:#08161a;border:1px solid var(--line);border-radius:1.6rem;overflow:hidden;
box-shadow:0 60px 120px -70px #000}
.video-wrap video{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:#000}
footer{padding:10vh 6vw 14vh;border-top:1px solid var(--line);color:#7b8f8c;font-size:.86rem;
line-height:2;background:#08161a}
footer b{color:var(--paper)}
.marquee{overflow:hidden;border-top:1px solid var(--line);border-bottom:1px solid var(--line);
background:#0e2124}
.marquee div{display:flex;gap:3rem;padding:1rem 0;white-space:nowrap;
animation:slide 22s linear infinite;color:#7b8f8c;font-size:.82rem;letter-spacing:.16em}
@keyframes slide{to{transform:translateX(-50%)}}
.phone-shell img{height:auto!important;max-height:72vh!important;width:auto!important}
.shot .text{padding:2vh 0}
@media (max-width:900px){
 .sticky-wrap,.shot,.compare,.g3,.g4,.stats,.rules{grid-template-columns:1fr!important}
 .g2{grid-template-columns:1fr}.shot:nth-child(even) .text{order:0}
 nav#dots{display:none} section{padding:10vh 6vw}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

JS = """
const bar=document.getElementById('bar'),dots=[...document.querySelectorAll('#dots a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)e.target.classList.add('in')}),{threshold:.16});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
const secs=[...document.querySelectorAll('section,footer')];
const spy=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){
 const i=secs.indexOf(e.target); dots.forEach((d,k)=>d.classList.toggle('on',k===i));}}),{threshold:.4});
secs.forEach(s=>spy.observe(s));
addEventListener('scroll',()=>{const h=document.documentElement;
 bar.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+'%';},{passive:true});
// 数字滚动
const numIO=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;
 const el=e.target,target=parseFloat(el.dataset.to),dec=(el.dataset.dec|0),suffix=el.dataset.suffix||'';
 let t0=null;const step=ts=>{t0??=ts;const p=Math.min(1,(ts-t0)/900);
 el.textContent=(target*(1-Math.pow(1-p,3))).toFixed(dec)+suffix;if(p<1)requestAnimationFrame(step)};
 requestAnimationFrame(step);numIO.unobserve(el);}),{threshold:.5});
document.querySelectorAll('[data-to]').forEach(el=>numIO.observe(el));
"""


def build(path: str) -> str:
    shots = [(b64_jpeg(n), cap) for n, cap in SHOT_ORDER if os.path.exists(os.path.join(SHOTS, n))]
    s8, s9 = slide(8), slide(9)
    s17 = slide(17)
    s13, s14 = slide(13), slide(14)
    s20, s21 = slide(20), slide(21)
    s2 = slide(2)

    bars = "".join(
        f'<div class="bar reveal"><b>{esc(d["t"])}</b><span>{esc(d["w"])}</span>'
        f'<i style="width:{float(str(d["w"]).strip() or 0) / 40 * 100:.0f}%"></i>'
        f'<em>{esc(d.get("d", ""))}</em></div>'
        for d in s8["dims"]
    )
    levels = "".join(
        f'<div class="lv reveal d{min(i + 1, 4)}"><i style="background:{esc(l["c"])}"></i>'
        f'<b>{esc(l["r"])}</b><span>{esc(l["t"])}</span></div>'
        for i, l in enumerate(s8["levels"])
    )
    rules = "".join(
        f'<div class="rule reveal d{min(i % 3 + 1, 4)}"><h4>{esc(r["t"])}</h4>'
        f'<p>{esc(r["d"])}</p><span>{esc(r.get("v", ""))}</span></div>'
        for i, r in enumerate(s9["rules"][:6])
    )
    stats = "".join(
        f'<div class="stat reveal d{min(i + 1, 4)}"><b data-to="{esc(st["big"])}" data-suffix="">0</b>'
        f'<span>{esc(st["label"])}</span><small>{esc(st.get("note", ""))}</small></div>'
        for i, st in enumerate(s17["stats"])
    )
    evidence = "".join(f"<li>{esc(e)}</li>" for e in s17["evidence"])
    chain = "".join(
        f'<div class="node"><b>{i + 1:02d}</b>{esc(x)}</div>' for i, x in enumerate(s13["chain"])
    )
    left, right = s14["left"], s14["right"]

    def side(d, dark=False):
        items = "".join(f"<li>{esc(x)}</li>" for x in d["steps"])
        return (f'<div class="side{" dark" if dark else ""} reveal"><h3>{esc(d["t"])}</h3>'
                f'<b>{esc(d["dur"])}</b><ul>{items}</ul></div>')

    shots_html = "".join(
        f'<div class="shot reveal"><div class="text"><span class="tag">{i + 1:02d} / {len(shots)}</span>'
        f'<h3>{esc(cap)}</h3><p class="lead">{esc(desc)}</p></div>'
        f'<div class="phone-shell"><img loading="lazy" alt="{esc(cap)}" src="{src}"></div></div>'
        for i, ((src, cap), desc) in enumerate(zip(shots, [
            "登录后第一屏就是结论：50 分 / 高风险 / 一句能行动的建议，不推送、不弹窗。",
            "四维构成与扣分明细逐条可展开，分数不是一个黑箱数字。",
            "对评分有疑问就申诉，状态、理由、复核结果都留痕。",
            "手机浏览器读真实定位与加速度，端侧粗筛后静默批量上传。",
            "全站分布、高风险名单、14 天趋势，一张屏看完。",
            "雷达图 + 扣分明细 + 30 天趋势 + 干预时间线。",
            "通过即回滚扣分，驳回必须写理由——骑手看得到那句话。",
            "已约谈 / 已调班 / 已培训，7 天后自动评估是否有效。",
            "同一套视觉语言的 Web 落地页，说明这是什么、给谁用。",
        ] * 2))
    )

    risk = "".join(
        f'<div class="card reveal d{min(i + 1, 4)}"><div class="num">风险 {i + 1:02d}</div>'
        f'<h3>{esc(r["t"])}</h3><p>{esc(r.get("d", ""))}</p>'
        f'<p style="margin-top:.7rem;color:#8fd0c4">对策：{esc(r.get("m", ""))}</p></div>'
        for i, r in enumerate(s21["risks"])
    )
    fly = "".join(f'<div class="node"><b>{i + 1:02d}</b>{esc(x)}</div>' for i, x in enumerate(s20["chain"]))
    walls = "".join(
        f'<div class="card reveal d{min(i + 1, 4)}"><h3>{esc(w["t"])}</h3><p>{esc(w.get("d", ""))}</p></div>'
        for i, w in enumerate(s20["walls"])
    )
    pts = "".join(
        f'<div class="card reveal d{min(i + 1, 4)}"><div class="num">{esc(p["big"])}</div>'
        f'<h3>{esc(p["label"])}</h3><p>{esc(p.get("note", ""))}</p></div>'
        for i, p in enumerate(s2["points"])
    )
    marquee = ("安骑链 SafeRide　·　四维安全分　·　可解释扣分　·　可申诉回滚　·　站长干预闭环　·　"
               "零成本部署　·　骑行中零打扰　·　" * 2)

    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(BRAND)} · 项目演示</title><style>{CSS}</style></head><body>
<div id="bar"></div>
<nav id="dots">{"".join(f'<a href="#s{i}" aria-label="第 {i} 段"></a>' for i in range(1, 11))}</nav>

<section class="hero" id="s1">
  <div class="eyebrow reveal">互联网思维与实践 · 小组项目</div>
  <h1 class="reveal d1">安全，<br>才是最快的送达。</h1>
  <p class="sub reveal d2">用「行为安全 · 疲劳健康 · 风险趋势 · 稳定性」四维评分，给骑手和站长一个可解释、可申诉、只关怀不处罚的安全状态。</p>
  <p class="meta reveal d3">第六组 · {esc("、".join(MEMBERS))}<br>Next.js + FastAPI + SQLite ｜ 20 个接口 ｜ 39 个自动化测试</p>
  <div class="hero-glow"></div>
  <div class="scroll-cue">SCROLL ↓</div>
</section>

<div class="marquee"><div>{esc(marquee)}</div></div>

<section id="s2">
  <div class="eyebrow reveal">01 / 问题</div>
  <h2 class="reveal d1">{esc(s2["title"])}</h2>
  <p class="lead reveal d2">{esc(s2["sub"])}</p>
  <div class="grid g3" style="margin-top:3rem">{pts}</div>
</section>

<section id="s3">
  <div class="sticky-wrap">
    <div class="sticky-side">
      <div class="eyebrow reveal">02 / 安全分</div>
      <h2 class="reveal d1">把「安全」变成<br>可计算、可解释的量</h2>
      <p class="lead reveal d2">四维加权 100 分，每一分都能展开到具体事件——这是骑手愿意接受它的前提。</p>
      <div class="bars">{bars}</div>
    </div>
    <div class="levels" style="padding-top:16vh">{levels}</div>
  </div>
</section>

<section id="s4" style="background:#0e2124">
  <div class="eyebrow reveal">03 / 公平性</div>
  <h2 class="reveal d1">不让系统性压力，由个体买单</h2>
  <p class="lead reveal d2">六条写进代码的让步：超速容差、借道豁免、推行豁免、人行道单日上限、低置信度只提示、申诉可回滚。</p>
  <div class="rules" style="margin-top:2.6rem">{rules}</div>
</section>

<section id="s5">
  <div class="eyebrow reveal">04 / 跑起来的样子</div>
  <h2 class="reveal d1">九个真实界面</h2>
  <p class="lead reveal d2">下面每一张都是本地跑起来的实际截图，数据来自同一份 14 天演示数据集。</p>
  <div class="shots" style="margin-top:3rem">{shots_html}</div>
</section>

<section id="s6" style="background:#0e2124">
  <div class="eyebrow reveal">05 / 落地验证</div>
  <h2 class="reveal d1">这不是概念稿</h2>
  <p class="lead reveal d2">Next.js + FastAPI + SQLite，5,900 行代码，39 个自动化测试全部通过。</p>
  <div class="stats" style="margin-top:2.6rem">{stats}</div>
  <ul class="lead reveal d3" style="margin-top:2.2rem;list-style:none">{evidence}</ul>
</section>

<section id="s7">
  <div class="eyebrow reveal">06 / 演示视频</div>
  <h2 class="reveal d1">75 秒看完全貌</h2>
  <p class="lead reveal d2">22 页内容、无旁白、纯背景音乐；同一套内容也在 pptx 与这份网页里。</p>
  <div class="video-wrap reveal d2" style="margin-top:2.4rem">
    <video controls playsinline preload="metadata" src="演示视频_安骑链SafeRide.mp4"></video>
  </div>
</section>

<section id="s8" style="background:#0e2124">
  <div class="eyebrow reveal">07 / 闭环</div>
  <h2 class="reveal d1">安全分的日常运行闭环</h2>
  <p class="lead reveal d2">四类参与者、十二个节点、五个异常分支——按业务流程五要素逐节点描述。</p>
  <div class="flow" style="margin-top:2.4rem">{chain}</div>
</section>

<section id="s9">
  <div class="eyebrow reveal">08 / 事后</div>
  <h2 class="reveal d1">同一件事，两种时间尺度</h2>
  <p class="lead reveal d2">一边在等，一边在跑。</p>
  <div class="compare" style="margin-top:2.6rem">{side(left)}{side(right, dark=True)}</div>
</section>

<section id="s10" style="background:#0e2124">
  <div class="eyebrow reveal">09 / 飞轮与风险</div>
  <h2 class="reveal d1">先增长，也先把最坏的情况写进设计</h2>
  <div class="flow reveal d2" style="margin-top:2rem">{fly}</div>
  <div class="grid g3" style="margin-top:1.2rem">{walls}</div>
  <div class="grid g4" style="margin-top:2.6rem">{risk}</div>
  <p class="lead reveal d3" style="margin-top:2.2rem">五条红线：{esc("、".join(s21["redlines"]))}</p>
</section>

<footer>
  <div style="font-size:clamp(1.4rem,3vw,2.4rem);font-weight:800;color:#f5f4ef;margin-bottom:1rem">
    让每一次平安送达，都有迹可循。</div>
  <p><b>{esc(BRAND)}</b> · 互联网思维与实践 小组项目 ｜ 第六组 {esc("、".join(MEMBERS))}</p>
  <p>可尝试：/rider 骑手端 · /station 站长端 · /collect 真机采集 ｜ 演示账号 13800000000 / 1234</p>
  <p style="margin-top:1rem;color:#4f6360">滚动浏览 · ← → 也可翻屏 · 视频与 pptx 内容一致</p>
</footer>
<script>{JS}</script></body></html>"""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path


if __name__ == "__main__":
    out = os.path.join(COURSE, "演示_安骑链SafeRide.html")
    build(out)
    print("已生成：", out, f"{os.path.getsize(out) / 1024 / 1024:.2f} MB")
