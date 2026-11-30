# -*- coding: utf-8 -*-
"""生成《答辩讲稿_安骑链SafeRide.docx》（与 22 页 PPT 逐页对应）。"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from presentation import docx_kit as K
from presentation.slides import BRAND, MEMBERS, SLIDES, TOTAL

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                   "答辩讲稿_安骑链SafeRide.docx")

SHORT = {
    1: "封面", 2: "问题", 3: "根因", 4: "答案", 5: "定位", 6: "架构", 7: "创新体系",
    8: "创新点一 · 安全分", 9: "创新点一 · 公平性", 10: "创新点二 · NFR", 11: "创新点三 · 取证",
    12: "创新点四 · 驾驶舱", 13: "流程一 · 安全分闭环", 14: "流程二 · 极速理赔", 15: "流程三 · 装备流转",
    16: "产品体系", 17: "落地验证", 18: "运营", 19: "商业模式", 20: "增长飞轮", 21: "风险与合规", 22: "结语",
}

TARGET_SECONDS = 13 * 60          # 目标总时长
CHARS_PER_SEC = 4.2               # 中文口播速度


def build_timeline():
    """按字数分配时长，归一到目标总时长，返回每页 (起, 止) 秒。"""
    raw = [max(len(s["notes"]), 40) / CHARS_PER_SEC for s in SLIDES]
    scale = TARGET_SECONDS / sum(raw)
    t, out = 0.0, []
    for d in raw:
        dur = d * scale
        out.append((t, t + dur))
        t += dur
    return out


def mmss(sec):
    m, s = divmod(int(round(sec)), 60)
    return f"{m}:{s:02d}"


def main():
    doc = K.new_doc(margin_cm=(2.4, 2.4, 2.4, 2.4))
    K.header_footer(doc, f"互联网思维与实践 · 答辩讲稿 · {BRAND}", "— ", 9)

    K.heading(doc, f"{BRAND} · 小组项目展示讲稿", 1, size=18, align="center", before=6, after=6)
    K.para(doc, f"配套 PPT 共 {TOTAL} 页 ｜ 建议时长 12—15 分钟 ｜ 第六组", size=11, align="center", indent=False, after=4)
    K.para(doc, "小组成员：" + "、".join(MEMBERS), size=11, align="center", indent=False, after=18)

    K.heading(doc, "使用说明", 2, size=13, before=6)
    K.para(doc, "本讲稿与 PPT 逐页对应，每页给出“讲什么”的口播内容与建议用时。答辩时可自行增删，"
                "但请守住三条：第一，第 7 页要说清四个创新点各自的实现状态，不夸大；第二，第 8、9、12、17 页是"
                "本次真正交付的部分，要讲透——尤其第 17 页是所有“可验证”的证据页；第三，凡是设计态的功能"
                "（NFR 权益、一键取证、保险分佣），主动说明“设计中”，比被追问后承认更好。", size=11.5, after=10)

    tl = build_timeline()

    K.heading(doc, "时间分配总表", 2, size=13, before=14)
    rows = [[f"{s['n']:02d}", SHORT.get(s["n"], ""), s["title"], f"{mmss(t0)} — {mmss(t1)}",
             f"{int(round(t1 - t0))} 秒"] for s, (t0, t1) in zip(SLIDES, tl)]
    K.table(doc, ["页", "环节", "标题", "时间", "时长"], rows,
            widths=[1.1, 3.2, 7.0, 2.9, 1.6], size=9.5)
    K.caption(doc, "表 0-1　22 页讲稿的时间分配（按口播字数归一，总时长 13:00）")

    for s, (t0, t1) in zip(SLIDES, tl):
        K.page_break(doc)
        head = f"第 {s['n']:02d} 页 · {SHORT.get(s['n'], '')}：{s['title']}"
        K.heading(doc, head, 2, size=13.5, before=0, after=4)
        K.para(doc, f"建议用时 {mmss(t0)} — {mmss(t1)}（{int(round(t1 - t0))} 秒）　｜　"
                    f"页面要点：{s.get('sub') or s.get('tag') or ''}", size=10.5, indent=False, after=8,
               color="666666")
        K.para(doc, s["notes"], size=12.5, after=10)

        # 附：页面上的关键数字，方便临场对答
        keys = []
        for f in ("points", "stats", "levels", "unit", "revenue"):
            for it in s.get(f, []) or []:
                if isinstance(it, dict):
                    label = it.get("label") or it.get("v") or it.get("t")
                    big = it.get("big") or it.get("k") or it.get("p") or it.get("r")
                    if big and label:
                        keys.append(f"{big} {label}")
        if keys:
            K.para(doc, "提词（看一眼就能接上）", size=11, bold=True, indent=False, before=4, after=2, color="1f3a3f")
            for k in keys[:6]:
                K.bullet(doc, k, size=10.5)

        if s.get("foot"):
            K.para(doc, "页脚提示：" + s["foot"].replace("&amp;", "&"), size=10.5, indent=False, color="666666")

    K.page_break(doc)
    K.heading(doc, "可能被追问的五个问题", 2, size=13.5, before=0)
    qa = [
        ("这套东西真的能跑吗？", "能。后端 python -m uvicorn backend.app:app --port 8000，前端 npm run dev；"
                          "39 个自动化测试全部通过，演示数据任何人跑一次 seed 都完全一致。现场可以打开 /docs 手动调接口。"),
        ("安全分会不会变成新的罚款工具？", "不会，而且我们把它写进了规则：低置信度只提示不扣分；超速 25—28 只提示；"
                                "人行道单日最多扣 2 分；申诉通过扣分直接置 0 并留档。分数只用于提醒与关怀，不扣款、不排名、不曝光。"),
        ("GPS 精度不够，判得准吗？", "判不准的我们不判：城区 accuracy 常在 10—30 米，车道宽 2—3 米，"
                          "所以车道级事件只在 accuracy < 15 米且 OSM 有标注时才扣分；逆行、闯红灯、头盔佩戴一律不自动判定。"),
        ("NFR、一键取证、保险分佣做了吗？", "没有，这三块是设计态，第 7 页已经明确标注。这次交付的是安全分引擎与站长驾驶舱的可运行版本，"
                                "先证明“分数算得住、站长用得上”，再谈装备与理赔。"),
        ("为什么不做原生 App？", "演示环境选浏览器内的手机外框，是为了零安装、现场就能演示；IMU 与 GPS 的采集流程在报告第 4 章"
                        "写成了可开发的规格，原生端是下一步。"),
    ]
    for i, (q, a) in enumerate(qa, 1):
        K.para(doc, f"Q{i}　{q}", size=12, bold=True, indent=False, before=8, after=2)
        K.para(doc, a, size=11.5, after=6)

    doc.save(OUT)
    total_pages = len(SLIDES)
    print("已生成：", OUT)
    print(f"页数 {total_pages} ｜ 估算总时长 {mmss(tl[-1][1])}")


if __name__ == "__main__":
    main()
