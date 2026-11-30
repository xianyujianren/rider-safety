# -*- coding: utf-8 -*-
"""生成一份自包含的动画版 HTML 演示（键盘翻页 + 讲者备注 + 打印成 PDF）。

不依赖任何 CDN：字体用系统字体，截图以 base64 内嵌，拷到别的电脑也能直接双击打开。
"""

from __future__ import annotations

import base64
import html
import os

from .slides import SLIDES, BRAND, MEMBERS, TOTAL

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(ROOT, "docs", "screenshots")

INK = "#12282c"
INK_SOFT = "#1b3438"
PAPER = "#f3f2ed"
GREY = "#8c9a99"
ACCENT = "#557b79"
GOOD = "#4f8f6b"
WARN = "#c98a2e"
DANGER = "#b6483f"


def esc(s) -> str:
    return html.escape(str(s))


def img64(name: str) -> str:
    path = os.path.join(SHOTS, name)
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode("ascii")


def cards(items, cols=3, cls=""):
    """把 [(标题, 说明), ...] 渲染成卡片网格。"""
    out = [f'<div class="cards cols-{cols} {cls}">']
    for t, d in items:
        out.append(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>')
    out.append("</div>")
    return "".join(out)


def big_numbers(points):
    out = ['<div class="stats">']
    for p in points:
        out.append(
            f'<div class="stat"><b>{esc(p.get("big", ""))}</b>'
            f'<span class="lbl">{esc(p.get("label", ""))}</span>'
            f'<span class="note">{esc(p.get("note", ""))}</span></div>'
        )
    out.append("</div>")
    return "".join(out)


def body_for(d) -> str:
    t = d["type"]

    if t in ("cover", "closing"):
        return ""

    if t == "points":
        cols = 3 if len(d.get("items") or []) == 3 else 2
        items = [(i["t"], i.get("d", "")) for i in (d.get("items") or [])]
        return big_numbers(d.get("points") or []) + cards(items, cols=cols)

    if t == "theory":
        flow = "".join(
            f'<div class="step"><h3>{esc(f["t"])}</h3><p>{esc(f["d"])}</p></div>'
            for f in (d.get("flow") or [])
        )
        return (
            f'<div class="flow">{flow}</div>'
            f'<blockquote>{esc(d.get("quote", ""))}'
            f'<cite>{esc(d.get("quote_from", ""))}</cite></blockquote>'
        )

    if t == "score":
        dims = "".join(
            f'<div class="bar"><span class="bl">{esc(dm["t"])}</span>'
            f'<span class="bv">{esc(dm["w"])}</span>'
            f'<i style="width:{float(str(dm["w"]).strip() or 0) / 40 * 100:.0f}%"></i>'
            f'<em>{esc(dm.get("d", ""))}'
            + (f'　·　{esc(dm["extra"])}' if dm.get("extra") else "")
            + "</em></div>"
            for dm in d.get("dims") or []
        )
        levels = "".join(
            f'<div class="lv"><i style="background:{esc(lv["c"])}"></i>'
            f'<b>{esc(lv["r"])}</b><span>{esc(lv["t"])}</span></div>'
            for lv in d.get("levels") or []
        )
        return f'<div class="split"><div class="dims">{dims}</div><div class="levels">{levels}</div></div>'

    if t == "verify":
        st = "".join(
            f'<div class="stat"><b>{esc(s["big"])}</b><span class="lbl">{esc(s["label"])}</span>'
            f'<span class="note">{esc(s.get("note", ""))}</span></div>'
            for s in d.get("stats") or []
        )
        shots = "".join(
            f'<figure><img alt="{esc(n)}" src="{img64(n)}"></figure>' for n in (d.get("shots") or [])
        )
        ev = "".join(f"<li>{esc(e)}</li>" for e in (d.get("evidence") or []))
        return f'<div class="stats four">{st}</div><div class="proof">{shots}<ul class="ev">{ev}</ul></div>'

    if t == "compare":
        def side(s, dark=False):
            steps = "".join(f"<li>{esc(x)}</li>" for x in (s.get("steps") or []))
            return (
                f'<div class="side{" dark" if dark else ""}"><h3>{esc(s["t"])}</h3>'
                f'<b>{esc(s.get("dur", ""))}</b><ul>{steps}</ul></div>'
            )

        return f'<div class="compare">{side(d["left"])}{side(d["right"], dark=True)}</div>'

    if t == "flow":
        return cards([(n, "") for n in (d.get("chain") or [])], cols=6, cls="chain")

    if t in ("states", "flywheel"):
        seq = "".join(f'<div class="node">{esc(n)}</div>' for n in (d.get("chain") or []))
        extra = ""
        if d.get("items"):
            extra = cards([(i["t"], i.get("d", "")) for i in d["items"]], cols=3)
        if d.get("walls"):
            extra = cards([(w["t"], w.get("d", "")) for w in d["walls"]], cols=3)
        badges = "".join(f'<span class="badge">{esc(b)}</span>' for b in (d.get("badges") or []))
        return f'<div class="nodes">{seq}</div>{("<p class=badges>" + badges + "</p>") if badges else ""}{extra}'

    if t == "fair":
        rows = "".join(
            f'<div class="rule"><h3>{esc(r["t"])}</h3><p>{esc(r["d"])}</p>'
            f'<span>{esc(r.get("v", ""))}</span></div>'
            for r in d.get("rules") or []
        )
        return f'<div class="rules">{rows}</div>'

    if t == "layers":
        rows = "".join(
            f'<div class="layer"><b>{esc(i["t"])}</b><span>{esc(i["d"])}</span></div>'
            for i in d.get("items") or []
        )
        marks = "".join(f'<div class="mark">{esc(m)}</div>' for m in (d.get("marks") or []))
        return f'<div class="layers">{rows}</div><div class="marks">{marks}</div>'

    if t == "biz":
        bars = "".join(
            f'<div class="bar"><span class="bl">{esc(r["t"])}</span>'
            f'<span class="bv">{esc(r.get("p", ""))}</span>'
            f'<i style="width:{float(str(r.get("p", "0")).replace("%", "") or 0):.0f}%"></i>'
            f'<em>{esc(r.get("d", ""))}</em></div>'
            for r in d.get("revenue") or []
        )
        unit = "".join(
            f'<div class="kv"><span>{esc(kv["v"])}</span><b>{esc(kv["k"])}</b></div>'
            for kv in d.get("unit") or []
        )
        return f'<div class="split"><div class="dims">{bars}</div><div class="unit">{unit}</div></div>'

    if t == "ops":
        weeks = "".join(
            f'<div class="card"><h3>{esc(w["t"])}</h3><p>{esc(w.get("d", ""))}</p>'
            f'<span class="kpi">{esc(w.get("kpi", ""))}</span></div>'
            for w in d.get("weeks") or []
        )
        funnel = "".join(
            f'<div class="f"><b>{esc(f["r"])}</b><span>{esc(f["t"])}</span></div>' for f in d.get("funnel") or []
        )
        return f'<div class="cards cols-4">{weeks}</div><div class="funnel">{funnel}</div>'

    if t == "risk":
        rows = "".join(
            f'<div class="rule"><h3>{esc(r["t"])}</h3><p>{esc(r.get("d", ""))}</p>'
            f'<span class="m">{esc(r.get("m", ""))}</span></div>'
            for r in d.get("risks") or []
        )
        rl = "".join(f'<span class="redline">{esc(x)}</span>' for x in d.get("redlines") or [])
        return f'<div class="rules two">{rows}</div><p class="redlines">{rl}</p>'

    if t == "product":
        cols = "".join(
            f'<div class="card"><h3>{esc(c["t"])}</h3><p class="lead">{esc(c.get("d", ""))}</p>'
            f'<span class="badge">{esc(c.get("state", ""))}</span>'
            f'<ul>{"".join(f"<li>{esc(x)}</li>" for x in c.get("items") or [])}</ul></div>'
            for c in d.get("lines") or []
        )
        return f'<div class="cards cols-3">{cols}</div>'

    # 通用：从 items / views / points 里挑标题+说明
    items = d.get("items") or d.get("views") or []
    pairs = [(i.get("t", ""), i.get("d", "") or i.get("give", "")) for i in items]
    if pairs:
        cols = 2 if len(pairs) <= 4 else 3
        return cards(pairs, cols=cols)
    if d.get("points"):
        return big_numbers(d["points"])
    return ""


CSS = f"""
:root {{ --ink:{INK}; --ink2:{INK_SOFT}; --paper:{PAPER}; --grey:{GREY}; --accent:{ACCENT};
        --good:{GOOD}; --warn:{WARN}; --danger:{DANGER}; }}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; height:100%; background:#0d1f22; color:var(--paper);
  font-family:"Microsoft YaHei","PingFang SC","Hiragino Sans GB",system-ui,sans-serif; }}
body {{ overflow:hidden; }}
#deck {{ position:relative; width:100vw; height:100vh; }}
section.slide {{ position:absolute; inset:0; padding:5.2vh 6.2vw 8vh; opacity:0; visibility:hidden;
  transform:translateY(18px); transition:opacity .5s ease, transform .5s ease, visibility .5s;
  display:flex; flex-direction:column; align-items:flex-start; background:radial-gradient(120% 90% at 88% 8%, #1b3a3d 0%, var(--ink) 55%); }}
section.slide.on {{ opacity:1; visibility:visible; transform:none; }}
section.slide.cover, section.slide.closing {{ justify-content:center; }}
.kicker {{ color:var(--accent); font-size:1.05rem; letter-spacing:.06em; font-weight:700; }}
h1 {{ width:100%; font-size:clamp(1.9rem,3.4vw,3.1rem); line-height:1.22; margin:.5rem 0 .6rem; font-weight:800; }}
.sub {{ color:var(--grey); font-size:clamp(.95rem,1.15vw,1.15rem); line-height:1.7; margin:0 0 2rem; max-width:64rem; }}
.body {{ width:100%; flex:1; display:flex; flex-direction:column; gap:1.4rem; min-height:0; justify-content:center; }}
section.slide.on .body > * {{ animation:rise .6s cubic-bezier(.2,.7,.3,1) both; }}
section.slide.on .body > *:nth-child(2) {{ animation-delay:.12s; }}
section.slide.on .body > *:nth-child(3) {{ animation-delay:.24s; }}
@keyframes rise {{ from {{ opacity:0; transform:translateY(16px); }} to {{ opacity:1; transform:none; }} }}
.cards {{ display:grid; gap:1rem; }}
.cols-2 {{ grid-template-columns:repeat(2,1fr); }}
.cols-3 {{ grid-template-columns:repeat(3,1fr); }}
.cols-4 {{ grid-template-columns:repeat(4,1fr); }}
.cols-6 {{ grid-template-columns:repeat(6,1fr); }}
.card {{ background:rgba(246,245,240,.96); color:#202929; border-radius:1.1rem; padding:1.15rem 1.25rem;
  box-shadow:0 18px 40px -28px rgba(0,0,0,.9); }}
.card h3 {{ margin:0 0 .5rem; font-size:1.05rem; }}
.card p {{ margin:0; color:#4a5656; font-size:.92rem; line-height:1.62; }}
.card .lead {{ color:var(--accent); font-weight:700; margin-bottom:.5rem; }}
.card ul {{ margin:.7rem 0 0; padding-left:1.05rem; color:#4a5656; font-size:.9rem; line-height:1.8; }}
.stats {{ display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; }}
.stats.four {{ grid-template-columns:repeat(4,1fr); }}
.stat {{ background:var(--ink2); border:1px solid rgba(120,160,160,.18); border-radius:1rem; padding:1rem 1.2rem; }}
.stat b {{ display:block; font-size:clamp(1.5rem,2.3vw,2.1rem); font-family:Consolas,monospace; }}
.stat .lbl {{ color:var(--accent); font-size:.86rem; font-weight:700; }}
.stat .note {{ color:var(--grey); font-size:.8rem; }}
.flow, .nodes {{ display:grid; grid-auto-flow:column; gap:.7rem; }}
.step, .node {{ background:var(--ink2); border:1px solid rgba(120,160,160,.18); border-radius:.9rem; padding:.85rem .95rem; }}
.step h3, .node {{ margin:0; font-size:.95rem; }}
.step p {{ margin:.4rem 0 0; color:var(--grey); font-size:.8rem; line-height:1.55; }}
blockquote {{ margin:0; background:rgba(246,245,240,.96); color:#202929; border-left:.3rem solid var(--accent);
  border-radius:.9rem; padding:1.1rem 1.4rem; font-size:1.02rem; line-height:1.7; font-weight:600; }}
blockquote cite {{ display:block; margin-top:.5rem; color:#6b7674; font-size:.8rem; font-style:normal; font-weight:400; }}
.split {{ display:grid; grid-template-columns:1.05fr .95fr; gap:1.6rem; }}
.dims {{ display:flex; flex-direction:column; gap:1rem; }}
.bar {{ display:grid; grid-template-columns:1fr auto; gap:.3rem .8rem; position:relative; }}
.bar .bl {{ font-weight:700; }}
.bar .bv {{ color:var(--accent); font-family:Consolas,monospace; }}
.bar i {{ grid-column:1/-1; height:.42rem; border-radius:99px; background:linear-gradient(90deg,var(--accent),#7fb08f); }}
.bar em {{ grid-column:1/-1; color:var(--grey); font-size:.8rem; font-style:normal; }}
.levels {{ display:flex; flex-direction:column; gap:.55rem; }}
.lv {{ display:grid; grid-template-columns:.28rem 9.2rem 1fr; align-items:center; gap:.8rem;
  background:var(--ink2); border-radius:.7rem; padding:.62rem .9rem; }}
.lv i {{ width:.28rem; height:1.6rem; border-radius:99px; }}
.lv b {{ font-family:Consolas,monospace; }}
.lv span {{ color:var(--grey); font-size:.85rem; }}
.proof {{ display:grid; grid-template-columns:auto auto 1fr; gap:1.4rem; align-items:start; min-height:0; }}
.proof figure {{ margin:0; }}
.proof img {{ height:min(47vh,420px); border-radius:.8rem; border:1px solid rgba(120,160,160,.35); display:block; }}
.ev {{ margin:0; padding-left:1.1rem; color:#c9d6d3; font-size:.92rem; line-height:1.9; }}
.compare {{ display:grid; grid-template-columns:1fr 1fr; gap:1.2rem; }}
.side {{ background:rgba(246,245,240,.96); color:#202929; border-radius:1.1rem; padding:1.3rem 1.5rem; }}
.side.dark {{ background:var(--accent); color:#fff; }}
.side h3 {{ margin:0; font-size:1rem; opacity:.75; }}
.side b {{ display:block; font-size:clamp(1.6rem,2.6vw,2.3rem); margin:.4rem 0 .7rem; }}
.side ul {{ margin:0; padding-left:1.1rem; line-height:1.95; font-size:.92rem; }}
.rules {{ display:grid; grid-template-columns:1fr 1fr; gap:.9rem; }}
.rules.two {{ grid-template-columns:1fr 1fr; }}
.rule {{ background:rgba(246,245,240,.96); color:#202929; border-radius:1rem; padding:.95rem 1.15rem; }}
.rule h3 {{ margin:0 0 .35rem; font-size:1rem; }}
.rule p {{ margin:0; color:#4a5656; font-size:.85rem; line-height:1.6; }}
.rule span {{ display:block; margin-top:.45rem; color:var(--accent); font-weight:700; font-size:.85rem; }}
.rule span.m {{ color:#7a8482; font-weight:400; }}
.redlines {{ display:flex; flex-wrap:wrap; gap:.6rem; margin:0; }}
.redline {{ background:rgba(182,72,63,.16); border:1px solid rgba(214,120,110,.45); color:#f0c9c4;
  border-radius:99px; padding:.35rem .85rem; font-size:.82rem; }}
.layers {{ display:flex; flex-direction:column; gap:.45rem; }}
.layer {{ display:grid; grid-template-columns:9rem 1fr; gap:1rem; align-items:center;
  background:var(--ink2); border-radius:.7rem; padding:.7rem 1rem; }}
.layer b {{ font-size:.95rem; }}
.layer span {{ color:var(--grey); font-size:.84rem; }}
.marks {{ display:flex; gap:.6rem; flex-wrap:wrap; margin-top:.3rem; }}
.mark {{ background:rgba(85,123,121,.22); border:1px solid rgba(120,160,160,.35); color:#c9d6d3;
  border-radius:.6rem; padding:.4rem .8rem; font-size:.78rem; }}
.badges {{ display:flex; gap:.5rem; flex-wrap:wrap; margin:0; }}
.card .badge, .unit .badge {{ background:rgba(85,123,121,.16); color:#2f4f4b; }}
.badge {{ display:inline-block; background:rgba(85,123,121,.22); color:#c9d6d3; border-radius:99px;
  padding:.25rem .7rem; font-size:.76rem; }}
.unit {{ background:rgba(246,245,240,.96); color:#202929; border-radius:1rem; padding:1rem 1.3rem;
  display:flex; flex-direction:column; gap:.9rem; }}
.kv span {{ display:block; color:#6b7674; font-size:.8rem; }}
.kv b {{ font-size:1.5rem; }}
.funnel {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.8rem; }}
.f {{ background:var(--ink2); border-radius:.8rem; padding:.7rem .9rem; }}
.f b {{ font-family:Consolas,monospace; font-size:1.3rem; color:var(--paper); }}
.f span {{ display:block; color:var(--grey); font-size:.76rem; }}
.kpi {{ display:inline-block; margin-top:.5rem; color:var(--accent); font-weight:700; font-size:.8rem; }}
.cover-tag {{ width:auto; display:inline-block; background:var(--ink2); border-radius:99px; padding:.35rem .9rem;
  font-size:.85rem; color:var(--paper); margin-bottom:1.4rem; }}
.cover h1 {{ font-size:clamp(2.4rem,5vw,4.4rem); }}
.rule-line {{ width:9rem; height:.18rem; background:var(--accent); border-radius:99px; margin:1.4rem 0; }}
.meta {{ color:var(--grey); font-size:.95rem; line-height:2; }}
/* 导航与外壳 */
header.bar {{ position:fixed; top:0; left:0; right:0; height:.32rem; background:rgba(255,255,255,.08); z-index:20; }}
header.bar i {{ display:block; height:100%; width:0; background:linear-gradient(90deg,var(--accent),#7fb08f);
  transition:width .35s ease; }}
footer.hud {{ position:fixed; bottom:1.1rem; left:6.2vw; right:6.2vw; display:flex; justify-content:space-between;
  color:var(--grey); font-size:.8rem; z-index:20; }}
.notes {{ position:fixed; left:0; right:0; bottom:0; max-height:34vh; overflow:auto; background:rgba(10,22,24,.96);
  border-top:1px solid rgba(120,160,160,.25); padding:1rem 6.2vw 1.4rem; color:#cfdbd8; font-size:.86rem;
  line-height:1.85; transform:translateY(100%); transition:transform .3s ease; z-index:30; }}
.notes.on {{ transform:none; }}
.notes h4 {{ margin:.2rem 0 .4rem; color:var(--accent); font-size:.82rem; letter-spacing:.08em; }}
@media print {{
  body {{ overflow:visible; background:#fff; }}
  #deck {{ height:auto; }}
  section.slide {{ position:relative; inset:auto; opacity:1; visibility:visible; transform:none;
    page-break-after:always; height:100vh; }}
  header.bar, footer.hud, .notes {{ display:none; }}
}}
"""

JS = """
const slides = Array.from(document.querySelectorAll('section.slide'));
const bar = document.querySelector('header.bar i');
const hudIdx = document.querySelector('#hud-idx');
const notes = document.querySelector('.notes');
let i = 0;
function show(n, push) {
  i = Math.max(0, Math.min(slides.length - 1, n));
  slides.forEach((s, k) => s.classList.toggle('on', k === i));
  bar.style.width = ((i + 1) / slides.length * 100) + '%';
  hudIdx.textContent = String(i + 1).padStart(2, '0') + ' / ' + slides.length;
  const note = slides[i].querySelector('.note-src');
  notes.querySelector('.note-body').textContent = note ? note.textContent : '（本页无备注）';
  if (push && history.replaceState) history.replaceState(null, '', '#' + (i + 1));
}
document.addEventListener('keydown', (e) => {
  if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); show(i + 1, true); }
  else if (['ArrowLeft', 'PageUp', 'Backspace'].includes(e.key)) { e.preventDefault(); show(i - 1, true); }
  else if (e.key === 'Home') show(0, true);
  else if (e.key === 'End') show(slides.length - 1, true);
  else if (e.key === 'n' || e.key === 'N') notes.classList.toggle('on');
  else if (e.key === 'f' || e.key === 'F') {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  }
});
document.addEventListener('click', (e) => {
  if (e.target.closest('.notes')) return;
  show(i + (e.clientX > window.innerWidth * 0.35 ? 1 : -1), true);
});
if (location.search.includes('clean')) {
  document.querySelector('header.bar').style.display = 'none';
  document.querySelector('footer.hud').style.display = 'none';
  document.querySelector('.notes').style.display = 'none';
}
window.addEventListener('load', () => {
  const q = new URLSearchParams(location.search).get('i');
  const h = q ? parseInt(q, 10) : parseInt(location.hash.replace('#', ''), 10);
  show(Number.isFinite(h) && h > 0 ? h - 1 : 0, false);
});
"""


def build(path: str) -> str:
    parts = [
        "<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        f"<title>{BRAND} · 项目展示</title><style>{CSS}</style></head><body>",
        "<header class='bar'><i></i></header><div id='deck'>",
    ]
    for d in SLIDES:
        cls = "slide cover" if d["type"] == "cover" else ("slide closing" if d["type"] == "closing" else "slide")
        kicker = f"<div class='kicker'>{esc(d['kicker'])}</div>"
        title = f"<h1>{esc(d['title'])}</h1>"
        sub = f"<p class='sub'>{esc(d['sub'])}</p>" if d.get("sub") else ""
        if d["type"] == "cover":
            meta = d.get("meta", "")
            meta = " · ".join(str(x) for x in meta) if isinstance(meta, (list, tuple)) else str(meta)
            head = (
                f"<div class='cover-tag'>{BRAND}</div>{kicker}{title}"
                f"<div class='rule-line'></div>{sub}"
                f"<p class='meta'>{esc(meta)}<br>小组成员：{esc('、'.join(MEMBERS))}</p>"
            )
            body = ""
        elif d["type"] == "closing":
            items = "".join(
                f"<div class='card'><h3>{esc(i['t'])}</h3><p>{esc(i.get('d', ''))}</p></div>"
                for i in (d.get("items") or [])
            )
            head = f"{kicker}{title}<div class='rule-line'></div>"
            body = (
                f"<div class='body'><div class='cards cols-3'>{items}</div>"
                f"<p class='meta'>{esc(d.get('thanks', ''))}</p></div>"
            )
        else:
            head = f"{kicker}{title}{sub}"
            body = f"<div class='body'>{body_for(d)}</div>"
        note = esc(d.get("notes", "")).replace("\n", " ")
        parts.append(
            f"<section class='{cls}'>{head}{body}"
            f"<div class='note-src' hidden>{note}</div></section>"
        )
    parts.append(
        "</div><footer class='hud'><span>← → 翻页 · N 讲者备注 · F 全屏 · 点击左右半屏也可翻页</span>"
        f"<span id='hud-idx'>01 / {TOTAL}</span></footer>"
        "<div class='notes'><h4>讲者备注</h4><div class='note-body'></div></div>"
        f"<script>{JS}</script></body></html>"
    )
    path = os.path.abspath(path)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("".join(parts))
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(ROOT), "演示_安骑链SafeRide.html")
    print("已生成：", build(out), f"{os.path.getsize(out) / 1024 / 1024:.2f} MB")
