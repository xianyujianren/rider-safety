# -*- coding: utf-8 -*-
"""长滚动叙事版演示（学习 Gemini 宣传片 + 21 个网页动效的做法）。

结构：scroll-snap 一段一屏，手机用 sticky 跟随并在段落间左/中/右换位；
文字按字符/按行显现、图片裁剪蒙版擦除、数字滚动、背景视差、横向画廊、
无限跑马灯；视频段落滚到即自动全屏播放。
"""

from __future__ import annotations

import os

from . import charts
from .build_html import MEMBERS, b64_jpeg, esc
import base64, os

from .build_html import MEMBERS, b64_jpeg, esc

def b64_photo(name):
    pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'photos', name)
    with open(pth, 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()

PHOTOS = {
    'hero': b64_photo('night.jpg'),
    'city': b64_photo('city.jpg'),
    'road': b64_photo('road.jpg'),
    'desk': b64_photo('laptop.jpg'),
    'team': b64_photo('team.jpg'),
}


COURSE = r"D:\CollegeCourses\Internet Thinking and Practice"
OUT = os.path.join(COURSE, "演示_安骑链SafeRide.html")

SECTIONS = [
    dict(kind="hero", id="hero", tone="teal", amb="hero",
         kicker="互联网思维与实践 · 小组项目",
         title="安全，才是最快的送达。",
         lead="四维评分 · 可解释扣分 · 可申诉回滚 · 站长干预闭环",
         meta="第六组 · " + "、".join(MEMBERS)),
    dict(kind="split", id="p1", tone="red", pos="left", shot="rider-home.png", amb="city",
         num="01", kicker="骑手端 · 首页",
         title="一屏就给出结论",
         lead="50 分 / 高风险 / 一句能行动的建议。不推送、不弹窗、不打断骑行。",
         facts=[("16", "条今日事件"), ("3", "条仅提示"), ("11-30", "数据日期")],
         cards=[("只打扰一次", "首页一张卡，骑行中零打扰"), ("样本不足不硬评", "少于 3 天显示灰卡"),
                ("不排名不曝光", "分数只给本人与本站站长")]),
    dict(kind="split", id="p2", tone="amber", pos="right", shot="rider-status.png",
         num="02", kicker="骑手端 · 安全状态",
         title="每扣一分都翻得到证据",
         lead="四维加权 100 分：行为 40 · 疲劳 30 · 趋势 20 · 稳定 10。点开明细，能看到事件、时间、速度与复核说明。",
         facts=[("20/40", "行为安全"), ("10/30", "疲劳健康"), ("10/20", "风险趋势")],
         cards=[("超速容差区", "25–28 km/h 只提示不扣分"), ("借道豁免", "无车道标注路段不判定"),
                ("推行豁免", "人行道 <6 km/h 判推行")]),
    dict(kind="cards", id="rules", tone="violet", amb="road",
         kicker="公平性设计",
         title="不让系统性压力，由个体买单",
         lead="六条让步写进代码，而不是写在宣传语里。",
         cards=[("超速容差区", "执法有 10% 容差，平台时限压力真实存在——这一档不扣分。"),
                ("借道豁免", "法律允许靠右借道骑行，系统不因此生成事件。"),
                ("推行豁免", "人行道上推着车走不是骑行，不扣分。"),
                ("人行道单日上限", "一次误判不该吃掉整天分数，最多扣 2 分。"),
                ("低置信度只提示", "逆行、闯红灯、IMU 抖动拿不准的，只提醒不定罪。"),
                ("申诉可回滚", "原扣分留档可审计，站长驳回必须写理由。")]),
    dict(kind="split", id="p3", tone="teal", pos="left", shot="station-overview.png", amb="desk",
         num="03", kicker="站长端 · 总览",
         title="这周该找谁聊",
         lead="等级分布、高风险名单、14 天趋势；点开任一个人就是完整画像。",
         facts=[("3", "本站骑手"), ("1", "高风险"), ("14 天", "趋势窗口")],
         cards=[("四个视图", "总览 / 画像 / 申诉 / 干预，键盘 1–4 切换"),
                ("一眼看结论", "高风险的分数、主要风险、事件数直接排出来"),
                ("按站点隔离", "站长只看本站，看不到自拍照片")]),
    dict(kind="split", id="p4", tone="green", pos="right", shot="station-detail.png",
         num="04", kicker="站长端 · 画像与干预",
         title="7 天后自己会回答有没有用",
         lead="扣分逐条可核；排班强度可拖拽调整，记录成「已调班」，7 天后自动比对干预前后总分。",
         facts=[("3 种", "干预方式"), ("7 天", "自动回看"), ("0 罚款", "只关怀不处罚")],
         cards=[("已约谈 / 已调班 / 已培训", "记录方式 + 备注，形成干预时间线"),
                ("效果自动判定", "Δ≥5 干预有效，Δ≤−5 建议升级"),
                ("申诉与干预分离", "申诉不影响干预记录，两条线各自留痕")]),
    dict(kind="cards", id="tradeoff", tone="amber", num="05", light=True,
         kicker="设计取舍 · 三处让步",
         title="为一个不完美世界里的人做设计",
         lead="下面三件事，我们本来可以做得很“智能”，但选择不做——因为做错了代价由骑手承担。",
         cards=[("不自动判闯红灯", "只给「路口急减速」提示。零成本方案拿不到信号灯相位与相位时刻，误判一次就是一次冤枉。"),
                ("不自动判头盔", "国家层面无统一强制，地方执法尺度不同；只做自查打卡，不扣分、不存照片、不做人脸。"),
                ("不判车道级违规", "城区 GPS 精度 10–30 米，车道宽 2–3 米。宁可漏判，也不拿一个站不住的数字去约谈人。"),
                ("超速有容差区", "25–28 km/h 只提示。执法本身有 10% 容差，平台时限压力也真实存在。"),
                ("低置信度只提示", "IMU 抖动、GPS 跳点、路网缺失——拿不准的一律进「仅提示」，不进扣分。"),
                ("申诉不必自证", "扣分依据、置信度、复核说明全部对骑手可见；申诉通过后扣分置 0，原值留档可审计。")]),
    dict(kind="data", id="data", tone="teal", light=True),
    dict(kind="gallery", id="gallery", tone="violet",
         kicker="真实界面 · 9 张",
         title="横向滑一遍，全是跑起来的截图"),
    dict(kind="video", id="video", tone="teal",
         kicker="真实操作 · 50 秒",
         title="从登录走到分数回滚",
         lead="不是 PPT 动画：真实点击、真实接口、真实入库。滚到这里会自动播放。"),
    dict(kind="stats", id="stats", tone="teal",
         kicker="落地验证", title="不是概念稿",
         items=[("39", "自动化测试全绿"), ("20", "后端接口"), ("6", "演示骑手"), ("0", "前端控制台报错"),
                ("5,900", "行代码"), ("9", "真实界面截图")]),
    dict(kind="close", id="close", tone="green", amb="team",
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
animation:bgSlow 30s ease-in-out infinite alternate}
@keyframes bgSlow{from{transform:scale(1) rotate(0deg)}to{transform:scale(1.07) rotate(1.6deg)}}
#parts{position:fixed;inset:0;z-index:0;pointer-events:none}
#parts span{position:absolute;width:5px;height:5px;border-radius:50%;
background:rgba(127,211,198,.5);animation:float 9s ease-in-out infinite}
#parts span:nth-child(2n){width:3px;height:3px;background:rgba(230,170,120,.45);animation-duration:13s}
#parts span:nth-child(3n){width:7px;height:7px;background:rgba(150,140,230,.4);animation-duration:17s}
#parts span:nth-child(1){left:8%;top:22%}#parts span:nth-child(2){left:22%;top:70%}
#parts span:nth-child(3){left:38%;top:12%}#parts span:nth-child(4){left:55%;top:64%}
#parts span:nth-child(5){left:70%;top:30%}#parts span:nth-child(6){left:86%;top:58%}
#parts span:nth-child(7){left:14%;top:44%}#parts span:nth-child(8){left:46%;top:82%}
#parts span:nth-child(9){left:64%;top:10%}#parts span:nth-child(10){left:92%;top:34%}
#parts span:nth-child(11){left:30%;top:90%}#parts span:nth-child(12){left:78%;top:80%}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-26px)}}
background:radial-gradient(60% 54% at 62% 26%,#1f5354 0%,#12302f 38%,#0b1a1d 72%)}
#bg::after{content:'';position:absolute;inset:0;
background:linear-gradient(160deg,rgba(255,255,255,.05),transparent 46%),
repeating-linear-gradient(90deg,rgba(255,255,255,.025) 0 1px,transparent 1px 92px)}
#bgpar{position:fixed;inset:-10%;z-index:0;pointer-events:none;opacity:.55;will-change:transform}
#bgpar::before,#bgpar::after{content:'';position:absolute;border-radius:50%;filter:blur(60px)}
#bgpar .b3{position:absolute;width:38vw;height:38vw;left:30vw;top:34vh;border-radius:50%;filter:blur(70px);
background:radial-gradient(circle,rgba(120,110,220,.18),transparent 70%);
animation:drift3 44s ease-in-out infinite alternate}
@keyframes drift3{from{transform:translate3d(-4vw,3vh,0) scale(1)}to{transform:translate3d(5vw,-5vh,0) scale(1.18)}}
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
section{position:relative;z-index:2;min-height:100vh;display:flex;flex-direction:column;overflow-x:clip;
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
.mgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-top:2.2rem}
.mcard{padding:1.1rem 1.2rem;border:1px solid rgba(127,211,198,.16);border-radius:14px;
background:linear-gradient(160deg,rgba(255,255,255,.045),rgba(255,255,255,.012))}
.mcard h3{font-size:.95rem;color:#e8f3f1;margin-bottom:.45rem;letter-spacing:.01em}
.mcard p{font-size:.8rem;line-height:1.6;color:#9db0ad}
.rulepage{display:flex;align-items:center}
.rvwrap{width:100%}
@media(max-width:820px){.mgrid{grid-template-columns:1fr 1fr}}
.amb{position:absolute;inset:0;background-size:cover;background-position:center;
filter:brightness(.48) saturate(.82);animation:kenburns 26s ease-in-out infinite alternate}
.amb::after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(9,20,23,.88),rgba(9,20,23,.7) 55%,rgba(9,20,23,.94))}
@keyframes kenburns{from{transform:scale(1)}to{transform:scale(1.09) translate(-1.2%,-1%)}}
.page .amb,.hero .amb,.close .amb{z-index:0}
.page .txt,.page .slot,.page .mgrid,.page .facts,.page .rail,.rulepage .rvwrap,.hero>:not(.amb),.close>:not(.amb){position:relative;z-index:1}
.ghost{position:absolute;right:-2vw;bottom:-6vh;font-size:32vh;font-weight:800;line-height:1;
color:transparent;-webkit-text-stroke:1px rgba(127,211,198,.16);z-index:0;pointer-events:none;
font-family:ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:-.06em}
#hello{position:fixed;inset:0;z-index:60;display:flex;align-items:center;justify-content:center;
background:#071416;transition:opacity .7s ease,visibility .7s}
#hello.bye{opacity:0;visibility:hidden}
#hello .wrap{text-align:center;padding:0 8vw}
#hello .hi{font-size:clamp(1.6rem,4vw,3.2rem);font-weight:700;color:#f3f2ed;letter-spacing:.01em}
#hello .hi .wave{display:inline-block;animation:wave 1.2s ease-in-out infinite;transform-origin:70% 70%}
@keyframes wave{0%,60%,100%{transform:rotate(0)}10%{transform:rotate(16deg)}20%{transform:rotate(-8deg)}30%{transform:rotate(14deg)}40%{transform:rotate(-6deg)}50%{transform:rotate(10deg)}}
#hello .hi .c1{color:#7fd3c6}
#hello .sub{margin-top:1.2rem;color:#8fa5a1;font-size:.95rem;letter-spacing:.12em}
#hello .bar{margin:2rem auto 0;width:min(420px,70vw);height:2px;background:rgba(127,211,198,.15);overflow:hidden;border-radius:2px}
#hello .bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#7fd3c6,#c98a2e);animation:load 2.6s ease forwards}
@keyframes load{to{width:100%}}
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
CSS += charts.CSS
CSS += '\nsection.light{background:var(--paper);color:#162626}\nsection.light .amb{opacity:.10;filter:grayscale(.2) brightness(1.1)}\nsection.light .ghost{color:transparent;-webkit-text-stroke:1px rgba(22,38,38,.09)}\nsection.light .kicker{color:#4f8177}\nsection.light .lead{color:#57685f}\nsection.light .facts b{color:#162626}\nsection.light .facts span{color:#7d8f8c}\nsection.light .rail{color:#7d8f8c}\nsection.light .rail .rnum{color:#3f7f76}\nsection.light .rail .rtag{border-color:rgba(63,127,118,.32)}\nsection.light .rail .rline{background:linear-gradient(90deg,rgba(63,127,118,.5),transparent)}\nsection.light .mcard{background:rgba(255,255,255,.66);border:1px solid rgba(22,38,38,.11);color:#162626}\nsection.light .mcard h3{color:#162626}\nsection.light .mcard p{color:#5b6d6b}\nsection.light .stats span{color:#7d8f8c}\nsection.light .slug{border-color:rgba(22,38,38,.12)}\n@media (prefers-reduced-motion: reduce){\n  .mask>span,.fade,.ch,.gal img{opacity:1!important;transform:none!important;transition:none!important}\n  #bg,#parts,.ghost{animation:none!important}\n}\n'


JS = """
const secs = [...document.querySelectorAll('section')];
const bg = document.getElementById('bg');
const bgpar = document.getElementById('bgpar');
const hello = document.getElementById('hello');
if (hello) {
  const byeHello = () => hello.classList.add('bye');
  setTimeout(byeHello, 3000);
  addEventListener('click', byeHello, { once: true });
  addEventListener('wheel', byeHello, { once: true });
  addEventListener('keydown', byeHello, { once: true });
}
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
}, { threshold: 0.14, rootMargin: '0px 0px -6% 0px' });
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
JS += charts.JS
JS += "\n/* 兜底：任何情况下都不允许文字长期不可见 */\n(function () {\n  const force = () => document.querySelectorAll('section').forEach((s) => {\n    const r = s.getBoundingClientRect();\n    if (r.top < innerHeight * 0.9 && r.bottom > 0) s.classList.add('in');\n  });\n  addEventListener('load', () => { force(); setTimeout(force, 600); });\n  addEventListener('pageshow', force);\n  addEventListener('scroll', force, { passive: true });\n  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {\n    document.querySelectorAll('section').forEach((s) => s.classList.add('in'));\n  }\n})();\n"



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
        ambdiv = ('<div class="amb" style="background-image:url(%s)"></div>' % PHOTOS[s['amb']]) if s.get('amb') else ''
        return ('<section class="hero" id="%s" data-tone="%s">%s%s%s%s'
                '<p class="meta fade">%s</p></section>'
                % (s["id"], tone, ambdiv, kick, t1, lead, esc(s.get("meta", ""))))

    if kind == "cards":
        cards = "".join(
            '<div class="mcard fade d%d"><h3>%s</h3><p>%s</p></div>' % (2 + i % 3, esc(t), esc(d))
            for i, (t, d) in enumerate(s.get("cards", [])))
        ambdiv = ('<div class="amb" style="background-image:url(%s)"></div>' % PHOTOS[s['amb']]) if s.get('amb') else ''
        ghost = '<div class="ghost" aria-hidden="true">%s</div>' % esc(s.get('num', ''))
        return ('<section class="page rulepage%s" id="%s" data-tone="%s">%s%s'
                '<div class="rvwrap"><div class="eyebrow fade">%s</div>'
                '<h2 class="mask"><span>%s</span></h2>'
                '<p class="lead fade d1">%s</p>'
                '<div class="mgrid">%s</div></div></section>'
                % (" light" if s.get("light") else "", s["id"], esc(s.get("tone", "")), ambdiv, ghost, esc(s.get("kicker", "")), s["title"],
                   esc(s.get("lead", "")), cards))

    if kind == "split":
        facts = ""
        if s.get("facts"):
            facts = '<div class="facts fade">' + "".join(
                "<div><b>%s</b><span>%s</span></div>" % (esc(a), esc(b)) for a, b in s["facts"]
            ) + "</div>"
        cardhtml = '<div class="mgrid">' + "".join(
            '<div class="mcard fade d%d"><h3>%s</h3><p>%s</p></div>' % (2 + i % 3, esc(t), esc(d))
            for i, (t, d) in enumerate(s.get("cards", []))) + '</div>'
        rail = ('<div class="rail fade"><div class="rnum">%s</div><div class="rline"></div>'
                '<div class="rtag">%s</div><div class="rtag dim">%s</div></div>'
                % (esc(s.get("num", "")), esc(s.get("kicker", "")), esc((s.get("facts") or [("", "")])[0][1])))
        cls = "split " + s.get("pos", "right") + (" light" if s.get("light") else "")
        ambdiv = ('<div class="amb" style="background-image:url(%s)"></div>' % PHOTOS[s['amb']]) if s.get('amb') else ''
        ghost = '<div class="ghost" aria-hidden="true">%s</div>' % esc(s.get('num', ''))
        return ('<section class="%s" id="%s" data-tone="%s" data-shot="%s">%s%s'
                '<div class="txt">%s%s%s%s%s%s</div><div class="slot"></div></section>'
                % (cls, s["id"], tone, esc(s.get("shot", "")), ambdiv, ghost, kick, num + t1, lead, facts, cardhtml, rail))

    if kind == "data":
        return charts.html()

    if kind == "gallery":
        figs = "".join(
            '<figure><img alt="%s" src="%s"><figcaption>%s</figcaption></figure>'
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
        return ('<section class="stats%s" id="%s" data-tone="%s">%s%s<div class="grid">%s</div></section>'
                % (" light" if s.get("light") else "", s["id"], tone, kick, t1, cells))

    ambdiv = ('<div class="amb" style="background-image:url(%s)"></div>' % PHOTOS[s['amb']]) if s.get('amb') else ''
    ghost = '<div class="ghost" aria-hidden="true">%s</div>' % esc(s.get('num', ''))
    return ('<section class="close" id="%s" data-tone="%s">%s%s%s%s%s</section>'
            % (s["id"], tone, ambdiv, ghost, kick, t1, lead))


def build() -> str:
    body = "\n".join(sec_html(s, i) for i, s in enumerate(SECTIONS))
    parts = [
        "<!doctype html>",
        '<html lang="zh-CN"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        "<title>安骑链 SafeRide · 演示</title>",
        "<style>" + CSS + "</style></head>",
        "<body>",
        '<div id="hello" role="dialog" aria-label="欢迎"><div class="wrap"><div class="hi">你好，我是安骑链 <span class="c1">SafeRide</span> <span class="wave">👋</span></div><div class="sub">四维评分 · 可解释扣分 · 可申诉回滚 · 站长干预闭环</div><div class="bar"><i></i></div><p class="sub" style="margin-top:1.6rem">往下滑，看看我们把「安全」做成了什么 ↓</p></div></div>',
        '<div id="bg"></div><div id="bgpar" aria-hidden="true"><div class="b3"></div></div><div id="parts" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div><div id="bar"></div>',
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
