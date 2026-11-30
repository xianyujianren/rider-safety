# -*- coding: utf-8 -*-
"""deck 动效增强：按字符/按行显现、模糊浮现、裁剪蒙版擦除、数字乱码解码、
弹簧缓动、流光扫过、视差。由 build_deck 追加到 CSS / JS 末尾。"""

CSS_FX = """
@keyframes sweep{0%{background-position:-140% 0}100%{background-position:240% 0}}
.ch{display:inline-block;opacity:0;transform:translateY(.42em) rotate(2deg);
transition:opacity .42s ease,transform .55s cubic-bezier(.2,1.35,.4,1)}
.ch.in{opacity:1;transform:none}
.line{display:block;overflow:hidden}
.line > span{display:block;transform:translateY(102%);transition:transform .8s cubic-bezier(.16,.84,.3,1)}
.page.on .line > span{transform:none}
.fx-blur{filter:blur(10px);opacity:0;transition:filter .7s ease,opacity .7s ease}
.page.on .fx-blur{filter:none;opacity:1}
.shimmer{background:linear-gradient(100deg,#f5f4ef 20%,#9fe6d6 40%,#f5f4ef 60%);
background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;
animation:sweep 5.5s linear infinite}
#mover{transition:transform .9s cubic-bezier(.19,1.12,.24,1),opacity .3s ease,filter .5s ease}
#mover.wipe{clip-path:inset(0 100% 0 0)}
#mover.wipe.in{clip-path:inset(0 0 0 0);transition:clip-path .9s cubic-bezier(.6,.05,.3,1),
transform .9s cubic-bezier(.19,1.12,.24,1)}
"""

JS_FX = """
function splitChars(el) {
  if (!el || el.dataset.split) return [];
  const html = el.innerHTML;
  el.dataset.split = '1';
  el.innerHTML = html.split('<br>').map((line) =>
    '<span class="line"><span>' + line.replace(/(.)/g, '<i class="ch">$1</i>') + '</span></span>'
  ).join('');
  return [...el.querySelectorAll('.ch')];
}
function playChars(el, step) {
  const chars = splitChars(el);
  chars.forEach((c, i) => {
    c.classList.remove('in');
    setTimeout(() => c.classList.add('in'), 40 + i * (step || 26));
  });
}
function scramble(el, target, dur) {
  const glyphs = '01#%&$@*ABCDEFXYZ';
  const t0 = performance.now();
  const total = dur || 700;
  (function tick(now) {
    const p = Math.min(1, (now - t0) / total);
    const keep = Math.floor(target.length * p);
    let out = target.slice(0, keep);
    for (let i = keep; i < target.length; i++) {
      out += target[i] === ' ' ? ' ' : glyphs[Math.floor(Math.random() * glyphs.length)];
    }
    el.textContent = out;
    if (p < 1) requestAnimationFrame(tick); else el.textContent = target;
  })(t0);
}
function fxPage(page) {
  const h = page.querySelector('h1,h2');
  if (h) playChars(h, 22);
  page.querySelectorAll('p.lead,.stats,.meta').forEach((el, i) => {
    el.style.transition = 'none';
    el.style.filter = 'blur(10px)';
    el.style.opacity = '0';
    el.style.transform = 'translateY(10px)';
    void el.offsetWidth;
    el.style.transition = 'filter .8s ease,opacity .8s ease,transform .8s ease';
    el.style.transitionDelay = (0.12 + i * 0.08) + 's';
    el.style.filter = 'none';
    el.style.opacity = '1';
    el.style.transform = 'none';
  });
  page.querySelectorAll('.stats b').forEach((b, i) => {
    const target = b.textContent;
    b.textContent = target.replace(/[0-9]/g, '0');
    setTimeout(() => scramble(b, target, 780), 220 + i * 90);
  });
}
"""

JS_FX_INIT = """
const _go = go;
go = function (n, animate = true) {
  _go(n, animate);
  const p = pages[cur];
  fxPage(p);
  const s = p.querySelector('.slot');
  if (s) { mover.classList.remove('wipe'); void mover.offsetWidth; mover.classList.add('wipe'); }
};
"""

JS_FX_ALL = JS_FX + JS_FX_INIT + chr(10) + "go(cur, false);" + chr(10)
