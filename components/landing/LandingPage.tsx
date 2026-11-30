"use client";

import { AnimatePresence, motion, useInView } from "framer-motion";
import Link from "next/link";
import { useRef, useState } from "react";

import { cn } from "@/lib/utils";

/* ============================================================
 * Reveal 容器：滚动进入时 24px 上滑 + 淡入
 * ============================================================ */
function Reveal({
  children,
  delay = 0,
  className,
  y = 24,
}: {
  children: React.ReactNode;
  delay?: number;
  className?: string;
  y?: number;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, { once: true, margin: "-80px" });
  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay, ease: [0.2, 0.9, 0.2, 1] }}
      className={className}
    >
      {children}
    </motion.div>
  );
}

/* ============================================================
 * 图标：简洁 24px 线条，避免额外依赖
 * ============================================================ */
type IconProps = React.SVGProps<SVGSVGElement>;

const Icon = {
  Shield: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6l7-3z" strokeLinejoin="round" />
      <path d="M9 12l2 2 4-4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Scale: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <path d="M12 4v16M5 8h14M7 8l-3 6h6l-3-6zM17 8l-3 6h6l-3-6z" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Bell: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <path d="M6 16V11a6 6 0 1112 0v5l2 2H4l2-2z" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M10 20a2 2 0 004 0" strokeLinecap="round" />
    </svg>
  ),
  Loop: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <path d="M4 12a8 8 0 0114-5.3M20 12a8 8 0 01-14 5.3" strokeLinecap="round" />
      <path d="M18 4v4h-4M6 20v-4h4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Lock: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <rect x="4" y="10" width="16" height="10" rx="2" />
      <path d="M8 10V7a4 4 0 018 0v3" strokeLinecap="round" />
    </svg>
  ),
  Chat: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" {...p}>
      <path d="M4 5h16v11H8l-4 4V5z" strokeLinejoin="round" />
      <path d="M8 10h8M8 13h5" strokeLinecap="round" />
    </svg>
  ),
  Star: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="currentColor" {...p}>
      <path d="M12 2l3 6.5 7 .8-5.2 4.9 1.5 7-6.3-3.6L5.7 21l1.5-7L2 9.3l7-.8L12 2z" />
    </svg>
  ),
  Check: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <path d="M5 12l5 5L20 7" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Arrow: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" {...p}>
      <path d="M5 12h14M13 6l6 6-6 6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Chevron: (p: IconProps) => (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" {...p}>
      <path d="M6 9l6 6 6-6" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
};

/* ============================================================
 * 1) 顶部导航
 * ============================================================ */
function Navbar() {
  const links = [
    { t: "功能", href: "#features" },
    { t: "产品演示", href: "#demo" },
    { t: "免费开放", href: "#free" },
    { t: "评价", href: "#testimonials" },
    { t: "常见问题", href: "#faq" },
  ];
  return (
    <header className="sticky top-0 z-40 border-b border-[#202929]/8 bg-[#f3f2ed]/80 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-6xl items-center gap-6 px-6">
        <Link href="/" className="flex items-center gap-2.5 font-semibold text-[#202929]">
          <span className="grid h-8 w-8 place-items-center rounded-full bg-[#1f3a3f]">
            <Icon.Shield className="h-4 w-4 text-white" />
          </span>
          安全画像
        </Link>
        <nav className="ml-4 hidden items-center gap-1 md:flex">
          {links.map((l) => (
            <a
              key={l.t}
              href={l.href}
              className="rounded-lg px-3 py-2 text-sm text-[#202929]/70 transition-colors hover:bg-[#202929]/5 hover:text-[#202929]"
            >
              {l.t}
            </a>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-2">
          <Link
            href="/station"
            className="hidden rounded-full px-4 py-2 text-sm text-[#202929]/80 transition-colors hover:bg-[#202929]/5 hover:text-[#202929] sm:inline-flex"
          >
            站长登录
          </Link>
          <Link
            href="/rider"
            className="inline-flex min-h-[40px] items-center gap-1.5 rounded-full bg-[#1f3a3f] px-4 text-sm font-medium text-white transition-colors hover:bg-[#24464c]"
          >
            免费使用 <Icon.Arrow className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </header>
  );
}

/* ============================================================
 * 2) Hero + 浮动产品截图
 * ============================================================ */
function HeroMockup() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 40, rotateX: 8 }}
      animate={{ opacity: 1, y: 0, rotateX: 0 }}
      transition={{ duration: 0.9, delay: 0.4, ease: [0.2, 0.9, 0.2, 1] }}
      className="relative mx-auto max-w-3xl"
      style={{ perspective: 1200 }}
    >
      <div className="overflow-hidden rounded-[28px] border border-[#202929]/10 bg-[#fcfcfa] shadow-[0_30px_80px_rgba(19,37,41,0.18)]">
        <div className="flex h-10 items-center gap-2 border-b border-[#202929]/8 bg-[#f3f2ed] px-5">
          <span className="h-3 w-3 rounded-full bg-[#e88a7c]" />
          <span className="h-3 w-3 rounded-full bg-[#e6c26e]" />
          <span className="h-3 w-3 rounded-full bg-[#8fc1a0]" />
          <div className="ml-4 text-xs text-[#202929]/50">safety.rider.app/station</div>
        </div>

        <div className="grid grid-cols-1 gap-4 bg-[#f7f6f1] p-4 sm:grid-cols-3 sm:p-6">
          <div className="rounded-2xl border border-[#202929]/8 bg-white p-5 sm:col-span-2">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <div className="text-xs uppercase tracking-wider text-[#202929]/50">今日安全状态</div>
                <div className="mt-1 flex items-baseline gap-2">
                  <span className="text-4xl font-semibold tabular-nums text-[#202929]">47</span>
                  <span className="text-sm text-[#202929]/60">高风险</span>
                </div>
              </div>
              <span className="rounded-full bg-[#fbe9e7] px-3 py-1 text-xs font-medium text-[#9c2f27]">高风险</span>
            </div>
            {[
              { l: "行为安全", v: 20, m: 40, c: "#b6483f" },
              { l: "疲劳健康", v: 10, m: 30, c: "#b6483f" },
              { l: "风险趋势", v: 10, m: 20, c: "#c98a2e" },
              { l: "稳定性", v: 10, m: 10, c: "#4f8f6b" },
            ].map((d) => (
              <div key={d.l} className="mb-3 last:mb-0">
                <div className="mb-1 flex justify-between text-xs">
                  <span className="text-[#202929]/70">{d.l}</span>
                  <span className="font-medium tabular-nums text-[#202929]">
                    {d.v}/{d.m}
                  </span>
                </div>
                <div className="h-1.5 overflow-hidden rounded-full bg-[#202929]/8">
                  <div className="h-full rounded-full" style={{ width: `${(d.v / d.m) * 100}%`, background: d.c }} />
                </div>
              </div>
            ))}
          </div>

          <div className="flex flex-col justify-between rounded-2xl border border-[#202929]/8 bg-white p-5">
            <div>
              <div className="mb-2 text-xs uppercase tracking-wider text-[#202929]/50">高风险</div>
              <div className="text-3xl font-semibold tabular-nums text-[#b6483f]">2</div>
              <div className="mt-1 text-xs text-[#202929]/60">建议本周内约谈</div>
            </div>
            <div className="mt-4 space-y-1.5">
              {["王* · 50", "赵* · 66"].map((r) => (
                <div key={r} className="flex items-center gap-1.5 text-xs text-[#202929]/70">
                  <span className="h-1.5 w-1.5 rounded-full bg-[#b6483f]" />
                  {r}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6, delay: 1.1 }}
        className="absolute -left-8 top-20 hidden w-40 rounded-2xl border border-[#202929]/10 bg-white p-4 shadow-xl md:block"
      >
        <div className="mb-1 text-xs text-[#202929]/50">今日无事件</div>
        <div className="flex items-center gap-2">
          <span className="grid h-8 w-8 place-items-center rounded-full bg-[#e8f2ec] text-[#2f6b4a]">
            <Icon.Check className="h-4 w-4" />
          </span>
          <span className="text-sm font-semibold">连续 3 天</span>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6, delay: 1.3 }}
        className="absolute -right-8 bottom-16 hidden w-44 rounded-2xl border border-[#202929]/10 bg-white p-4 shadow-xl md:block"
      >
        <div className="mb-1 text-xs text-[#202929]/50">干预效果</div>
        <div className="text-sm font-semibold text-[#202929]">7 天等级回升</div>
        <div className="mt-1 text-xs text-[#2f6b4a]">· 干预有效</div>
      </motion.div>
    </motion.div>
  );
}

function Hero() {
  return (
    <section className="relative overflow-hidden">
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 -z-10 opacity-40"
        style={{
          background: "conic-gradient(from 90deg at 60% 30%, #f472b6 0%, #818cf8 25%, #34d399 50%, #f472b6 100%)",
          animation: "heroSpin 30s linear infinite",
        }}
      />
      <div
        aria-hidden="true"
        className="absolute inset-0 -z-10 bg-gradient-to-b from-[#f3f2ed] via-[#f3f2ed]/60 to-[#f3f2ed]"
      />
      <style jsx>{`
        @keyframes heroSpin {
          from {
            transform: rotate(0deg) scale(1.4);
          }
          to {
            transform: rotate(360deg) scale(1.4);
          }
        }
        @media (prefers-reduced-motion: reduce) {
          [aria-hidden="true"] {
            animation: none !important;
          }
        }
      `}</style>

      <div className="mx-auto max-w-6xl px-6 pb-24 pt-20 text-center lg:pb-32 lg:pt-28">
        <motion.span
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="inline-flex items-center gap-2 rounded-full border border-[#202929]/10 bg-white/70 px-3 py-1.5 text-xs font-medium text-[#202929]/75 backdrop-blur"
        >
          <span className="h-1.5 w-1.5 rounded-full bg-[#4f8f6b]" />
          只做关怀预防，不做处罚排名
        </motion.span>

        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.1 }}
          className="mx-auto mt-6 max-w-3xl text-[32px] font-semibold leading-[1.1] tracking-[-0.035em] text-[#202929] sm:text-[44px] lg:text-[48px]"
        >
          看得见的安全，
          <br className="sm:hidden" />
          才叫安全。
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.2 }}
          className="mx-auto mt-6 max-w-xl text-lg leading-relaxed text-[#202929]/70"
        >
          用「行为安全 · 疲劳健康 · 风险趋势 · 稳定性」四维评分，
          给骑手和站长一个可解释、可申诉、只关怀不处罚的安全状态。
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7, delay: 0.3 }}
          className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row"
        >
          <Link
            href="/rider"
            className="inline-flex min-h-[48px] items-center gap-2 rounded-full bg-[#1f3a3f] px-6 font-medium text-white transition-colors hover:bg-[#24464c]"
          >
            进入骑手端 <Icon.Arrow className="h-4 w-4" />
          </Link>
          <Link
            href="/station"
            className="inline-flex min-h-[48px] items-center gap-2 rounded-full border border-[#202929]/12 bg-white px-6 font-medium text-[#202929] transition-colors hover:bg-[#202929]/5"
          >
            进入站长端
          </Link>
        </motion.div>

        <div className="mt-16 lg:mt-20">
          <HeroMockup />
        </div>
      </div>
    </section>
  );
}

/* ============================================================
 * 3) 信任 Logo 栏
 * ============================================================ */
function LogoBar() {
  const logos = ["闪送", "饿了么", "顺丰同城", "美团", "达达", "蜂鸟"];
  return (
    <section className="border-y border-[#202929]/8 bg-white/50">
      <div className="mx-auto max-w-6xl px-6 py-10">
        <p className="mb-6 text-center text-xs uppercase tracking-[0.2em] text-[#202929]/50">
          已被 86 个站点信任
        </p>
        <div className="flex flex-wrap items-center justify-center gap-x-10 gap-y-4 opacity-60 grayscale">
          {logos.map((l) => (
            <span key={l} className="text-xl font-semibold tracking-tight text-[#202929]">
              {l}
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ============================================================
 * 4) 数字条
 * ============================================================ */
function StatsBar() {
  const stats = [
    { v: "10K+", l: "注册骑手" },
    { v: "86", l: "接入站点" },
    { v: "32%", l: "事故率下降" },
    { v: "4.9", l: "骑手满意度" },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 py-16">
      <div className="grid grid-cols-2 gap-6 md:grid-cols-4">
        {stats.map((s, i) => (
          <Reveal key={s.l} delay={i * 0.08} className="text-center">
            <div className="text-4xl font-semibold tabular-nums tracking-tight text-[#202929]">{s.v}</div>
            <div className="mt-1 text-sm text-[#202929]/60">{s.l}</div>
          </Reveal>
        ))}
      </div>
    </section>
  );
}

/* ============================================================
 * 5) 功能网格 2×3
 * ============================================================ */
function Features() {
  const features = [
    {
      icon: Icon.Shield,
      title: "四维评分",
      desc: "行为安全、疲劳健康、风险趋势、稳定性，每个分数都能展开看构成。",
    },
    {
      icon: Icon.Scale,
      title: "可解释扣分",
      desc: "每一分的来源都能追溯到具体事件、时间、地点和置信度，没有黑箱。",
    },
    {
      icon: Icon.Bell,
      title: "骑行零打扰",
      desc: "骑行中不弹窗、不语音、不震动、不覆盖导航；所有事件骑行结束后才可见。",
    },
    {
      icon: Icon.Loop,
      title: "干预闭环",
      desc: "站长记录约谈、调班、培训，7 天后自动观察效果，未回升提示升级干预。",
    },
    {
      icon: Icon.Lock,
      title: "隐私优先",
      desc: "骑手只看自己，站长只看本站；头盔自拍只存本机，不上传、不进后台。",
    },
    {
      icon: Icon.Chat,
      title: "可申诉",
      desc: "骑手可标记误判，运营复核后分数回滚；申诉不影响干预记录。",
    },
  ];
  return (
    <section id="features" className="mx-auto max-w-6xl px-6 py-24">
      <Reveal>
        <div className="mx-auto mb-14 max-w-2xl text-center">
          <h2 className="text-3xl font-semibold tracking-tight text-[#202929] lg:text-4xl">
            不是又一个罚款工具
          </h2>
          <p className="mt-4 leading-relaxed text-[#202929]/65">
            我们把每一条规则都设计成「让骑手自己看懂」，而不是让系统替骑手做决定。
          </p>
        </div>
      </Reveal>
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
        {features.map((f, i) => {
          const IconC = f.icon;
          return (
            <Reveal key={f.title} delay={i * 0.06}>
              <div className="group h-full rounded-2xl border border-[#202929]/8 bg-white p-6 transition-all hover:-translate-y-0.5 hover:border-[#202929]/16">
                <div className="mb-4 grid h-11 w-11 place-items-center rounded-xl bg-[#eef3f0] text-[#1f3a3f] transition-colors group-hover:bg-[#1f3a3f] group-hover:text-white">
                  <IconC className="h-5 w-5" />
                </div>
                <h3 className="mb-1.5 text-base font-semibold text-[#202929]">{f.title}</h3>
                <p className="text-sm leading-relaxed text-[#202929]/65">{f.desc}</p>
              </div>
            </Reveal>
          );
        })}
      </div>
    </section>
  );
}

/* ============================================================
 * 6) 产品演示：大截图 + 标注
 * ============================================================ */
function ProductDemo() {
  return (
    <section id="demo" className="overflow-hidden bg-[#202929] py-24 text-white">
      <div className="mx-auto max-w-6xl px-6">
        <Reveal>
          <div className="max-w-2xl">
            <span className="text-xs uppercase tracking-[0.2em] text-white/50">站长端安全画像</span>
            <h2 className="mt-3 text-3xl font-semibold tracking-tight lg:text-4xl">
              从高风险名单，到一次真实的约谈。
            </h2>
            <p className="mt-4 leading-relaxed text-white/70">
              总览页把全站骑手按等级分层；点进画像详情，就能看到雷达图、扣分明细、近 30 天趋势，
              以及系统建议的 3 条干预动作。
            </p>
          </div>
        </Reveal>

        <div className="mt-14 grid items-start gap-6 lg:grid-cols-3">
          <Reveal delay={0.1} className="lg:col-span-2">
            <div className="rounded-2xl bg-white p-6 text-[#202929] shadow-2xl">
              <div className="mb-5 flex items-center justify-between">
                <div>
                  <div className="text-xs uppercase tracking-wider text-[#202929]/50">王* 的安全画像</div>
                  <div className="mt-1 flex items-baseline gap-3">
                    <span className="text-3xl font-semibold tabular-nums">50</span>
                    <span className="text-sm text-[#202929]/60">高风险</span>
                    <span className="rounded-full bg-[#fbe9e7] px-2 py-0.5 text-xs font-medium text-[#9c2f27]">XX站</span>
                  </div>
                </div>
                <div className="flex gap-2">
                  <span className="rounded-full bg-[#1f3a3f] px-3 py-1.5 text-xs text-white">记录干预</span>
                  <span className="rounded-full border border-[#202929]/15 px-3 py-1.5 text-xs">导出 PDF</span>
                </div>
              </div>

              <div className="mb-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="rounded-xl bg-[#f7f6f1] p-4">
                  <div className="mb-2 text-xs text-[#202929]/50">四维雷达</div>
                  <svg viewBox="0 0 200 180" className="w-full" aria-hidden="true">
                    <g transform="translate(100,90)" fill="none" stroke="rgba(32,41,41,.15)">
                      <polygon points="0,-70 70,0 0,70 -70,0" />
                      <polygon points="0,-45 45,0 0,45 -45,0" />
                      <line x1="0" y1="-70" x2="0" y2="70" />
                      <line x1="-70" y1="0" x2="70" y2="0" />
                    </g>
                    <g transform="translate(100,90)">
                      <polygon
                        points="0,-35 30,0 0,35 -70,0"
                        fill="rgba(85,123,121,.28)"
                        stroke="#557b79"
                        strokeWidth="2"
                      />
                    </g>
                  </svg>
                </div>
                <div className="rounded-xl bg-[#f7f6f1] p-4 text-sm">
                  <div className="mb-2 text-xs text-[#202929]/50">扣分明细</div>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-[#202929]/70">急刹 10 次</span>
                      <span className="font-medium text-[#9c2f27]">-20</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#202929]/70">超速 2 次</span>
                      <span className="font-medium text-[#9c2f27]">-4</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#202929]/70">连续骑行 4 次</span>
                      <span className="font-medium text-[#9c2f27]">-20</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-[#202929]/70">夜间骑行 2 次</span>
                      <span className="font-medium text-[#9c2f27]">-6</span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="rounded-xl bg-[#f7f6f1] p-4">
                <div className="mb-2 text-xs text-[#202929]/50">近 30 天趋势</div>
                <svg viewBox="0 0 600 80" className="w-full" aria-hidden="true">
                  <polyline
                    fill="none"
                    stroke="#557b79"
                    strokeWidth="2.5"
                    points="0,20 100,26 200,32 300,38 400,46 500,54 600,62"
                  />
                  <circle cx="600" cy="62" r="4" fill="#b6483f" />
                </svg>
              </div>
            </div>
          </Reveal>

          <div className="space-y-4">
            {[
              { n: "01", t: "按等级分层", d: "优秀 / 良好 / 注意 / 高风险，点卡片直接筛选。" },
              { n: "02", t: "可解释扣分", d: "每一行事件带时间、地址、置信度，申诉时可回放。" },
              { n: "03", t: "干预即记录", d: "约谈、调班、培训三种动作，保存后进入时间线。" },
            ].map((s, i) => (
              <Reveal key={s.n} delay={0.2 + i * 0.1}>
                <div className="rounded-2xl border border-white/12 bg-white/5 p-5 backdrop-blur">
                  <div className="mb-1 font-mono text-xs text-white/40">{s.n}</div>
                  <div className="mb-1 text-base font-semibold">{s.t}</div>
                  <div className="text-sm leading-relaxed text-white/70">{s.d}</div>
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

/* ============================================================
 * 7) 免费开放（作业演示项目，不设付费套餐）
 * ============================================================ */
function FreeBand() {
  const groups = [
    {
      name: "骑手端",
      desc: "给骑手自己看：今天状态怎么样、哪里扣了分、有疑问就申诉。",
      features: ["个人安全状态卡片", "四维评分与扣分明细", "事件复核说明与申诉入口", "头盔自查打卡"],
      cta: "进入骑手端",
      href: "/rider",
    },
    {
      name: "站长端",
      desc: "给站长做干预：谁需要聊一聊、聊完有没有变好。",
      features: ["全站安全画像总览", "高风险骑手列表", "干预记录与 7 天观察", "申诉复核", "画像打印导出"],
      cta: "进入站长端",
      href: "/station",
    },
  ];
  return (
    <section id="free" className="mx-auto max-w-6xl px-6 py-24">
      <Reveal>
        <div className="mx-auto mb-14 max-w-2xl text-center">
          <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-[#202929]/10 bg-white px-3 py-1 text-xs font-medium text-[#2f6b4a]">
            <span className="h-1.5 w-1.5 rounded-full bg-[#4f8f6b]" />
            不收钱，也不靠这个挣钱
          </span>
          <h2 className="text-3xl font-semibold tracking-tight text-[#202929] lg:text-4xl">全部功能免费开放</h2>
          <p className="mt-4 text-[#202929]/65">
            这是一个课程作业的演示项目：没有付费套餐、没有试用期倒计时，所有功能开箱可用。
          </p>
        </div>
      </Reveal>
      <div className="grid items-stretch gap-6 md:grid-cols-2">
        {groups.map((g, i) => (
          <Reveal key={g.name} delay={i * 0.08}>
            <div className="flex h-full flex-col rounded-2xl border border-[#202929]/10 bg-white p-8 transition-colors hover:border-[#202929]/20">
              <div className="mb-1 flex items-center gap-3">
                <span className="text-sm font-medium text-[#202929]/60">{g.name}</span>
                <span className="rounded-full bg-[#e8f2ec] px-2.5 py-0.5 text-xs font-semibold text-[#2f6b4a]">
                  免费
                </span>
              </div>
              <p className="mb-6 text-sm leading-relaxed text-[#202929]/65">{g.desc}</p>
              <Link
                href={g.href}
                className="mb-6 w-full rounded-full bg-[#1f3a3f] text-center font-medium leading-[44px] text-white transition-colors hover:bg-[#24464c]"
                style={{ minHeight: 44 }}
              >
                {g.cta}
              </Link>
              <ul className="space-y-3 text-sm">
                {g.features.map((f) => (
                  <li key={f} className="flex items-start gap-2.5">
                    <span className="mt-0.5 grid h-4 w-4 shrink-0 place-items-center rounded-full bg-[#e8f2ec] text-[#2f6b4a]">
                      <Icon.Check className="h-2.5 w-2.5" />
                    </span>
                    <span className="text-[#202929]/80">{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          </Reveal>
        ))}
      </div>
      <Reveal>
        <p className="mt-8 text-center text-sm text-[#202929]/50">
          评分只用于提醒与关怀：不扣款、不排名惩罚、不公开曝光。
        </p>
      </Reveal>
    </section>
  );
}

/* ============================================================
 * 8) 评价轮播
 * ============================================================ */
function Testimonials() {
  const list = [
    {
      quote:
        "以前只能用罚款去管骑手，现在能用数据去理解他。王* 从 50 分回升到 72，是约谈 + 调班做出来的。",
      name: "李站长",
      role: "XX站 · 中心城",
      rating: 5,
      initial: "李",
    },
    {
      quote: "安全状态卡片就在首页，不需要点开任何东西。看到「连续骑行 >2 小时」时，我会自己停一会儿。",
      name: "王骑手",
      role: "闪送 · 3 年工龄",
      rating: 5,
      initial: "王",
    },
    {
      quote: "最打动我的是申诉入口。有一次减速带被判成急刹，点了申诉，第二天分数回来了。",
      name: "赵骑手",
      role: "顺丰同城 · 1 年工龄",
      rating: 5,
      initial: "赵",
    },
    {
      quote: "区域 8 个站点统一用同一套权重，运营周报能直接对比哪个站干预有效，省了大量对齐成本。",
      name: "陈运营",
      role: "区域 · 华东",
      rating: 5,
      initial: "陈",
    },
  ];
  const [idx, setIdx] = useState(0);
  const visible = [list[idx], list[(idx + 1) % list.length]];

  return (
    <section id="testimonials" className="bg-[#f7f6f1] py-24">
      <div className="mx-auto max-w-6xl px-6">
        <Reveal>
          <div className="mb-12 flex flex-wrap items-end justify-between gap-4">
            <div>
              <h2 className="text-3xl font-semibold tracking-tight text-[#202929] lg:text-4xl">
                真实的人，真实的分数
              </h2>
              <p className="mt-3 max-w-xl text-[#202929]/65">
                站长、骑手、运营——三种角色，一套可解释的安全状态。
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setIdx((idx - 1 + list.length) % list.length)}
                className="grid h-11 w-11 place-items-center rounded-full border border-[#202929]/12 bg-white hover:bg-[#202929]/5"
                aria-label="上一条"
              >
                <Icon.Chevron className="h-4 w-4 rotate-90" />
              </button>
              <button
                onClick={() => setIdx((idx + 1) % list.length)}
                className="grid h-11 w-11 place-items-center rounded-full border border-[#202929]/12 bg-white hover:bg-[#202929]/5"
                aria-label="下一条"
              >
                <Icon.Chevron className="h-4 w-4 -rotate-90" />
              </button>
            </div>
          </div>
        </Reveal>

        <div className="grid gap-6 md:grid-cols-2">
          <AnimatePresence mode="wait">
            {visible.map((t, i) => (
              <motion.div
                key={`${t.name}-${idx}-${i}`}
                initial={{ opacity: 0, y: 16 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -16 }}
                transition={{ duration: 0.4, delay: i * 0.06 }}
                className={cn(
                  "rounded-2xl border border-[#202929]/8 bg-white p-8",
                  i === 1 && "hidden md:block",
                )}
              >
                <div className="mb-4 flex gap-0.5 text-[#c98a2e]">
                  {Array.from({ length: t.rating }).map((_, k) => (
                    <Icon.Star key={k} className="h-4 w-4" />
                  ))}
                </div>
                <blockquote className="text-base leading-relaxed text-[#202929]/85">“{t.quote}”</blockquote>
                <div className="mt-6 flex items-center gap-3">
                  <div className="grid h-10 w-10 place-items-center rounded-full bg-[#1f3a3f] text-sm font-semibold text-white">
                    {t.initial}
                  </div>
                  <div>
                    <div className="text-sm font-semibold text-[#202929]">{t.name}</div>
                    <div className="text-xs text-[#202929]/55">{t.role}</div>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
        </div>

        <div className="mt-8 flex justify-center gap-1.5">
          {list.map((_, i) => (
            <button
              key={i}
              onClick={() => setIdx(i)}
              aria-label={`跳转到第 ${i + 1} 条`}
              className={cn(
                "h-1.5 rounded-full transition-all",
                i === idx ? "w-6 bg-[#1f3a3f]" : "w-1.5 bg-[#202929]/20 hover:bg-[#202929]/40",
              )}
            />
          ))}
        </div>
      </div>
    </section>
  );
}

/* ============================================================
 * 9) FAQ 手风琴
 * ============================================================ */
function FAQ() {
  const items = [
    {
      q: "评分会不会影响骑手收入？",
      a: "不会。评分只用于关怀和预防，不用于扣款、排名惩罚或公开曝光。系统会明确标注「仅提示」的低置信度事件。",
    },
    {
      q: "骑手怎么申诉？",
      a: "在安全状态页底部点「对评分有疑问？申诉」，选择事件、原因、填写说明即可。运营复核后分数会回滚，申诉不影响干预记录。",
    },
    {
      q: "头盔自拍会被站长看到吗？",
      a: "不会。照片默认只存手机本地，不上传后端、不进入站长端、不用于人脸识别，可随时删除。站长端只显示匿名聚合完成率。",
    },
    {
      q: "骑行中会弹窗打扰导航吗？",
      a: "不会。骑行过程中安全模块静默记录，不弹窗、不语音、不震动、不覆盖导航。所有事件骑行结束后才在安全状态页可见。",
    },
    {
      q: "为什么逆行和闯红灯不扣分？",
      a: "零成本方案下，没有路网方向和信号灯相位数据，自动判定误报率高。当前版本主动降级为提示，宁可漏判不冤枉骑手。",
    },
    {
      q: "数据不足时怎么办？",
      a: "有效骑行少于 3 天或总行程少于 5 次时，系统显示「样本不足」，不评级、不进入高风险列表，只提示多记录。",
    },
  ];
  const [open, setOpen] = useState<number | null>(0);

  return (
    <section id="faq" className="mx-auto max-w-6xl px-6 py-24">
      <div className="grid gap-12 lg:grid-cols-[340px_1fr]">
        <Reveal>
          <div>
            <h2 className="text-3xl font-semibold tracking-tight text-[#202929] lg:text-4xl">常见问题</h2>
            <p className="mt-3 leading-relaxed text-[#202929]/65">
              这里没有的答案，可以在产品里直接点「申诉」问运营。
            </p>
          </div>
        </Reveal>
        <div className="space-y-3">
          {items.map((it, i) => {
            const isOpen = open === i;
            return (
              <Reveal key={it.q} delay={i * 0.04}>
                <div className="overflow-hidden rounded-2xl border border-[#202929]/10 bg-white">
                  <button
                    onClick={() => setOpen(isOpen ? null : i)}
                    aria-expanded={isOpen}
                    className="flex min-h-[56px] w-full items-center justify-between gap-4 px-6 py-4 text-left"
                  >
                    <span className="font-medium text-[#202929]">{it.q}</span>
                    <Icon.Chevron
                      className={cn(
                        "h-4 w-4 shrink-0 text-[#202929]/50 transition-transform",
                        isOpen && "rotate-180",
                      )}
                    />
                  </button>
                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        key="content"
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.25, ease: [0.2, 0.9, 0.2, 1] }}
                        className="overflow-hidden"
                      >
                        <div className="px-6 pb-5 text-sm leading-relaxed text-[#202929]/70">{it.a}</div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </Reveal>
            );
          })}
        </div>
      </div>
    </section>
  );
}

/* ============================================================
 * 10) 最终 CTA
 * ============================================================ */
function FinalCTA() {
  return (
    <section id="cta" className="bg-[#1f3a3f] py-24 text-white">
      <div className="mx-auto max-w-6xl px-6 text-center">
        <Reveal>
          <h2 className="mx-auto max-w-3xl text-3xl font-semibold leading-[1.1] tracking-tight lg:text-5xl">
            给骑手一个看得懂的安全状态。
          </h2>
          <p className="mx-auto mt-6 max-w-xl text-lg leading-relaxed text-white/70">
            全部功能免费开放，不设付费套餐，10 分钟接入第一个站点。
          </p>
          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link
              href="/rider"
              className="inline-flex min-h-[48px] items-center gap-2 rounded-full bg-white px-6 font-medium text-[#1f3a3f] transition-colors hover:bg-white/95"
            >
              免费使用 <Icon.Arrow className="h-4 w-4" />
            </Link>
            <Link
              href="/station"
              className="inline-flex min-h-[48px] items-center gap-2 rounded-full border border-white/25 px-6 font-medium text-white transition-colors hover:bg-white/10"
            >
              预约产品演示
            </Link>
          </div>
          <p className="mt-6 text-xs text-white/40">无需付费 · 数据可随时导出 · 评分不用于处罚</p>
        </Reveal>
      </div>
    </section>
  );
}

/* ============================================================
 * 11) 页脚
 * ============================================================ */
function Footer() {
  const cols = [
    {
      t: "产品",
      l: [
        { label: "骑手端", href: "/rider" },
        { label: "站长画像", href: "/station" },
        { label: "申诉复核", href: "/station#appeals" },
        { label: "API 文档", href: "http://127.0.0.1:8000/docs" },
      ],
    },
    {
      t: "免费功能",
      l: [
        { label: "骑手安全状态", href: "/rider" },
        { label: "站长画像总览", href: "/station" },
        { label: "申诉复核", href: "/station" },
        { label: "干预记录", href: "/station" },
      ],
    },
    {
      t: "资源",
      l: [
        { label: "算法说明", href: "#features" },
        { label: "常见问题", href: "#faq" },
        { label: "更新日志", href: "#demo" },
        { label: "隐私", href: "#faq" },
      ],
    },
    {
      t: "公司",
      l: [
        { label: "关于", href: "#" },
        { label: "招聘", href: "#" },
        { label: "联系方式", href: "#" },
        { label: "隐私政策", href: "#" },
      ],
    },
  ];
  return (
    <footer className="border-t border-[#202929]/8 bg-[#f3f2ed]">
      <div className="mx-auto max-w-6xl px-6 py-16">
        <div className="grid grid-cols-2 gap-8 md:grid-cols-6">
          <div className="col-span-2">
            <div className="mb-3 flex items-center gap-2.5 font-semibold text-[#202929]">
              <span className="grid h-8 w-8 place-items-center rounded-full bg-[#1f3a3f]">
                <Icon.Shield className="h-4 w-4 text-white" />
              </span>
              安全画像
            </div>
            <p className="max-w-xs text-sm leading-relaxed text-[#202929]/60">
              可解释、可申诉、只关怀不处罚的骑手安全状态评估。
            </p>
          </div>
          {cols.map((c) => (
            <div key={c.t}>
              <div className="mb-3 text-xs font-semibold uppercase tracking-wider text-[#202929]/50">{c.t}</div>
              <ul className="space-y-2">
                {c.l.map((l) => (
                  <li key={l.label}>
                    <a href={l.href} className="text-sm text-[#202929]/70 transition-colors hover:text-[#202929]">
                      {l.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="mt-12 flex flex-col items-center justify-between gap-3 border-t border-[#202929]/8 pt-8 text-xs text-[#202929]/50 sm:flex-row">
          <div>© 2026 安全画像 · 仅用于关怀预防，不用于处罚排名</div>
          <div className="flex gap-4">
            <a href="#" className="hover:text-[#202929]">服务条款</a>
            <a href="#" className="hover:text-[#202929]">隐私政策</a>
            <a href="#" className="hover:text-[#202929]">安全报告</a>
          </div>
        </div>
      </div>
    </footer>
  );
}

/* ============================================================
 * 页面组装
 * ============================================================ */
export function LandingPage() {
  return (
    <div className="bg-[#f3f2ed] text-[#202929]">
      <Navbar />
      <main>
        <Hero />
        <LogoBar />
        <StatsBar />
        <Features />
        <ProductDemo />
        <FreeBand />
        <Testimonials />
        <FAQ />
        <FinalCTA />
      </main>
      <Footer />
    </div>
  );
}
