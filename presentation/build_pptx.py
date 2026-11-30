# -*- coding: utf-8 -*-
"""把 presentation/slides.py 的 22 页内容渲染成一份可用的 pptx。

设计语言与落地页一致：深青底 + 暖纸卡片 + 细线，标题 30pt，正文 12–14pt，
每页最多三种强调色（好/注意/风险）。真实截图放在第 17 页，作为"这不是概念稿"的证据。
"""

from __future__ import annotations

import os
from typing import Iterable, Sequence

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from .slides import SLIDES, BRAND, MEMBERS, TOTAL

# ---------------- 基础样式 ----------------
INK = RGBColor(0x12, 0x28, 0x2C)      # 深青底
INK_SOFT = RGBColor(0x1F, 0x3A, 0x3F)  # 卡片底色（深）
PAPER = RGBColor(0xF3, 0xF2, 0xED)     # 暖纸
PAPER_DIM = RGBColor(0xE7, 0xE6, 0xDF)
GREY = RGBColor(0x8C, 0x9A, 0x99)
ACCENT = RGBColor(0x55, 0x7B, 0x79)
GOOD = RGBColor(0x4F, 0x8F, 0x6B)
WARN = RGBColor(0xC9, 0x8A, 0x2E)
DANGER = RGBColor(0xB6, 0x48, 0x3F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x20, 0x29, 0x29)

FONT = "微软雅黑"
FONT_NUM = "Consolas"

W, H = 13.333, 7.5
MARGIN = 0.78
CONTENT_W = W - MARGIN * 2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHOTS = os.path.join(ROOT, "docs", "screenshots")


def _rgb(hex_or_rgb):
    return hex_or_rgb if isinstance(hex_or_rgb, RGBColor) else RGBColor.from_string(hex_or_rgb)


# ---------------- 形状工具 ----------------
def rect(slide, x, y, w, h, fill, radius=0.04, line=None, line_w=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = _rgb(fill)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = _rgb(line)
        shp.line.width = Pt(line_w)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except (IndexError, ValueError):
            pass
    shp.text_frame.word_wrap = True
    return shp


def label(slide, x, y, w, h, s, size=12, color=BLACK, bold=False, font=FONT,
          align=PP_ALIGN.LEFT, spacing=1.25, anchor=MSO_ANCHOR.TOP, italic=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(s, (list, tuple)):
        s = " · ".join(str(x) for x in s)
    s = str(s)
    lines = s.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        run = p.add_run()
        run.text = line
        f = run.font
        f.name = font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.color.rgb = _rgb(color)
    return box


def chip(slide, x, y, w, h, s, fill, color=PAPER, size=10.5, bold=True, radius=0.5):
    shp = rect(slide, x, y, w, h, fill, radius=radius)
    tf = shp.text_frame
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = s
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = _rgb(color)
    return shp


def line(slide, x1, y1, x2, y2, color=ACCENT, width=1.0, dash=None):
    from pptx.enum.shapes import MSO_CONNECTOR

    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = _rgb(color)
    conn.line.width = Pt(width)
    if dash:
        from pptx.enum.dml import MSO_LINE_DASH_STYLE

        conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return conn


def picture(slide, path, x, y, w=None, h=None, border=True):
    if not os.path.exists(path):
        return None
    kw = {}
    if w is not None:
        kw["width"] = Inches(w)
    if h is not None:
        kw["height"] = Inches(h)
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    if border:
        pic.line.color.rgb = RGBColor(0x2C, 0x4A, 0x4F)
        pic.line.width = Pt(1)
    return pic


# ---------------- 页面骨架 ----------------
class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.slides: list = []

    def new(self, dark=True):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        bg = rect(s, 0, 0, W, H, INK if dark else PAPER, radius=0, shape=MSO_SHAPE.RECTANGLE)
        bg.line.fill.background()
        self.slides.append(s)
        return s

    def header(self, s, data, kicker_color=ACCENT):
        label(s, MARGIN, 0.52, CONTENT_W, 0.3, data["kicker"], size=10.5, color=kicker_color, bold=True)
        label(s, MARGIN, 0.86, CONTENT_W, 0.95, data["title"], size=29, color=PAPER, bold=True, spacing=1.15)
        if data.get("sub"):
            label(s, MARGIN, 1.74, CONTENT_W, 0.42, data["sub"], size=13, color=GREY, spacing=1.3)

    def footer(self, s, data):
        y = 6.98
        line(s, MARGIN, y - 0.12, W - MARGIN, y - 0.12, RGBColor(0x2C, 0x4A, 0x4F), 0.75)
        label(s, MARGIN, y, 10.4, 0.26, data.get("foot") or f"{BRAND} · 互联网思维与实践", size=8.5, color=GREY)
        label(s, W - MARGIN - 1.6, y, 1.6, 0.28, f"{data['n']:02d} / {TOTAL}", size=9.5, color=GREY, align=PP_ALIGN.RIGHT)


# ---------------- 各版式 ----------------
def render_cover(deck: Deck, d):
    s = deck.new()
    # 左上角品牌
    chip(s, MARGIN, 0.62, 1.55, 0.36, "安骑链 SafeRide", INK_SOFT, PAPER, 10.5)
    label(s, MARGIN, 1.55, 8.6, 0.4, d["tag"], size=13, color=ACCENT, bold=True)
    label(s, MARGIN, 2.0, 10.6, 1.9, d["title"], size=44, color=PAPER, bold=True, spacing=1.18)
    line(s, MARGIN, 4.1, MARGIN + 2.2, 4.1, ACCENT, 2.4)
    label(s, MARGIN, 4.36, 9.6, 0.9, d["sub"], size=14.5, color=GREY, spacing=1.45)
    label(s, MARGIN, 5.72, 10.6, 0.34, d["meta"], size=11.5, color=RGBColor(0x9F, 0xB3, 0xB1))
    label(s, MARGIN, 6.28, 10.6, 0.34, "小组成员：" + "、".join(MEMBERS), size=11.5, color=RGBColor(0x9F, 0xB3, 0xB1))
    # 右侧装饰：三层安全分刻度
    for i, (v, c) in enumerate([(88, GOOD), (66, WARN), (50, DANGER)]):
        x = W - MARGIN - 2.5
        y = 1.9 + i * 1.25
        rect(s, x, y, 2.5, 0.92, INK_SOFT, radius=0.12)
        label(s, x + 0.28, y + 0.14, 1.0, 0.5, str(v), size=22, color=c, bold=True, font=FONT_NUM)
        label(s, x + 1.28, y + 0.2, 1.0, 0.3, ["优秀", "注意", "高风险"][i], size=10.5, color=GREY)
        rect(s, x + 0.28, y + 0.66, 1.96, 0.09, RGBColor(0x2C, 0x4A, 0x4F), radius=0.5)
        rect(s, x + 0.28, y + 0.66, max(0.12, 1.94 * v / 100), 0.09, c, radius=0.5)


def render_points(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    pts = d["points"][:4]
    n = len(pts)
    gap = 0.28
    cw = (CONTENT_W - gap * (n - 1)) / n
    y = 2.42
    for i, p in enumerate(pts):
        x = MARGIN + i * (cw + gap)
        rect(s, x, y, cw, 2.0, INK_SOFT, radius=0.08)
        label(s, x + 0.32, y + 0.3, cw - 0.6, 0.72, p["big"], size=34, color=PAPER, bold=True, font=FONT_NUM)
        label(s, x + 0.32, y + 1.06, cw - 0.6, 0.32, p["label"], size=12.5, color=ACCENT, bold=True)
        label(s, x + 0.32, y + 1.42, cw - 0.6, 0.5, p.get("note", ""), size=10.5, color=GREY, spacing=1.3)
    items = d.get("items") or []
    if items:
        y2 = 4.72
        iw = (CONTENT_W - gap * 2) / 3
        for i, it in enumerate(items[:3]):
            x = MARGIN + i * (iw + gap)
            rect(s, x, y2, iw, 1.55, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
            label(s, x + 0.28, y2 + 0.24, iw - 0.56, 0.3, it["t"], size=12.5, color=BLACK, bold=True)
            label(s, x + 0.28, y2 + 0.64, iw - 0.56, 0.78, it["d"], size=10.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.35)


def render_theory(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    flow = d["flow"]
    n = len(flow)
    gap = 0.24
    cw = (CONTENT_W - gap * (n - 1)) / n
    y = 2.5
    for i, f in enumerate(flow):
        x = MARGIN + i * (cw + gap)
        hot = i in (1, 2)
        rect(s, x, y, cw, 1.5, INK_SOFT if not hot else RGBColor(0x3A, 0x2A, 0x24), radius=0.09,
             line=None if not hot else WARN, line_w=1.2)
        label(s, x + 0.26, y + 0.22, cw - 0.5, 0.3, f["t"], size=12, color=PAPER if not hot else WARN, bold=True)
        label(s, x + 0.26, y + 0.62, cw - 0.5, 0.7, f["d"], size=10, color=GREY, spacing=1.3)
        if i < n - 1:
            label(s, x + cw - 0.02, y + 0.52, gap + 0.1, 0.3, "→", size=13, color=ACCENT, align=PP_ALIGN.CENTER)
    # 引文块
    qy = 4.42
    rect(s, MARGIN, qy, CONTENT_W, 1.55, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
    rect(s, MARGIN, qy, 0.06, 1.55, ACCENT, radius=0.5)
    label(s, MARGIN + 0.42, qy + 0.26, CONTENT_W - 0.9, 0.9, d["quote"], size=14.5, color=BLACK, bold=True, spacing=1.4)
    label(s, MARGIN + 0.42, qy + 1.14, CONTENT_W - 0.9, 0.3, d["quote_from"], size=10, color=GREY)


def render_pillars(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    items = d["items"][:4]
    gap = 0.26
    per_row = 3 if len(items) == 3 else 2
    cw = (CONTENT_W - gap * (per_row - 1)) / per_row
    ch = 1.72 if per_row == 2 else 2.3
    for i, it in enumerate(items):
        x = MARGIN + (i % per_row) * (cw + gap)
        y = 2.42 + (i // per_row) * (ch + 0.24)
        done = "已实现" in (it.get("status") or "")
        rect(s, x, y, cw, ch, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
        rect(s, x, y, 0.06, ch, GOOD if done else RGBColor(0xC9, 0xC7, 0xBE), radius=0.5)
        label(s, x + 0.34, y + 0.2, 0.6, 0.34, f"{i + 1}", size=15, color=ACCENT, bold=True, font=FONT_NUM)
        label(s, x + 0.86, y + 0.18, cw - 1.2, 0.34, it["t"], size=13.5, color=BLACK, bold=True)
        body = it.get("d") or it.get("desc") or ""
        label(s, x + 0.34, y + 0.66, cw - 0.7, 0.62, body, size=10.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.34)
        if it.get("status"):
            chip(s, x + 0.34, y + ch - 0.44, 1.5, 0.28, it["status"], GOOD if done else PAPER_DIM,
                 PAPER if done else RGBColor(0x6B, 0x76, 0x74), 9)


def render_roles(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    items = d["items"][:4]
    gap = 0.22
    cw = (CONTENT_W - gap * (len(items) - 1)) / len(items)
    y = 2.44
    for i, it in enumerate(items):
        x = MARGIN + i * (cw + gap)
        rect(s, x, y, cw, 3.9, INK_SOFT, radius=0.07)
        label(s, x + 0.26, y + 0.24, cw - 0.5, 0.32, it["t"], size=13.5, color=PAPER, bold=True)
        label(s, x + 0.26, y + 0.62, cw - 0.5, 0.28, it.get("role", ""), size=10, color=ACCENT, bold=True)
        label(s, x + 0.26, y + 1.06, cw - 0.5, 0.24, "痛点", size=9.5, color=GREY, bold=True)
        label(s, x + 0.26, y + 1.3, cw - 0.5, 0.9, it.get("need", ""), size=10, color=RGBColor(0xC9, 0xD6, 0xD3), spacing=1.32)
        label(s, x + 0.26, y + 2.34, cw - 0.5, 0.24, "我们提供", size=9.5, color=GOOD, bold=True)
        label(s, x + 0.26, y + 2.58, cw - 0.5, 1.1, it.get("give", ""), size=10, color=PAPER, spacing=1.32)


def render_layers(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    items = d["items"][:5]
    n = len(items)
    bh = 0.62
    gap = 0.14
    top = 2.5
    for i, it in enumerate(items):
        y = top + i * (bh + gap)
        bw = CONTENT_W - (3.05 if d.get("marks") else 0)
        rect(s, MARGIN, y, bw, bh, INK_SOFT if i else RGBColor(0x2C, 0x4A, 0x4F), radius=0.06)
        label(s, MARGIN + 0.28, y + 0.16, 1.5, 0.3, it["t"], size=12, color=PAPER, bold=True)
        label(s, MARGIN + 1.9, y + 0.18, bw - 2.2, 0.3, it["d"], size=10.5, color=GREY)
    # 右侧标记
    if d.get("marks"):
        for i, m in enumerate(d["marks"][:5]):
            y = top + i * (bh + gap)
            box = rect(s, W - MARGIN - 2.85, y + 0.06, 2.85, bh - 0.12, RGBColor(0x22, 0x3C, 0x40), radius=0.16,
                       line=RGBColor(0x35, 0x53, 0x58), line_w=0.75)
            tf = box.text_frame
            tf.margin_left = Inches(0.14)
            tf.margin_right = Inches(0.1)
            tf.margin_top = 0
            tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            pgh = tf.paragraphs[0]
            pgh.line_spacing = 1.15
            run = pgh.add_run()
            run.text = m
            run.font.name = FONT
            run.font.size = Pt(8.5)
            run.font.color.rgb = RGBColor(0xB9, 0xCC, 0xC8)


def render_quad(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    items = d["items"][:4]
    # 中心
    cw, ch = 2.5, 1.15
    cx = (W - cw) / 2
    cy = 4.24
    rect(s, cx, cy, cw, ch, ACCENT, radius=0.1)
    label(s, cx, cy + 0.24, cw, 0.34, "安全分引擎", size=14, color=PAPER, bold=True, align=PP_ALIGN.CENTER)
    label(s, cx, cy + 0.62, cw, 0.3, "一个内核", size=10, color=RGBColor(0xD8, 0xE6, 0xE2), align=PP_ALIGN.CENTER)
    pos = [("tl", MARGIN, 2.42), ("tr", W - MARGIN - 3.4, 2.42), ("bl", MARGIN, 5.0), ("br", W - MARGIN - 3.4, 5.0)]
    for it, (key, x, y) in zip(items, pos):
        rect(s, x, y, 3.4, 1.28, RGBColor(0xF6, 0xF5, 0xF0), radius=0.08)
        label(s, x + 0.26, y + 0.18, 2.9, 0.3, it["t"], size=12, color=BLACK, bold=True)
        body = it.get("d") or it.get("desc") or ""
        label(s, x + 0.26, y + 0.54, 2.9, 0.62, body, size=9.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.3)
    # 连接线
    line(s, W / 2, 3.72, W / 2, cy, ACCENT, 1.2)
    line(s, W / 2, cy + ch, W / 2, 5.0, ACCENT, 1.2)


def render_score(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    dims = d["dims"]
    x = MARGIN
    y = 2.4
    for i, dm in enumerate(dims[:4]):
        yy = y + i * 1.06
        label(s, x, yy, 3.9, 0.3, dm["t"], size=12, color=PAPER, bold=True)
        label(s, x + 3.9, yy, 1.0, 0.3, f"{dm['w']}", size=13, color=ACCENT, bold=True, font=FONT_NUM, align=PP_ALIGN.RIGHT)
        rect(s, x, yy + 0.38, 4.9, 0.14, RGBColor(0x25, 0x41, 0x46), radius=0.5)
        wv = float(str(dm["w"]).strip() or 0)
        rect(s, x, yy + 0.38, 4.9 * wv / 40, 0.14, ACCENT if i else GOOD, radius=0.5)
        label(s, x, yy + 0.6, 5.2, 0.3, dm.get("d", "") + ("　·　" + dm["extra"] if dm.get("extra") else ""), size=9.5, color=GREY)
    # 右侧等级梯
    lx = MARGIN + 6.1
    label(s, lx, y - 0.3, 4.4, 0.28, "五档等级（数据不足不硬评）", size=11, color=GREY)
    for i, lv in enumerate(d["levels"][:5]):
        yy = y + 0.06 + i * 0.82
        rect(s, lx, yy, 4.4, 0.66, INK_SOFT, radius=0.07)
        rect(s, lx, yy, 0.07, 0.66, lv["c"] if isinstance(lv["c"], RGBColor) else RGBColor.from_string(str(lv["c"]).lstrip("#").upper()), radius=0.5)
        label(s, lx + 0.3, yy + 0.1, 1.8, 0.28, lv["r"], size=11.5, color=PAPER, bold=True)
        label(s, lx + 2.3, yy + 0.24, 1.9, 0.24, lv["t"], size=9.5, color=GREY, align=PP_ALIGN.RIGHT)


def render_rules(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    rules = d["rules"][:6]
    gap = 0.2
    cw = (CONTENT_W - gap) / 2
    ch = 1.24
    for i, r in enumerate(rules):
        x = MARGIN + (i % 2) * (cw + gap)
        y = 2.36 + (i // 2) * (ch + 0.18)
        rect(s, x, y, cw, ch, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
        label(s, x + 0.28, y + 0.18, cw - 0.6, 0.3, r["t"], size=11.5, color=BLACK, bold=True)
        label(s, x + 0.28, y + 0.55, cw - 0.6, 0.4, r["d"], size=9.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.28)
        if r.get("v"):
            label(s, x + 0.28, y + ch - 0.4, cw - 0.56, 0.28, r["v"], size=10, color=ACCENT, bold=True,
                  align=PP_ALIGN.RIGHT)


def render_detail(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    items = d.get("items") or []
    lines = d.get("lines") or []

    if d.get("points"):
        pts = d["points"][:3]
        yy = 2.36
        colw = CONTENT_W / 3
        for i, p in enumerate(pts):
            x = MARGIN + i * colw
            label(s, x, yy, colw - 0.4, 0.6, p["big"], size=28, color=PAPER, bold=True, font=FONT_NUM)
            label(s, x, yy + 0.62, colw - 0.4, 0.26, p["label"], size=10.5, color=ACCENT, bold=True)
            label(s, x, yy + 0.94, colw - 0.4, 0.44, p.get("note", ""), size=9, color=GREY, spacing=1.25)
            item = items[i] if i < len(items) else {"t": "", "d": ""}
            rect(s, x, yy + 1.5, colw - 0.34, 1.42, INK_SOFT, radius=0.08)
            label(s, x + 0.22, yy + 1.64, colw - 0.8, 0.28, item.get("t", ""), size=10.5, color=PAPER, bold=True)
            label(s, x + 0.22, yy + 1.96, colw - 0.8, 0.86, item.get("d") or item.get("desc") or "",
                  size=9, color=GREY, spacing=1.28)
        if lines:
            y2 = 5.42
            label(s, MARGIN, y2, CONTENT_W, 0.26, "边界与约束", size=10, color=ACCENT, bold=True)
            for i, ln in enumerate(lines[:3]):
                text = ln if isinstance(ln, str) else (ln.get("t") or "")
                label(s, MARGIN, y2 + 0.32 + i * 0.36, CONTENT_W, 0.3, "· " + text, size=9.5, color=GREY)
        return

    # 左：三条权利/机制；右：约束清单
    lw = CONTENT_W - 3.9
    if lines:
        label(s, MARGIN + lw + 0.5, 2.26, 3.4, 0.26, "关键约束", size=10, color=ACCENT, bold=True)
        for i, ln in enumerate(lines[:4]):
            text = ln if isinstance(ln, str) else (ln.get("t") or "")
            label(s, MARGIN + lw + 0.5, 2.6 + i * 0.52, 3.3, 0.46, "· " + text, size=9.5, color=GREY, spacing=1.25)
    for i, it in enumerate(items[:3]):
        y = 2.26 + i * 1.34
        rect(s, MARGIN, y, lw, 1.18, INK_SOFT, radius=0.07)
        rect(s, MARGIN, y, 0.06, 1.18, ACCENT, radius=0.5)
        label(s, MARGIN + 0.34, y + 0.2, lw - 0.7, 0.3, it["t"], size=12.5, color=PAPER, bold=True)
        label(s, MARGIN + 0.34, y + 0.6, lw - 0.7, 0.5, it.get("d") or it.get("desc") or "",
              size=9.5, color=RGBColor(0xC9, 0xD6, 0xD3), spacing=1.3)


def render_cockpit(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    views = d["views"][:6]
    gap = 0.22
    per_row = 3 if len(views) >= 5 else 2
    cw = (CONTENT_W - gap * (per_row - 1)) / per_row
    ch = 1.72 if per_row == 3 else 2.1
    for i, v in enumerate(views):
        x = MARGIN + (i % per_row) * (cw + gap)
        y = 2.4 + (i // per_row) * (ch + 0.22)
        rect(s, x, y, cw, ch, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
        label(s, x + 0.28, y + 0.2, cw - 0.6, 0.3, v["t"], size=12.5, color=BLACK, bold=True)
        label(s, x + 0.28, y + 0.62, cw - 0.6, 0.9, v["d"], size=10, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.32)


def render_flow(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    chain = d["chain"][:12]
    n = len(chain)
    cols = 6
    w = (CONTENT_W - 0.18 * (cols - 1)) / cols
    hgt = 1.15
    for i, node in enumerate(chain):
        row = i // cols
        col = i % cols
        x = MARGIN + col * (w + 0.18)
        y = 2.62 + row * (hgt + 0.5)
        text = node if isinstance(node, str) else node.get("t", "")
        rect(s, x, y, w, hgt, INK_SOFT, radius=0.08, line=RGBColor(0x2C, 0x4A, 0x4F), line_w=0.75)
        label(s, x + 0.16, y + 0.12, 0.5, 0.26, f"{i + 1:02d}", size=9, color=ACCENT, bold=True, font=FONT_NUM)
        label(s, x + 0.16, y + 0.4, w - 0.32, 0.66, text, size=10, color=PAPER, spacing=1.28)
        if col < cols - 1 and i != n - 1:
            label(s, x + w - 0.02, y + 0.42, 0.22, 0.26, "→", size=10, color=ACCENT)
    if n > 6:
        label(s, MARGIN, 2.62 + hgt + 0.14, CONTENT_W, 0.26, "↓ 骑行结束进入结算", size=9.5, color=GREY)


def render_compare(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    left, right = d["left"], d["right"]
    for i, side in enumerate((left, right)):
        x = MARGIN + i * (CONTENT_W / 2 + 0.12)
        w = CONTENT_W / 2 - 0.12
        y = 2.52
        dark = i == 1
        rect(s, x, y, w, 3.5, RGBColor(0xF6, 0xF5, 0xF0) if not dark else ACCENT, radius=0.08)
        label(s, x + 0.34, y + 0.26, w - 0.7, 0.3, side["t"], size=11.5,
              color=GREY if not dark else RGBColor(0xD8, 0xE6, 0xE2), bold=True)
        label(s, x + 0.34, y + 0.6, w - 0.7, 0.8, side.get("dur", ""), size=32,
              color=BLACK if not dark else PAPER, bold=True)
        for j, ln in enumerate((side.get("steps") or [])[:6]):
            label(s, x + 0.34, y + 1.5 + j * 0.32, w - 0.7, 0.3, "· " + str(ln), size=9.5,
                  color=RGBColor(0x4A, 0x56, 0x56) if not dark else RGBColor(0xE3, 0xEE, 0xEA))


def render_states(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    chain = d["chain"][:6]
    n = len(chain)
    w = (CONTENT_W - 0.16 * (n - 1)) / n
    for i, node in enumerate(chain):
        x = MARGIN + i * (w + 0.16)
        text = node if isinstance(node, str) else node.get("t", "")
        rect(s, x, 2.5, w, 1.0, INK_SOFT, radius=0.08, line=ACCENT if i == 1 else RGBColor(0x2C, 0x4A, 0x4F), line_w=1.0)
        label(s, x + 0.18, 2.62, w - 0.36, 0.72, text, size=10.5, color=PAPER, spacing=1.28)
        if i < n - 1:
            label(s, x + w - 0.04, 2.8, 0.2, 0.26, "→", size=10, color=ACCENT)
    if d.get("badges"):
        for i, b in enumerate(d["badges"][:4]):
            chip(s, MARGIN + i * 2.1, 3.78, 1.9, 0.34, b, INK_SOFT, PAPER, 9.5)
    items = d.get("items") or []
    for i, it in enumerate(items[:3]):
        x = MARGIN + i * (CONTENT_W / 3)
        label(s, x, 4.5, CONTENT_W / 3 - 0.3, 0.3, it["t"], size=11.5, color=ACCENT, bold=True)
        label(s, x, 4.86, CONTENT_W / 3 - 0.3, 1.0, it.get("d") or it.get("desc") or "", size=10,
              color=RGBColor(0xC9, 0xD6, 0xD3), spacing=1.32)


def render_product(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    lines = d["lines"][:3]
    gap = 0.26
    cw = (CONTENT_W - gap * 2) / 3
    for i, ln in enumerate(lines):
        x = MARGIN + i * (cw + gap)
        y = 2.44
        rect(s, x, y, cw, 3.4, RGBColor(0xF6, 0xF5, 0xF0), radius=0.08)
        label(s, x + 0.32, y + 0.24, cw - 0.64, 0.32, ln["t"], size=15, color=BLACK, bold=True)
        label(s, x + 0.32, y + 0.64, cw - 0.64, 0.28, ln.get("d") or ln.get("p", ""), size=10, color=ACCENT, bold=True)
        if ln.get("state"):
            chip(s, x + 0.32, y + 1.02, 1.05, 0.3, ln["state"], ACCENT if "已上线" in ln["state"] else PAPER_DIM,
                 PAPER if "已上线" in ln["state"] else RGBColor(0x6B, 0x76, 0x74), 9)
        for j, it in enumerate((ln.get("items") or [])[:4]):
            label(s, x + 0.36, y + 1.52 + j * 0.44, cw - 0.7, 0.34, "· " + str(it), size=10,
                  color=RGBColor(0x4A, 0x56, 0x56))


def render_verify(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    stats = d["stats"][:4]
    gap = 0.2
    cw = (CONTENT_W - gap * 3) / 4
    for i, st in enumerate(stats):
        x = MARGIN + i * (cw + gap)
        rect(s, x, 2.34, cw, 1.1, INK_SOFT, radius=0.07)
        label(s, x + 0.22, 2.44, cw - 0.44, 0.5, st["big"], size=24, color=PAPER, bold=True, font=FONT_NUM)
        label(s, x + 0.22, 2.94, cw - 0.44, 0.26, st["label"], size=9.5, color=ACCENT, bold=True)
        label(s, x + 0.22, 3.16, cw - 0.44, 0.24, st.get("note", ""), size=8.5, color=GREY)
    shots = d.get("shots") or []
    sy = 3.62
    sh = 2.92
    xs = [MARGIN, MARGIN + 1.72]
    caps = ["骑手端：四维构成与扣分明细", "站长端：画像与干预时间线"]
    for i, name in enumerate(shots[:2]):
        x = xs[i] if i < len(xs) else MARGIN + 3.6
        picture(s, os.path.join(SHOTS, name), x, sy, h=sh)
        label(s, x, sy + sh + 0.04, 1.75, 0.24, caps[i] if i < len(caps) else "", size=8.5, color=GREY)
    # 右侧证据清单
    ex = MARGIN + 3.62
    ew = W - MARGIN - ex
    label(s, ex, 3.62, ew, 0.28, "可当场复现的证据", size=11, color=ACCENT, bold=True)
    for i, e in enumerate((d.get("evidence") or [])[:4]):
        t = e if isinstance(e, str) else (e.get("t") or "")
        rect(s, ex, 4.0 + i * 0.66, ew, 0.56, INK_SOFT, radius=0.1)
        label(s, ex + 0.18, 4.08 + i * 0.66, ew - 0.36, 0.42, t, size=9.5,
              color=RGBColor(0xC9, 0xD6, 0xD3), spacing=1.25)


def render_ops(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    weeks = d["weeks"][:4]
    gap = 0.2
    cw = (CONTENT_W - gap * 3) / 4
    for i, wk in enumerate(weeks):
        x = MARGIN + i * (cw + gap)
        y = 2.4
        rect(s, x, y, cw, 2.4, RGBColor(0xF6, 0xF5, 0xF0), radius=0.08)
        label(s, x + 0.26, y + 0.2, cw - 0.5, 0.3, wk["t"] if isinstance(wk, dict) else str(wk), size=12, color=BLACK, bold=True)
        body = ""
        if isinstance(wk, dict):
            body = str(wk.get("d", ""))
            if wk.get("kpi"):
                body = body + " · KPI " + str(wk["kpi"])
        label(s, x + 0.26, y + 0.62, cw - 0.5, 1.6, body, size=9.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.32)
    fn = d.get("funnel") or []
    if fn:
        y = 5.1
        label(s, MARGIN, y - 0.32, 3.0, 0.26, "转化漏斗", size=10.5, color=ACCENT, bold=True)
        for i, st in enumerate(fn[:4]):
            w = 2.6 - i * 0.5
            x = MARGIN + i * 2.62
            rect(s, x, y, w, 1.0, INK_SOFT, radius=0.07)
            big = st.get("r") if isinstance(st, dict) else str(st)
            lab = (st.get("t", "") + " · " + st.get("v", "")) if isinstance(st, dict) else ""
            label(s, x + 0.2, y + 0.12, w - 0.4, 0.4, str(big), size=17, color=PAPER, bold=True, font=FONT_NUM)
            label(s, x + 0.2, y + 0.5, w - 0.4, 0.42, str(lab), size=8, color=GREY, spacing=1.2)


def render_biz(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    rev = d["revenue"][:5]
    label(s, MARGIN, 2.3, 6.2, 0.28, "收入结构（单站月）", size=10.5, color=ACCENT, bold=True)
    for i, r in enumerate(rev):
        y = 2.62 + i * 0.78
        pct = float(str(r.get("p", "0")).replace("%", "") or 0)
        label(s, MARGIN, y, 1.9, 0.28, r["t"], size=10.5, color=PAPER)
        label(s, MARGIN + 5.15, y, 0.8, 0.28, str(r.get("p", "")), size=10.5, color=ACCENT, bold=True,
              align=PP_ALIGN.RIGHT)
        rect(s, MARGIN, y + 0.32, 5.2, 0.16, RGBColor(0x25, 0x41, 0x46), radius=0.5)
        rect(s, MARGIN, y + 0.32, 5.2 * pct / 100, 0.16, ACCENT, radius=0.5)
        if r.get("d"):
            label(s, MARGIN, y + 0.5, 6.0, 0.24, r["d"], size=8.5, color=GREY)
    # 单元经济
    ux = MARGIN + 6.6
    uw = W - MARGIN - ux
    label(s, ux, 2.3, uw, 0.28, "单元经济", size=10.5, color=ACCENT, bold=True)
    rect(s, ux, 2.66, uw, 3.5, RGBColor(0xF6, 0xF5, 0xF0), radius=0.08)
    for i, kv in enumerate(d.get("unit") or []):
        y = 2.9 + i * 0.78
        label(s, ux + 0.3, y, uw - 0.6, 0.3, str(kv["v"]), size=9.5, color=RGBColor(0x4A, 0x56, 0x56))
        label(s, ux + 0.3, y + 0.26, uw - 0.6, 0.34, str(kv["k"]), size=16, color=BLACK, bold=True)


def render_flywheel(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    chain = d["chain"][:5]
    n = len(chain)
    gap = 0.22
    cw = (CONTENT_W - gap * (n - 1)) / n
    for i, node in enumerate(chain):
        x = MARGIN + i * (cw + gap)
        text = node if isinstance(node, str) else node.get("t", "")
        rect(s, x, 2.6, cw, 1.5, INK_SOFT, radius=0.09, line=ACCENT if i == 0 else RGBColor(0x2C, 0x4A, 0x4F), line_w=1.0)
        label(s, x + 0.2, 2.74, cw - 0.4, 1.2, text, size=10.5, color=PAPER, spacing=1.3)
        if i < n - 1:
            label(s, x + cw - 0.02, 3.1, gap + 0.08, 0.3, "→", size=11, color=ACCENT, align=PP_ALIGN.CENTER)
    walls = d.get("walls") or []
    for i, wl in enumerate(walls[:3]):
        x = MARGIN + i * (CONTENT_W / 3)
        rect(s, x, 4.66, CONTENT_W / 3 - 0.24, 1.5, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
        t = wl["t"] if isinstance(wl, dict) else str(wl)
        dsc = wl.get("d", "") if isinstance(wl, dict) else ""
        label(s, x + 0.26, 4.82, CONTENT_W / 3 - 0.76, 0.3, t, size=11.5, color=BLACK, bold=True)
        label(s, x + 0.26, 5.18, CONTENT_W / 3 - 0.76, 0.84, dsc, size=9.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.3)


def render_risk(deck: Deck, d):
    s = deck.new()
    deck.header(s, d)
    risks = d["risks"][:4]
    gap = 0.2
    cw = (CONTENT_W - gap) / 2
    for i, r in enumerate(risks):
        x = MARGIN + (i % 2) * (cw + gap)
        y = 2.42 + (i // 2) * 1.28
        rect(s, x, y, cw, 1.12, RGBColor(0xF6, 0xF5, 0xF0), radius=0.07)
        rect(s, x, y, 0.06, 1.12, WARN, radius=0.5)
        t = r["t"] if isinstance(r, dict) else str(r)
        dsc = r.get("d", "") if isinstance(r, dict) else ""
        label(s, x + 0.3, y + 0.16, cw - 0.6, 0.3, t, size=11.5, color=BLACK, bold=True)
        label(s, x + 0.3, y + 0.5, cw - 0.6, 0.32, dsc, size=9.5, color=RGBColor(0x4A, 0x56, 0x56), spacing=1.25)
        if isinstance(r, dict) and r.get("m"):
            label(s, x + 0.3, y + 0.82, cw - 0.6, 0.26, "对策：" + str(r["m"]), size=8.5, color=ACCENT)
    rl = d.get("redlines") or []
    if rl:
        label(s, MARGIN, 5.14, CONTENT_W, 0.28, "五条不可逾越的红线", size=10.5, color=DANGER, bold=True)
        for i, r in enumerate(rl[:5]):
            chip(s, MARGIN + i * 2.36, 5.5, 2.2, 0.4, r if isinstance(r, str) else r.get("t", ""),
                 RGBColor(0x35, 0x22, 0x20), RGBColor(0xE8, 0xC3, 0xBE), 9.5)


def render_closing(deck: Deck, d):
    s = deck.new()
    # 深底 + 大标语
    label(s, MARGIN, 1.5, CONTENT_W, 0.4, d["kicker"], size=11.5, color=ACCENT, bold=True)
    label(s, MARGIN, 1.95, CONTENT_W, 2.0, d["title"], size=38, color=PAPER, bold=True, spacing=1.2)
    line(s, MARGIN, 4.0, MARGIN + 2.2, 4.0, ACCENT, 2.4)
    items = d.get("items") or []
    for i, it in enumerate(items[:3]):
        x = MARGIN + i * (CONTENT_W / 3)
        t = it["t"] if isinstance(it, dict) else str(it)
        dsc = it.get("d", "") if isinstance(it, dict) else ""
        label(s, x, 4.3, CONTENT_W / 3 - 0.3, 0.3, t, size=12, color=PAPER, bold=True)
        label(s, x, 4.68, CONTENT_W / 3 - 0.3, 0.9, dsc, size=10, color=GREY, spacing=1.32)
    if d.get("thanks"):
        label(s, MARGIN, 5.86, CONTENT_W, 0.5, d["thanks"], size=17, color=RGBColor(0x9E, 0xC2, 0xBB), bold=True)
    label(s, MARGIN, 6.44, CONTENT_W, 0.3, "小组成员：" + "、".join(MEMBERS), size=10.5, color=GREY)


RENDERERS = {
    "cover": render_cover,
    "points": render_points,
    "theory": render_theory,
    "pillars": render_pillars,
    "roles": render_roles,
    "layers": render_layers,
    "quad": render_quad,
    "score": render_score,
    "fair": render_rules,
    "detail": render_detail,
    "cockpit": render_cockpit,
    "flow": render_flow,
    "compare": render_compare,
    "states": render_states,
    "product": render_product,
    "verify": render_verify,
    "ops": render_ops,
    "biz": render_biz,
    "flywheel": render_flywheel,
    "risk": render_risk,
    "closing": render_closing,
}


def build(path: str) -> str:
    deck = Deck()
    for data in SLIDES:
        fn = RENDERERS[data["type"]]
        fn(deck, data)
        if data["type"] not in ("cover", "closing"):
            deck.footer(deck.slides[-1], data)
    path = os.path.abspath(path)
    deck.prs.save(path)
    return path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(ROOT), "项目展示_安骑链SafeRide.pptx")
    print("已生成：", build(out))
    print("页数：", len(SLIDES))
