# -*- coding: utf-8 -*-
"""生成《期末报告_安骑链SafeRide.docx》（课程期末论文格式，8 章）。

图片取自 docs/screenshots（真实界面截图），表格数据取自仓库实测结果。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from presentation import docx_kit as K
from presentation.slides import MEMBERS

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "screenshots")
OUT = os.path.join(ROOT, "期末报告_安骑链SafeRide.docx")

TITLE = "安骑链 SafeRide：面向即时配送骑手的安全状态评估与干预系统"
SUB = "互联网思维与实践 · 小组项目设计报告"
TEACHER = "指导教师：×××"
DATE = "2026 年 12 月"


def shot(name):
    return os.path.join(SHOTS, name)


def cover(doc):
    for _ in range(3):
        K.para(doc, "", indent=False)
    K.para(doc, "互联网思维与实践", size=14, align="center", indent=False, after=6)
    K.para(doc, "小组项目设计报告", size=22, bold=True, align="center", indent=False, after=30, font=K.HEI)
    K.para(doc, TITLE, size=17, bold=True, align="center", indent=False, after=10, font=K.HEI)
    K.para(doc, "—— 四维安全分、可解释扣分与站长干预闭环的工程实现 ——", size=12, align="center", indent=False, after=40)
    members = "、".join(MEMBERS)
    for line in (f"小组成员：{members}", "第六组", TEACHER):
        K.para(doc, line, size=12, align="center", indent=False, after=8)
    for _ in range(4):
        K.para(doc, "", indent=False)
    K.para(doc, DATE, size=12, align="center", indent=False)


def abstract(doc):
    K.h(doc, "摘　要", 1, new_page=True)
    K.para(doc, "外卖与快递骑手的事故率显著高于普通骑行人群，但在现有平台治理中，安全既没有被计量，也没有被定价："
                "骑手跑得越快收入越高，站点只有在事故发生后才知道风险，保险与政府监管缺少连续的行为数据。"
                "本文提出并实现了「安骑链 SafeRide」——一个不处罚骑手、只做风险沟通的安全状态评估系统。")
    K.para(doc, "系统的核心是一个可解释的四维评分引擎：行为安全 40 分、疲劳健康 30 分、风险趋势 20 分、稳定性 10 分，"
                "合计 100 分，按 85 / 70 / 55 三档划分为优秀、良好、注意、高风险，有效骑行不足 3 天或不足 5 次直接标记"
                "「样本不足」而不硬评。骑行数据在手机端只做规则粗筛，候选事件连同原始特征（加速度峰值、前后速度、定位精度）"
                "上传后端复核，由后端确定置信度与扣分，并写入每日评分表；骑手可对任一扣分事件提出申诉，复核通过后扣分置 0、"
                "分数回滚，原始扣分留档可审计。")
    K.para(doc, "工程实现上，系统由 FastAPI + SQLite 后端、Next.js 落地页与两端界面组成：骑手端 5 个页面、站长端 4 个视图、"
                "20 个 HTTP 接口、39 个自动化测试。评分链路与干预闭环已在可运行原型上验证：示例站点 10 名骑手分别落在"
                "高风险 50 分、注意 62 / 66 分、良好 74 / 77 分、优秀 88 / 90 / 93 分与样本不足一档；申诉通过后事件扣分 2 分回滚、"
                "原始扣分保留；手机浏览器可用真实定位与加速度完成「采集—粗筛—上报—复核」闭环。"
                "NFR 权益、一键取证与保险分佣三部分仍为设计态，本文明确标注并说明其验证路径。")
    K.para(doc, "关键词：骑手安全；行为评分；可解释算法；干预闭环；隐私设计；FastAPI", size=12, bold=False, indent=False, before=8)
    K.para(doc, "Abstract", size=12, bold=True, indent=False, before=14, after=4, font=K.HEI)
    K.para(doc, "Delivery riders face far higher crash risk than ordinary cyclists, yet platform governance neither measures nor "
                "prices safety. This paper presents SafeRide, a non-punitive rider-safety assessment system built around an "
                "explainable four-dimensional score (behavior 40, fatigue 30, trend 20, stability 10). Candidate events are "
                "screened on-device and re-reviewed on the server, where confidence levels and deductions are decided; riders may "
                "appeal any deduction, and a successful appeal zeroes the deduction and rolls back the score while keeping an "
                "audit trail. The prototype comprises a FastAPI + SQLite backend, a Next.js landing page and two client surfaces "
                "(5 rider screens, 4 station views, 20 endpoints, 39 automated tests). NFR benefits, one-tap evidence collection "
                "and insurance revenue sharing remain at design stage and are labelled as such.", size=10.5, indent=False)


TOC_ENTRIES = [
    (1, "摘　要"), (1, "1　产品概述"),
    (2, "1.1　背景与痛点"), (2, "1.2　定位与目标"), (2, "1.3　核心理念与理论依据"),
    (2, "1.4　目标用户与角色"), (2, "1.5　报告结构"),
    (1, "2　创新设计"),
    (2, "2.1　对标反思：为什么现有做法不闭环"), (2, "2.2　一个内核、四个支柱"),
    (2, "2.3　支柱一：安全分引擎"), (2, "2.4　支柱一（续）：公平性设计"),
    (2, "2.5　支柱二：NFR 非现金权益（设计态）"), (2, "2.6　支柱三：一键取证与极速理赔（设计态）"),
    (2, "2.7　支柱四：站长安全驾驶舱"),
    (1, "3　产品与服务设计"),
    (2, "3.1　端—云—链—生态五层架构"), (2, "3.2　骑手端功能模块"), (2, "3.3　站长端功能模块"),
    (2, "3.4　数据模型与接口"), (2, "3.5　优先级与 MVP"), (2, "3.6　已实现原型与验证"),
    (1, "4　核心流程"),
    (2, "4.1　流程一：安全分日常闭环（已实现）"), (2, "4.2　流程二：取证理赔（设计态）"),
    (2, "4.3　流程三：装备流转（设计态）"), (2, "4.4　异常处理原则"),
    (1, "5　运营体系"),
    (2, "5.1　冷启动四周"), (2, "5.2　站长日常动作"), (2, "5.3　骑手侧的关怀与申诉文化"),
    (1, "6　商业模式"),
    (2, "6.1　精益画布要点"), (2, "6.2　单站单元经济"), (2, "6.3　本次作业的定位说明"),
    (1, "7　落地路径"),
    (2, "7.1　分阶段路线"), (2, "7.2　预算"), (2, "7.3　首站落地检查清单"), (2, "7.4　实现与设计的差距"),
    (1, "8　附录"),
    (2, "8.1　评分参数表"), (2, "8.2　指标口径"), (2, "8.3　接口清单"), (2, "8.4　运行与部署"),
    (1, "参考文献"), (1, "附：分工说明"),
]


def write_toc(doc, pagemap=None):
    for level, text in TOC_ENTRIES:
        page = (pagemap or {}).get(text, "")
        K.toc_line(doc, text, page, level=level)


def toc(doc, pagemap=None):
    K.h(doc, "目　录", 1, new_page=True)
    K.para(doc, "", indent=False, after=4)
    write_toc(doc, pagemap)


def chapter1(doc):
    K.h(doc, "1　产品概述", 1, new_page=True)

    K.h(doc, "1.1　背景与痛点", 2)
    K.para(doc, "即时配送把「快」变成了可量化的收入：单量、超时率、准时率直接决定骑手收入与站点考核。"
                "但「稳」没有任何价格——慢一分钟扣钱，闯一次红灯没人知道。结果是骑手被迫在收入与安全之间做选择，"
                "而这种选择并不是个人道德问题，而是激励结构问题。")
    K.para(doc, "沿产业链看，四个主体各有各的痛：骑手「说不清」——出事后责任与损失难以界定，小额事故平均要 7–15 天才能结案；"
                "站点「看不见」——只有事故通报，没有事前预警，管理动作只能事后补救；保险「算不准」——缺少连续行为数据，"
                "只能按车型与城市粗放定价；政府「管不到」——缺少可核验的过程数据，只能做运动式整治。"
                "四方痛点指向同一个结构性缺口：安全既没有被计量，也没有被定价，更没有形成交易闭环。")

    K.h(doc, "1.2　定位与目标", 2)
    K.para(doc, "本项目不做跑单平台，也不做罚款工具，而是做骑手安全的「基础设施」："
                "把安全状态变成一个看得懂、能行动、可申诉的数字，让骑手知道自己现在怎么样，让站长知道该找谁谈、谈完有没有变好。")
    K.para(doc, "产品目标有三条：一是可解释，任何分数都能展开到四维构成与具体扣分明细；二是可行动，站长拿到的是「本周约谈 3 人」"
                "这样的动作清单而不是排行榜；三是零打扰，骑行过程中不弹窗、不播报、不震动、不覆盖导航，安全模块只在后台静默记录。")

    K.h(doc, "1.3　核心理念与理论依据", 2)
    K.para(doc, "理念一：衡量优先于惩罚。安全行为在收入结构里没有价格，骑手自然不会为它付费；先让它可被计量，才谈得上被激励。")
    K.para(doc, "理念二：把系统性压力从个体身上卸下来。超速往往来自派单时限，而不是骑手偏好冒险。系统因此在算法层面做三件事："
                "25–28 km/h 只提示不扣分（对应执法 10% 容差）、无车道标注路段借道豁免、人行道单日扣分上限 2 分。")
    K.para(doc, "理念三：只关怀，不处罚。分数不进入扣款、排名惩罚与公开曝光，只用于提醒与约谈，这一条写进了产品规则与隐私边界。")
    K.para(doc, "理论依据上，本文沿用多任务委托—代理框架（Holmström & Milgrom, 1991）：当委托人只看得到一个任务（速度）的结果，"
                "代理人必然把努力配置到可被观测的任务上，牺牲不可观测的任务（安全）。破解办法不是加强考核，而是让安全变得可观测，"
                "并把观测结果与正向收益（NFR 权益、保费折扣、站点补贴）挂钩。")

    K.h(doc, "1.4　目标用户与角色", 2)
    K.table(doc, ["角色", "使用入口", "看得到什么", "看不到什么"],
            [["骑手", "手机端（Web/PWA，可装到主屏）", "自己的总分、四维构成、每条扣分的事件与复核说明、申诉状态", "其他骑手的数据、站点总览"],
             ["站长", "Web 后台", "本站骑手分布、高风险名单、画像详情、干预记录与 7 天效果、申诉复核", "自拍照片、跨站数据"],
             ["运营（设计中）", "Web 后台 /admin", "全站申诉、干预效果统计、规则配置", "个人身份信息与照片"]],
            widths=[2.4, 4.6, 5.4, 4.0], size=9.5)
    K.caption(doc, "表 1-1　三类角色与数据可见范围")

    K.h(doc, "1.5　报告结构", 2)
    K.para(doc, "第 2 章给出四个创新点及其实现状态；第 3 章描述产品与服务设计，并给出已实现原型的验证结果；"
                "第 4 章梳理三条核心流程与异常处理原则；第 5 章运营体系；第 6 章商业模式与单元经济；"
                "第 7 章落地路径与「实现与设计的差距」；第 8 章附录给出评分参数、指标口径与接口清单。")


def chapter2(doc):
    K.h(doc, "2　创新设计", 1, new_page=True)

    K.h(doc, "2.1　对标反思：为什么现有做法不闭环", 2)
    K.table(doc, ["既有做法", "解决了什么", "缺什么"],
            [["平台安全分", "有数据、有考核", "用于考核与派单，骑手不信任；不可申诉"],
             ["保险 UBI", "按驾驶行为定价", "只覆盖四轮车，缺少两轮连续数据"],
             ["硬件厂商", "卖头盔与记录仪", "只卖设备，不做数据与干预"],
             ["公益培训", "一次性教育", "没有后续行为反馈"]],
            widths=[3.6, 5.0, 7.6], size=9.5)
    K.caption(doc, "表 2-1　四类既有做法各自解决了一部分，但没有形成闭环")
    K.para(doc, "四者缺的是同一个东西：从「测得到」到「改得动」的闭环。安骑链的切入点就在闭环上——评分只是入口，"
                "真正交付的是站长的一次约谈、一次调班，以及 7 天后分数有没有回升。")

    K.h(doc, "2.2　一个内核、四个支柱", 2)
    K.para(doc, "一个内核是安全分引擎，四个支柱分别是：安全分引擎（已实现）、NFR 非现金权益（设计中）、一键取证与极速理赔（设计中）、"
                "站长安全驾驶舱（已实现）。四者互为支撑：没有分数，权益没有依据；没有权益，骑手没有动机；没有取证，事故说不清；"
                "没有驾驶舱，站长不知道找谁。缺一环，闭环就断。")
    K.table(doc, ["支柱", "解决的问题", "关键产物", "本项目状态"],
            [["安全分引擎", "安全可计量、可解释、可申诉", "四维分数 + 扣分明细 + 申诉复核", "已实现并验证"],
             ["NFR 权益", "让安全有正向收益", "一物一码、反金融化五红线", "设计态"],
             ["一键取证", "事故现场 60 秒固证", "时间/位置/影像/轨迹四要素", "设计态"],
             ["站长驾驶舱", "让站长看得见、动得了", "总览 + 画像 + 干预 + 复盘", "已实现并验证"]],
            widths=[3.4, 4.6, 5.6, 3.0], size=9.5)
    K.caption(doc, "表 2-2　四个支柱与实现状态（本报告所有「设计态」均指未进入本次可运行原型）")

    K.h(doc, "2.3　支柱一：安全分引擎", 2)
    K.para(doc, "总分 100，四个维度加权：行为安全 40、疲劳健康 30、风险趋势 20、稳定性 10。四个维度不是拍脑袋的权重，"
                "而是对应四类可干预的因素：今天怎么骑、累不累、最近在变好还是变坏、数据是否连续可信。")
    K.table(doc, ["维度", "满分", "主要扣分项", "设计意图"],
            [["行为安全", "40", "急刹 −2、超速 28–35 −2 / >35 −3、机动车道 −1、人行道 −1、玩手机 −2（单日扣分上限 20；连续 3 天无确认事件 +5）", "看「今天怎么骑」，但封顶避免一天毁掉一月"],
             ["疲劳健康", "30", "单次连续 >2h −5 / >3h −10；日累计 >8h −5 / >10h −10；夜间 22:00–6:00 每次 −3（封顶 −6）；两次骑行间隔 <15 分钟连续 3 次以上 −3", "疲劳是事故的前置变量，也最容易被站长干预（调班）"],
             ["风险趋势", "20", "基线 15：近 7 天事件数较前 7 天下降 +5 / 持平 0 / 上升 −5；近 30 天有事故 −10；近 7 天无急刹超速 +5", "回答「在变好还是变坏」，奖励改善而不是只惩罚"],
             ["稳定性", "10", "近 7 天记录中断 1 次 −2、3 次以上 −5", "数据不连续时分数不可信，先扣可信度"]],
            widths=[2.6, 1.6, 7.4, 4.6], size=9)
    K.caption(doc, "表 2-3　四维权重与扣分规则（细则见附录 8.1）")
    K.para(doc, "等级阈值为 85–100 优秀、70–84 良好、55–69 注意、低于 55 高风险；有效骑行不足 3 天或不足 5 次直接返回「样本不足」，"
                "不给分也不进高风险名单。这条规则是刻意设计的：数据不够时给出一个精确的分数，比不给分更危险。")
    K.para(doc, "扣分权在后台。手机端只负责粗筛候选事件与原始特征（加速度峰值、前后 3 秒速度序列、定位精度），"
                "后端完成清洗（定位误差 > 30 m 或速度 > 120 km/h 直接丢弃）、类型复核与置信度定级（high / medium / low / suppressed），"
                "再写入事件表。这样即使端侧算法被改，也无法伪造扣分。")

    K.h(doc, "2.4　支柱一（续）：公平性设计", 2)
    K.para(doc, "评分最容易出问题的地方不是数学，而是「把系统性压力算到个体头上」。系统因此在评分层做了六条让步：")
    for t in ["超速容差区：25–28 km/h 只提示不扣分，对应交通执法的 10% 容差，也给平台时限留出空间；",
              "借道豁免：道路没有非机动车道标注时，靠右借道属法律允许，不生成事件；",
              "推行豁免：人行道上速度低于 6 km/h 判为推行，不扣分；",
              "单日封顶：人行道单日最多扣 2 分，避免一次长距离违规毁掉整天；",
              "低置信度只提示：逆行、闯红灯、路面颠簸等不稳定信号一律不扣分；",
              "申诉即回滚：复核通过后扣分置 0，原始扣分保留在审计字段里。"]:
        K.bullet(doc, t, size=11.5)

    K.h(doc, "2.5　支柱二：NFR 非现金权益（设计态）", 2)
    K.para(doc, "NFR（Non-Fungible Rights）把安全行为兑换成不可转让的实物与服务权益：头盔、雨衣、检修、体检、培训名额，"
                "而不是现金。三条设计红线是：不可转让、不可兑现、不可质押。积分设有日上限与季度衰减，防止权益金融化，"
                "也防止出现「刷分套利」。这一部分在本次作业中未实现，仅保留规则设计。")

    K.h(doc, "2.6　支柱三：一键取证与极速理赔（设计态）", 2)
    K.para(doc, "事故发生后 60 秒内一键固证，采集时间、位置、影像、轨迹四要素并生成不可篡改的证据包，把 7–15 天的小额理赔压缩到 24–48 小时。"
                "技术上依赖端侧加密与第三方存证，本次未实现；实现路径与验证方式见 7.4。")

    K.h(doc, "2.7　支柱四：站长安全驾驶舱", 2)
    K.para(doc, "驾驶舱解决「知道该找谁、谈完有没有用」：总览给出本站等级分布与高风险名单，画像页给出四维雷达、扣分明细、"
                "事件明细（含每条事件的复核说明）、系统建议与干预时间线；干预记录支持「已约谈 / 已调班 / 已培训」并自动观察 7 天效果。"
                "站长看到的是动作，不是排行榜。该部分已完整实现并通过端到端验证。")


def chapter3(doc):
    K.h(doc, "3　产品与服务设计", 1, new_page=True)

    K.h(doc, "3.1　端—云—链—生态五层架构", 2)
    K.table(doc, ["层", "职责", "本项目实现"],
            [["端", "手机采集、端侧粗筛、静默上传", "浏览器/PWA：定位 + 加速度采集，规则粗筛"],
             ["云", "事件复核、每日评分、接口服务、驾驶舱", "FastAPI + SQLite（WAL），20 个接口"],
             ["链", "取证存证、权益凭证（设计态）", "未实现"],
             ["生态", "保险、租赁、培训、政府数据（设计态）", "未实现"],
             ["治理", "反金融化红线、隐私边界、申诉机制", "申诉与审计已实现；权益红线仅设计"]],
            widths=[2.0, 6.4, 7.8], size=9.5)
    K.caption(doc, "表 3-1　五层架构与实现状态")

    K.h(doc, "3.2　骑手端功能模块", 2)
    K.para(doc, "骑手端共五个页面：登录（手机号 + 验证码，演示固定 1234，选站点）→ 首页安全状态卡片（等级颜色、总分、一句话建议、数据日期，"
                "数据不足显示灰卡「样本不足，多骑几天再来看看」）→ 我的安全状态（半圆仪表盘、四维横条、可展开的扣分明细、当日事件列表、"
                "3 条本地推导的建议）→ 评分申诉（选事件、选原因、写说明、查看状态）→ 头盔自查（只写一条打卡标记，不调用相机、不上传照片）。")
    K.figure(doc, shot("rider-status.png"), "图 3-1　骑手端「我的安全状态」：四维构成与扣分明细可逐条展开（真实接口数据）", 9.0)
    K.para(doc, "骑行中零打扰是硬约束：采集页不弹窗、不播报、不震动、不覆盖导航，事件只在骑行结束后才出现在列表里。"
                "这一约束在实现上体现为「候选事件先入本机队列，每 15 秒批量静默上传」。")

    K.h(doc, "3.3　站长端功能模块", 2)
    K.para(doc, "站长端四个视图：总览、骑手画像、申诉复核、干预记录，键盘 1–4 可直接切换。总览是四等级计数卡 + 环形分布 + 高风险名单 + "
                "14 天高风险趋势；画像页是雷达图 + 扣分明细 + 30 天趋势 + 事件明细 + 系统建议 + 干预时间线，并可拖拽调整排班强度；"
                "申诉页通过即回滚分数，驳回必须写理由；干预页展示每条干预的 7 天效果。")
    K.figure(doc, shot("station-overview.png"), "图 3-2　站长端总览：等级分布、高风险名单与 14 天趋势（真实接口数据）", 15.0)
    K.figure(doc, shot("station-detail.png"), "图 3-3　骑手画像：四维雷达、扣分明细、事件复核说明、系统建议与干预时间线", 15.0)

    K.h(doc, "3.4　数据模型与接口", 2)
    K.para(doc, "数据模型以「唯一口径」为原则：骑手的分数不存 riders 表，只存在 daily_scores；有效骑行天数只从 trips 表统计；"
                "事件表同时保存 deduction 与 original_deduction，前者可被申诉清零，后者永不被改写，用于审计。")
    K.table(doc, ["表", "关键字段", "说明"],
            [["riders", "rider_id, name, phone, station_id", "不存分数与等级，避免双写不一致"],
             ["trips", "trip_id, rider_id, start_ts, end_ts, distance_m", "有效骑行天数的唯一口径"],
             ["events", "event_id, type, ts, lat/lon, speed_kmh, accuracy, raw_json, confidence, deduction, original_deduction, status", "status ∈ confirmed / suppressed / low_confidence / appealed / pending"],
             ["daily_scores", "rider_id + score_date, 四维分, total, level, detail_json", "detail_json 保留完整扣分明细，前端直接渲染"],
             ["appeals", "appeal_id, event_id, reason, note, status, resolution_note", "通过后事件扣分置 0"],
             ["interventions", "rider_id, method, note, follow_up_*", "7 天后自动比对分数变化"]],
            widths=[2.6, 8.0, 5.6], size=9)
    K.caption(doc, "表 3-2　核心数据表")
    K.para(doc, "接口共 20 个：骑手端 11 个（登录、事件批量、骑行批量、头盔打卡与查询、分数、事件列表、申诉提交与查询、健康检查等），"
                "站长端 9 个（总览、画像、申诉列表与复核、干预记录与列表、头盔聚合统计、分数重算、审计日志）。完整清单见附录 8.3。")

    K.h(doc, "3.5　优先级与 MVP", 2)
    K.para(doc, "MVP 只做五件事：登录与站点归属、事件上传与后端复核、每日评分、骑手端状态页、站长端总览与画像。"
                "申诉与干预闭环紧随其后，因为它们是「不处罚」承诺的技术兑现。NFR、取证、保险分佣全部推迟——"
                "它们需要法务、供应链与保险公司参与，不是一次课程项目能验证的。")

    K.h(doc, "3.6　已实现原型与验证", 2)
    K.para(doc, "本次交付的是一个可运行原型，不是界面稿。验证方式与结果如下：")
    K.table(doc, ["验证项", "方法", "结果"],
            [["评分可解释", "打开任一骑手画像，展开四维与扣分明细", "每笔扣分对应到事件、时间、地点、置信度与复核说明"],
             ["数据不足不硬评", "查看 r_sun（仅 2 天有效骑行）", "返回「样本不足」，不进高风险名单"],
             ["申诉闭环", "站长端通过一条申诉", "事件 status→suppressed、deduction→0、original_deduction 保留 2 分、分数回滚"],
             ["驳回约束", "提交空理由驳回", "接口返回 400「驳回需要填写理由，骑手会看到这段话」"],
             ["干预闭环", "记录「已调班」并观察 7 天", "时间线显示 7 天效果：干预有效 / 暂无改善 / 建议升级"],
             ["站点隔离", "切换站点查询总览", "只返回本站骑手，跨站请求返回空集"],
             ["真机采集", "手机浏览器打开 /collect，注入定位与加速度", "候选 harsh_brake 上报后判 confirmed / medium / −2，说明「GPS 2 秒内降速 46.9km/h」"],
             ["自动化测试", "pytest backend/tests", "39 passed（复核 12、评分 14、接口 13）"],
             ["前端构建", "tsc --noEmit；next build", "0 类型错误；4 条路由静态产出"]],
            widths=[3.4, 6.2, 6.6], size=9)
    K.caption(doc, "表 3-3　验收项与实测结果")
    K.figure(doc, shot("collector.png"), "图 3-4　真机采集页：真实定位与加速度、端侧粗筛队列与静默上传日志", 8.0)
    K.para(doc, "示例站点 10 名骑手的分数分布为：50（高风险）；62、66（注意）；74、77（良好）；88、90、93（优秀）；"
                "83、83（样本不足），覆盖全部四档与样本不足分支。数据由 seed 脚本按固定随机种子生成，任何人重复执行都得到相同结果，"
                "便于课堂演示与回归对比。十位骑手覆盖两种典型画像：行为分尚可但疲劳拖分的「舍不得休息型」，"
                "以及行为分很高却因记录中断与事故趋势掉档的「夜班型」。")


def chapter4(doc):
    K.h(doc, "4　核心流程", 1, new_page=True)

    K.h(doc, "4.1　流程一：安全分日常闭环（已实现）", 2)
    K.para(doc, "实际实现的链路是七步：手机端采集 → 端侧粗筛候选事件 → 批量上传 → 后端清洗与类型复核（定置信度与扣分）→ "
                "写入事件表 → 当日重算四维分数与等级 → 骑手端与站长端读取同一份结果。"
                "每天 0 点或站长手动触发重算，避免事件与分数不同步。")
    K.table(doc, ["步骤", "责任方", "失败时的行为"],
            [["采集", "手机端", "无定位权限则只记录事件缺失，不阻塞骑行"],
             ["粗筛", "手机端", "阈值不满足不入队（如颠簸不产生急刹）"],
             ["上传", "手机端", "失败留在本机队列，下个周期重试；事件 ID 幂等，重复上传只计 duplicated"],
             ["清洗复核", "后端", "定位误差 > 30 m 或速度 > 120 km/h 直接丢弃，不入库"],
             ["评分", "后端", "同日重算幂等，只更新同一行 daily_scores"],
             ["展示", "两端", "无分数时返回四维空壳（total=null），前端显示「样本不足」而非 0 分"]],
            widths=[2.4, 2.6, 11.2], size=9.5)
    K.caption(doc, "表 4-1　流程一的七个环节与失败降级")

    K.h(doc, "4.2　流程二：取证理赔（设计态）", 2)
    K.para(doc, "设计目标是把小额事故的结案时间从 7–15 天压缩到 24–48 小时：一键固证（60 秒内采齐四要素）→ 自动生成证据包 → "
                "保险公司在线核验 → 免现场查勘直接定损。本流程未进入本次原型，仅保留接口与数据结构设计。")

    K.h(doc, "4.3　流程三：装备流转（设计态）", 2)
    K.para(doc, "头盔与装备按 NFR 权益流转：领取 → 使用 → 检修 → 归还或折旧核销。状态机包含五个正常态与两个异常态（丢失、损坏），"
                "异常态需要人工介入。该流程同样只做设计。")

    K.h(doc, "4.4　异常处理原则", 2)
    for t in ["数据不足时宁可不评：宁可显示「样本不足」，也不给一个看起来精确的假分数；",
              "误判优先于漏判处理：低置信度一律只提示不扣分，把「错怪骑手」的成本降到零；",
              "申诉先于干预：申诉未结案的事件不影响干预记录，也不在画像里作为主要风险强调；",
              "算法可解释优先于算法先进：规则可读、参数可查、结论可展开，比黑箱模型更容易被站长与骑手接受。"]:
        K.bullet(doc, t, size=11.5)


def chapter5(doc):
    K.h(doc, "5　运营体系", 1, new_page=True)
    K.h(doc, "5.1　冷启动四周", 2)
    K.table(doc, ["周次", "目标", "关键动作"],
            [["第 1 周", "跑通数据", "选 1 个站点、30 名骑手，装应用、发手册、现场答疑"],
             ["第 2 周", "建立信任", "公开评分规则，站长与骑手一起看第一批画像，收集误判反馈"],
             ["第 3 周", "形成动作", "站长按高风险名单约谈 3–5 人，记录干预，观察 7 天变化"],
             ["第 4 周", "复盘迭代", "对比 30 天事件率与申诉率，调整阈值与文案"]],
            widths=[2.6, 3.6, 10.0], size=9.5)
    K.caption(doc, "表 5-1　四周冷启动节奏")
    K.h(doc, "5.2　站长日常动作", 2)
    K.para(doc, "站长每周只需要做三件事：看总览确认高风险名单变化、对新增高风险骑手约谈并记录、处理申诉。"
                "系统把「该找谁」直接给到名单里，把「谈什么」给到画像页的系统建议，把「谈完有没有用」交给 7 天效果观察。")
    K.h(doc, "5.3　骑手侧的关怀与申诉文化", 2)
    K.para(doc, "骑手端所有文案都避免指责性表达：不说「你违规了」，而说「这条事件被判为急刹，如果你认为误判可以申诉」；"
                "分数不使用「扣分警告」等字眼，而使用「安全状态」。运营上把申诉率当作健康指标而不是麻烦指标："
                "申诉率高说明规则与骑手认知有偏差，恰恰是需要修的地方。")


def chapter6(doc):
    K.h(doc, "6　商业模式", 1, new_page=True)
    K.h(doc, "6.1　精益画布要点", 2)
    K.table(doc, ["要素", "内容"],
            [["客户细分", "外卖/快递站点（首要）、保险公司、装备厂商、地方监管部门"],
             ["价值主张", "站点：把事后通报变成事前预警；保险：连续行为数据带来的定价能力；骑手：可解释的安全状态与权益"],
             ["收入来源", "站点 SaaS、保险分佣、装备租赁、培训服务、政府项目"],
             ["核心资源", "评分引擎与规则库、站点关系、连续行为数据"],
             ["关键风险", "被当成罚款工具、数据隐私、单站规模不足"]],
            widths=[3.0, 13.0], size=9.5)
    K.caption(doc, "表 6-1　精益画布摘要")
    K.h(doc, "6.2　单站单元经济", 2)
    K.para(doc, "按 100 名骑手/站的假设测算：站点 SaaS 收入按 5 元/人/月计 500 元，保险分佣 42%、装备租赁 18%、培训 10%、政府 8% 的结构下，"
                "单站月收入约 2333 元、成本约 830 元、毛利约 1503 元、毛利率约 64%。模型的意义不在精度，而在于说明"
                "「单站可自负盈亏」这件事成立，扩张才不需要持续融资。")
    K.table(doc, ["项目", "金额（元/月）", "说明"],
            [["站点 SaaS", "500", "5 元/人/月 × 100 人"],
             ["保险分佣", "980", "占收入 42%"],
             ["装备租赁", "420", "占收入 18%"],
             ["培训与政府", "433", "合计占收入 18%"],
             ["成本合计", "830", "服务器、地推、客服分摊"],
             ["毛利 / 毛利率", "1503 / 64%", "单站模型"]],
            widths=[3.4, 3.4, 9.2], size=9.5)
    K.caption(doc, "表 6-2　单站单元经济测算（示例假设，非实测）")
    K.h(doc, "6.3　本次作业的定位说明", 2)
    K.para(doc, "课程作业阶段，系统对骑手与站点**完全免费**：不设付费套餐、不做试用倒计时、不做数据变现。"
                "这一取舍是刻意的——如果一开始就收费，讨论会从「有没有用」滑向「值不值」，而这次要验证的恰恰是前者。")


def chapter7(doc):
    K.h(doc, "7　落地路径", 1, new_page=True)
    K.h(doc, "7.1　分阶段路线", 2)
    K.table(doc, ["阶段", "时间", "目标", "交付"],
            [["M1–M3", "第 1–3 月", "单站跑通", "评分引擎、骑手端、站长端、申诉闭环"],
             ["M4–M6", "第 4–6 月", "干预有效性验证", "干预记录与 7 天效果、阈值调优、3 站试点"],
             ["M7–M9", "第 7–9 月", "权益与取证", "NFR 权益、一键取证、保险对接"],
             ["M10–M12", "第 10–12 月", "规模化", "10 站复制、数据合规审计、区域运营"]],
            widths=[2.4, 3.0, 4.2, 6.4], size=9.5)
    K.caption(doc, "表 7-1　四阶段路线")
    K.h(doc, "7.2　预算", 2)
    K.para(doc, "首年预算约 480 万元：研发 180 万（后端与算法 4 人、前端 2 人）、装备 60 万（首批头盔与记录仪）、"
                "市场 60 万（站点地推与试点补贴）、运营 50 万，其余为合规、保险与机动。")
    K.h(doc, "7.3　首站落地检查清单", 2)
    for t in ["服务可访问：本机 `/docs` 与手机 4G 都能打开；",
              "数据可用：seed 后站长端能看到 3 名以上骑手、至少一人在高风险档；",
              "闭环可演示：现场走通「记录干预 → 7 天效果」与「申诉 → 通过 → 分数回滚」；",
              "演示环境稳定：笔记本插电、关闭休眠、一条隧道只映射 8000 端口；",
              "兜底方案就绪：手机端可导出 data.json，站长端有纯静态页面备用。"]:
        K.bullet(doc, t, size=11.5)

    K.h(doc, "7.4　实现与设计的差距", 2)
    K.para(doc, "课程项目与真实产品之间的差距必须写清楚，否则前面的设计会被误读为已完成。")
    K.table(doc, ["设计内容", "实现状态", "差距与后续路径"],
            [["安全分引擎", "已实现", "规则完整；阈值需真实数据调参（当前为文献与执法容差推导）"],
             ["站长驾驶舱", "已实现", "缺 PDF 服务端导出（现为浏览器打印）与多站点聚合"],
             ["骑手端", "已实现（Web/PWA）", "无原生 APK：前台服务保活、静默通知、屏幕交互事件需原生能力"],
             ["申诉与审计", "已实现", "无鉴权体系：token 为演示值，上生产需 JWT + RBAC"],
             ["NFR 权益", "未实现", "需供应链与合规设计，先做权益目录与核销流程"],
             ["一键取证", "未实现", "需端侧加密与第三方存证，验证指标为固证成功率与理赔时效"],
             ["保险分佣", "未实现", "需与保险公司共同定义数据接口与定价因子"],
             ["OSM 路网", "部分实现", "仅预置 4 条演示路段，缺 Overpass 拉取脚本；标签覆盖率不足会导致漏判"]],
            widths=[3.2, 3.0, 10.0], size=9)
    K.caption(doc, "表 7-2　设计态与实现态的对照")
    K.para(doc, "工程层面的已知局限还包括：城区定位精度常在 10–30 m，而车道宽度只有 2–3 m，因此车道级判断只在定位误差小于 15 m 且路网有标注时才扣分；"
                "端侧粗筛会漏事件，后端复核只能提高精度、补不回召回；SQLite 适合单机演示，生产环境应换 PostgreSQL + PostGIS。")


def chapter8(doc):
    K.h(doc, "8　附录", 1, new_page=True)
    K.h(doc, "8.1　评分参数表", 2)
    K.table(doc, ["事件", "判据", "置信度", "扣分"],
            [["急刹", "纵向加速度峰值 > 3.3 m/s² 且持续 ≥ 0.4 s，并且 2 秒内 GPS 降速 ≥ 5 km/h", "medium", "−2"],
             ["超速", "最近 5 个有效点中 ≥ 4 点 > 25 km/h，窗口跨度 ≥ 3 s（25–28 为容差区）", "low / medium / high", "0 / −2 / −3"],
             ["机动车道", "OSM 标注 cycleway=lane 或 bicycle=designated，连续 ≥ 5 点 ≥ 5 s，速度 > 10 km/h，定位误差 < 15 m", "high", "−1"],
             ["人行道", "OSM 标注 footway / pedestrian，速度 > 8 km/h 持续 5 s，非推行（< 6 km/h 豁免）", "medium", "−1（单日上限 2）"],
             ["玩手机", "速度 > 10 km/h + 陀螺仪方差突增 + 屏幕交互 > 3 s", "medium", "−2"],
             ["疑似逆行", "航向与近 10 秒稳定航向夹角 > 120°，速度 > 8 km/h 持续 5 s", "low", "0（只提示）"],
             ["疑似闯红灯", "本版本不做自动判定（缺信号灯相位）", "—", "0"],
             ["头盔佩戴", "只做自查打卡，不做视觉识别", "—", "0"]],
            widths=[2.4, 8.6, 3.0, 2.2], size=9)
    K.caption(doc, "表 8-1　事件判据与扣分（法律锚点：GB 17761—2024 最高设计车速 25 km/h）")

    K.h(doc, "8.2　指标口径", 2)
    for t in ["有效骑行天数：trips 表中 `COUNT(DISTINCT date(start_ts))`，不足 3 天或不足 5 次判「样本不足」；",
              "事件统计日：与评分日期一致（评分表的 score_date），而不是自然日，避免跨零点后数据看起来消失；",
              "分数回滚：申诉通过时把事件 deduction 置 0、status 置 suppressed，并按当日重算，original_deduction 保留；",
              "干预效果：比较干预前最近一次评分与 7 天后最近一次评分，差值 ≥ +5 为「干预有效」，≤ −5 为「建议升级干预」，其间为「暂无改善」。"]:
        K.bullet(doc, t, size=11.5)

    K.h(doc, "8.3　接口清单", 2)
    K.table(doc, ["分组", "接口", "说明"],
            [["骑手端", "POST /api/login", "手机号 + 验证码 + 站点，返回 rider_id"],
             ["骑手端", "POST /api/events/batch", "候选事件批量上传（幂等，事件 ID 去重）"],
             ["骑手端", "POST /api/trips/batch", "骑行记录批量上传"],
             ["骑手端", "POST /api/helmet-check ｜ GET /api/helmet/{id}", "头盔自查打卡与连续天数（不存照片）"],
             ["骑手端", "GET /api/score/{id}", "总分、四维构成、等级、数据日期、事件与提示数"],
             ["骑手端", "GET /api/events/{id}?date=", "事件列表（不传日期回落到最近评分日）"],
             ["骑手端", "POST /api/appeal ｜ GET /api/appeal/{id}", "提交申诉与查看状态"],
             ["站长端", "GET /api/station/overview?station=", "等级分布、高风险名单、14 天趋势"],
             ["站长端", "GET /api/station/rider/{id}", "画像：四维、事件、历史、干预、系统建议"],
             ["站长端", "GET /api/station/appeals ｜ POST /api/appeal/{id}/resolve", "申诉列表与复核（通过回滚 / 驳回须写理由）"],
             ["站长端", "POST /api/intervention ｜ GET /api/station/interventions", "记录干预与 7 天效果"],
             ["站长端", "GET /api/station/helmet-stats ｜ POST /api/score/recompute/{id}", "头盔聚合统计（不含个人）与手动重算"],
             ["公共", "GET /api/health ｜ GET /api/audit", "健康检查与审计日志"]],
            widths=[2.2, 7.6, 6.4], size=9)
    K.caption(doc, "表 8-2　接口清单（共 20 个）")

    K.h(doc, "8.4　运行与部署", 2)
    K.para(doc, "本地三步：`pip install -r backend/requirements.txt` → `python -m backend.seed` → `npm run backend` 与 `npm run dev`；"
                "演示账号 13800000000 / 1234。对外演示时用 `cloudflared tunnel --url http://localhost:8000` 生成临时 HTTPS 地址，"
                "解决校园网 AP 隔离与热点不稳定问题。故障排查：请求超时多为隧道断开，502 多因后端未启动，图表空白多为前端写死了 localhost。")


def references(doc):
    K.h(doc, "参考文献", 1, new_page=True)
    refs = [
        "Holmström B, Milgrom P. Multitask Principal-Agent Analyses: Incentive Contracts, Asset Ownership, and Job Design[J]. Journal of Law, Economics, & Organization, 1991, 7: 24-52.",
        "国家市场监督管理总局, 国家标准化管理委员会. GB 17761—2024 电动自行车安全技术规范[S]. 北京: 中国标准出版社, 2024.",
        "公安部交通管理局. 2023 年道路交通事故统计年报[R]. 北京, 2024.",
        "国家邮政局. 2024 年快递市场监管报告[R]. 北京, 2024.",
        "OpenStreetMap Contributors. OpenStreetMap 数据与 Overpass API[EB/OL]. https://www.openstreetmap.org, 2026.",
        "FastAPI. FastAPI 官方文档[EB/OL]. https://fastapi.tiangolo.com, 2026.",
        "Next.js. Next.js App Router 文档[EB/OL]. https://nextjs.org/docs, 2026.",
    ]
    for i, r in enumerate(refs, 1):
        K.para(doc, f"[{i}] {r}", size=10.5, indent=False, after=6)

    K.para(doc, "　", indent=False)
    K.h(doc, "附：分工说明", 2)
    K.para(doc, "本报告与配套代码、PPT、演示视频由第六组共同完成：需求与产品定位由全员讨论确定；"
                "评分规则与事件判据由小组共同推导；后端与算法实现、前端界面与演示物料由组内分工承担。"
                "报告中的实测数据来自仓库 `rider-safety` 的 seed 脚本与测试用例，可复现。", size=11.5)


def build(path, pagemap=None):
    doc = K.new_doc(margin_cm=(2.6, 2.6, 2.6, 2.6))
    K.setup_heading_styles(doc)
    K.header_footer(doc, f"{SUB} · 安骑链 SafeRide", "— ")
    cover(doc)
    abstract(doc)
    toc(doc, pagemap)
    for fn in (chapter1, chapter2, chapter3, chapter4, chapter5, chapter6, chapter7, chapter8, references):
        fn(doc)
    doc.save(path)


def norm(t: str) -> str:
    return t.replace("　", " ").replace(" ", "").strip()


def measure_pages(pdf_path):
    """从一版 PDF 里读回每个标题所在页码。"""
    import pymupdf

    doc = pymupdf.open(pdf_path)
    wanted = {norm(text): text for _, text in TOC_ENTRIES}
    found: dict[str, int] = {}
    for i in range(doc.page_count):
        for line in doc[i].get_text().splitlines():
            key = norm(line)
            if key in wanted and wanted[key] not in found:
                found[wanted[key]] = i + 1
    doc.close()
    return found


def main():
    import subprocess
    import tempfile

    from presentation.export_docx_pdf import docx_to_pdf

    # 第一遍：目录页码留空，只为拿到分页
    build(OUT, pagemap=None)
    tmp_pdf = os.path.join(tempfile.gettempdir(), "report_pass1.pdf")
    docx_to_pdf(OUT, tmp_pdf)
    pages = measure_pages(tmp_pdf)
    missing = [t for _, t in TOC_ENTRIES if t not in pages]
    if missing:
        print("警告：这些标题没定位到页码 →", missing)

    # 第二遍：写入真实页码
    build(OUT, pagemap=pages)
    print("已生成：", OUT, "｜目录条目", len(pages), "/", len(TOC_ENTRIES))


if __name__ == "__main__":
    main()
