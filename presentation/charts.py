# -*- coding: utf-8 -*-
"""演示页里的「真实数据」段：纯 DOM/SVG 图表 + 入场动画。

数字全部来自 backend/safety.db 的实际运行结果（2026-11-30 那一轮），
不是示意值；改数据只需改下面这几个常量。
"""

RIDERS = [
    ("陈*", 93, "优秀", 38, 30, 15, 10),
    ("郭*", 90, "优秀", 40, 25, 15, 10),
    ("刘*", 88, "优秀", 38, 30, 10, 10),
    ("孙*", 83, "样本不足", 38, 30, 10, 5),
    ("邓*", 83, "样本不足", 38, 30, 10, 5),
    ("徐*", 77, "良好", 34, 25, 10, 8),
    ("马*", 74, "良好", 34, 15, 15, 10),
    ("赵*", 66, "注意", 34, 17, 10, 5),
    ("胡*", 62, "注意", 23, 24, 10, 5),
    ("王*", 50, "高风险", 20, 10, 10, 10),
]
TREND = [("11-17", 48), ("11-18", 48), ("11-19", 48), ("11-20", 48), ("11-21", 51), ("11-22", 51),
         ("11-23", 53), ("11-24", 53), ("11-25", 53), ("11-26", 53), ("11-27", 50), ("11-28", 50),
         ("11-29", 50), ("11-30", 50)]
EVENTS = [
    ("急刹", 200, 372, "14 条判为颠簸，主动抑制", "#b6483f"),
    ("超速", 102, 171, "22 条落在 25–28 容差区，只提示", "#c98a2e"),
    ("人行道", 53, 53, "单日最多扣 2 分", "#8a6f3a"),
    ("机动车道", 25, 25, "无车道标注路段借道豁免", "#3f6f66"),
    ("疑似逆行", 21, 0, "21 条全部只提示，不扣分", "#2f6f68"),
    ("玩手机", 2, 0, "2 条低置信度，仅提示", "#6f8481"),
]
LEVEL_COLOR = {"优秀": "#4f8f6b", "良好": "#7fb08f", "注意": "#c98a2e", "高风险": "#b6483f", "样本不足": "#8c9a99"}

CSS = """
#data{background:var(--paper);color:#162626;padding:12vh 6vw 10vh}
#data .kicker{color:#5c8f86}
#data h2{font-size:clamp(1.9rem,4vw,3.4rem);font-weight:750;letter-spacing:-.03em;line-height:1.14;margin:.6rem 0 0}
#data .lead{color:#5b6d6b;max-width:56rem;font-size:.95rem;line-height:1.9;margin-top:1rem}
#data .kgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-top:2.4rem}
#data .kpi{border:1px solid rgba(22,38,38,.12);border-radius:14px;padding:1.1rem 1.2rem;background:rgba(255,255,255,.5)}
#data .kpi b{display:block;font-family:ui-monospace,monospace;font-size:1.9rem;letter-spacing:-.02em}
#data .kpi span{font-size:.76rem;color:#71827f}
#data .crow{display:grid;grid-template-columns:1fr 1fr;gap:1.6rem;margin-top:2.2rem}
#data .cbox{border:1px solid rgba(22,38,38,.1);border-radius:18px;padding:1.5rem 1.6rem;background:rgba(255,255,255,.62)}
#data .cbox h3{font-size:.95rem;font-weight:700;letter-spacing:-.01em}
#data .cbox .cs{font-size:.74rem;color:#81918e;margin:.3rem 0 1.1rem}
#data .cbar{display:grid;grid-template-columns:3.4rem 1fr 3.2rem;gap:.8rem;align-items:center;padding:.28rem 0;font-size:.8rem}
#data .cbar span{color:#3d4f4d;white-space:nowrap}
#data .cbar u{display:block;height:9px;border-radius:5px;background:rgba(22,38,38,.07);overflow:hidden;text-decoration:none}
#data .cbar u i{display:block;height:100%;width:0;border-radius:5px;
transition:width 1.15s cubic-bezier(.2,.85,.2,1);transition-delay:var(--d,0s)}
#data.in .cbar u i{width:var(--w)}
#data .cbar em{font-style:normal;font-variant-numeric:tabular-nums;color:#162626;font-weight:650;text-align:right}
#data .cbar b{font-weight:600;font-variant-numeric:tabular-nums}
#data svg.cline{width:100%;height:170px;display:block;overflow:visible}
#data .lpath{fill:none;stroke:#b6483f;stroke-width:2.4;stroke-linejoin:round;stroke-linecap:round;
stroke-dasharray:1;stroke-dashoffset:1;transition:stroke-dashoffset 1.6s ease .2s}
#data.in .lpath{stroke-dashoffset:0}
#data .ldot{opacity:0;transition:opacity .4s ease}
#data.in .ldot{opacity:1}
#data .donut{width:140px;height:140px;border-radius:50%;position:relative;flex:0 0 auto;
transform:rotate(-115deg) scale(.72);opacity:0;transition:transform 1s cubic-bezier(.2,.85,.2,1),opacity .6s ease}
#data.in .donut{transform:rotate(0) scale(1);opacity:1}
#data .donut::after{content:"";position:absolute;inset:36px;border-radius:50%;background:rgba(255,255,255,.95)}
#data .dwrap{display:flex;gap:1.6rem;align-items:center}
#data .dlegend{font-size:.74rem;color:#5b6d6b;line-height:2.1}
#data .dlegend i{width:8px;height:8px;border-radius:2px;display:inline-block;margin-right:.5rem}
#data .evrow{display:grid;grid-template-columns:4.2rem 1fr 3.2rem 3.4rem;gap:.7rem;align-items:center;
font-size:.78rem;padding:.42rem 0;border-bottom:1px solid rgba(22,38,38,.07)}
#data .evrow:last-child{border:0}
#data .evrow .note{grid-column:2 / -1;font-size:.7rem;color:#81918e;margin-top:-.2rem}
#data .stack{display:grid;grid-template-columns:3.2rem 1fr 2.6rem;gap:.7rem;align-items:center;font-size:.78rem;padding:.3rem 0}
#data .stack u{display:flex;height:10px;border-radius:5px;overflow:hidden;background:rgba(22,38,38,.06);text-decoration:none}
#data .stack u i{display:block;height:100%;width:0;transition:width 1.1s cubic-bezier(.2,.85,.2,1);transition-delay:var(--d,0s)}
#data.in .stack u i{width:var(--w)}
#data .legend2{display:flex;gap:1rem;flex-wrap:wrap;font-size:.72rem;color:#5b6d6b;margin-top:1rem}
#data .legend2 i{width:8px;height:8px;border-radius:2px;display:inline-block;margin-right:.4rem}
#data .foot{margin-top:1.6rem;font-size:.72rem;color:#81918e;line-height:1.9}
@media (max-width:900px){#data .kgrid{grid-template-columns:repeat(2,1fr)}#data .crow{grid-template-columns:1fr}}
"""

JS = """
/* 数据段：数字滚动 + 图表随可见触发 */
(function () {
  const sec = document.getElementById('data');
  if (!sec) return;
  const nums = [...sec.querySelectorAll('[data-to]')];
  const run = () => {
    nums.forEach((el) => {
      if (el.dataset.done) return;
      el.dataset.done = '1';
      const to = parseFloat(el.dataset.to);
      const dec = (el.dataset.dec | 0);
      const t0 = performance.now(), dur = 900 + Math.random() * 400;
      const step = (t) => {
        const k = Math.min(1, (t - t0) / dur);
        const e = 1 - Math.pow(1 - k, 3);
        el.textContent = (to * e).toFixed(dec);
        if (k < 1) requestAnimationFrame(step); else el.textContent = to.toFixed(dec);
      };
      requestAnimationFrame(step);
      setTimeout(() => { el.textContent = to.toFixed(dec); }, dur + 80);
    });
  };
  const io2 = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { sec.classList.add('in'); run(); }
  }), { threshold: 0.08, rootMargin: '0px 0px -10% 0px' });
  io2.observe(sec);
  /* 兜底：3 秒后若仍未触发，强制显示，避免文字永远看不见 */
  setTimeout(() => {
    const r = sec.getBoundingClientRect();
    if (r.top < innerHeight && r.bottom > 0) { sec.classList.add('in'); run(); }
  }, 3000);
})();
"""


def _bars():
    rows = []
    for i, (name, total, level, *_r) in enumerate(RIDERS):
        rows.append(
            '<div class="cbar"><span>%s</span><u><i style="--w:%d%%;--d:%.2fs;background:%s"></i></u>'
            '<b style="color:%s">%d</b></div>'
            % (name, total, i * 0.07, LEVEL_COLOR[level], LEVEL_COLOR[level], total))
    return "".join(rows)


def _trend():
    W, H, pad = 520, 170, 26
    lo, hi = 44, 58
    n = len(TREND)
    px = lambda i: pad + i * (W - 2 * pad) / (n - 1)
    py = lambda v: H - pad - (v - lo) / (hi - lo) * (H - 2 * pad)
    pts = " ".join("%.1f,%.1f" % (px(i), py(v)) for i, (_, v) in enumerate(TREND))
    head = "".join(
        '<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="rgba(22,38,38,.14)" stroke-dasharray="3 6"/>'
        '<text x="0" y="%.1f" font-size="8" fill="#8c9a99">%d</text>' % (pad, py(g), W - pad, py(g), py(g) + 3, g)
        for g in (45, 50, 55))
    dots = "".join(
        '<circle class="ldot" cx="%.1f" cy="%.1f" r="3.4" fill="#fff" stroke="#b6483f" stroke-width="2"/>'
        '<text class="ldot" x="%.1f" y="%.1f" font-size="8.4" fill="#b6483f" font-weight="600">%d</text>'
        % (px(i), py(v), px(i), py(v) - 9, v)
        for i, (_, v) in enumerate(TREND) if i in (0, 4, 6, 10, n - 1))
    ticks = "".join('<text x="%.1f" y="%d" font-size="8" fill="#8c9a99">%s</text>' % (px(i), H - 4, TREND[i][0])
                    for i in (0, 4, 6, 10, n - 1))
    return ('<svg class="cline" viewBox="0 0 %d %d" preserveAspectRatio="none">%s'
            '<polyline class="lpath" pathLength="1" points="%s"/>%s%s</svg>' % (W, H, head, pts, dots, ticks))


def _events():
    mx = max(e[1] for e in EVENTS)
    out = []
    for i, (name, n, ded, note, color) in enumerate(EVENTS):
        out.append('<div class="evrow"><span>%s</span><u><i style="--w:%.0f%%;--d:%.2fs;background:%s"></i></u>'
                   '<b>%d 条</b><em style="color:%s">%s</em><div class="note">%s</div></div>'
                   % (name, n / mx * 100, i * 0.06, color, n, "#b6483f" if ded else "#5b6d6b",
                      ("−%d 分" % ded) if ded else "0 分", note))
    return "".join(out)


def _stack():
    out = []
    for name, total, level, b, f, t, s in RIDERS:
        segs = [(b, 40, "#b6483f"), (f, 30, "#c98a2e"), (t, 20, "#557b79"), (s, 10, "#4f8f6b")]
        cells = "".join('<i style="--w:%.1f%%;--d:%.2fs;background:%s"></i>'
                        % (v / mx * 100, 0.05 * j, c) for j, (v, mx, c) in enumerate(segs))
        out.append('<div class="stack"><span>%s</span><u>%s</u><b>%d</b></div>' % (name, cells, total))
    return "".join(out)


def _donut():
    total = sum(e[2] for e in EVENTS) or 1
    stops, acc, legend = [], 0.0, []
    for name, n, ded, note, color in EVENTS:
        if ded <= 0:
            continue
        a = acc
        acc += ded / total * 100
        stops.append("%s %.2f%% %.2f%%" % (color, a, acc))
        legend.append('<div><i style="background:%s"></i>%s %d 分</div>' % (color, name, ded))
    return ('<div class="dwrap"><div class="donut" style="background:conic-gradient(%s)"></div>'
            '<div class="dlegend">%s</div></div>' % (", ".join(stops), "".join(legend)))


def html():
    return """
<section class="page" id="data">
  <div class="kicker fade">06 · 真实数据</div>
  <h2 class="mask"><span>405 条事件、十个人、一条折线</span></h2>
  <p class="lead fade">下面每个数字都来自系统实际跑出来的库：10 名骑手、206 次骑行、405 条安全事件、
  3 条申诉、3 条干预记录。没有一个是示意值。</p>

  <div class="kgrid">
    <div class="kpi fade"><b data-to="10">0</b><span>演示骑手 · 2 个站点</span></div>
    <div class="kpi fade"><b data-to="405">0</b><span>已入库安全事件</span></div>
    <div class="kpi fade"><b data-to="206">0</b><span>骑行记录 · 14 天</span></div>
    <div class="kpi fade"><b data-to="39">0</b><span>后端自动化测试</span></div>
  </div>

  <div class="crow">
    <div class="cbox fade">
      <h3>十人总分（按等级上色）</h3>
      <div class="cs">样本不足的 83 分不参与排名</div>
      %s
    </div>
    <div class="cbox fade">
      <h3>王* 的 14 天总分</h3>
      <div class="cs">48 → 51 → 53 → 50：先因无事件加成回升，后被人行道与超速拖住</div>
      %s
      <div class="foot">连续 3 天无确认事件 +5；单日扣分上限 20。</div>
    </div>
  </div>

  <div class="crow">
    <div class="cbox fade">
      <h3>事件类型与处理结果</h3>
      <div class="cs">条数 / 扣分 / 被系统主动放过的部分</div>
      %s
    </div>
    <div class="cbox fade">
      <h3>扣分归因与四维构成</h3>
      <div class="cs">总扣分 374 分，其中逆行 21 条、玩手机 2 条，0 扣分</div>
      %s
      <div style="margin-top:1.4rem">%s</div>
      <div class="legend2"><span><i style="background:#b6483f"></i>行为 40</span>
        <span><i style="background:#c98a2e"></i>疲劳 30</span>
        <span><i style="background:#557b79"></i>趋势 20</span>
        <span><i style="background:#4f8f6b"></i>稳定 10</span></div>
    </div>
  </div>
</section>""" % (_bars(), _trend(), _events(), _donut(), _stack())
