# -*- coding: utf-8 -*-
"""python-docx 小工具：中文学位论文 / 讲稿排版用的最小封装。"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HEI = "黑体"
SONG = "宋体"
KAI = "楷体"


ASCII_FONT = {HEI: "Arial", SONG: "Times New Roman", KAI: "Times New Roman"}


def _set_font(run, name=SONG, size=None, bold=None, color=None, ascii_name=None):
    run.font.name = ascii_name or ASCII_FONT.get(name, name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def new_doc(margin_cm=(2.6, 2.4, 2.6, 2.4), default_size=12):
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Cm(margin_cm[0])
    sec.right_margin = Cm(margin_cm[1])
    sec.bottom_margin = Cm(margin_cm[2])
    sec.left_margin = Cm(margin_cm[3])
    style = doc.styles["Normal"]
    style.font.name = ASCII_FONT[SONG]
    style.font.size = Pt(default_size)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    pf = style.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    return doc


def para(doc, text="", size=12, bold=False, font=SONG, align=None, indent=True,
         before=0, after=6, line=1.5, color=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if text:
        _set_font(p.add_run(text), font, size, bold, color)
    return p


def heading(doc, text, level=1, size=None, before=12, after=8, align=None, color=None):
    sizes = {1: 16, 2: 14, 3: 12.5, 4: 12}
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = 1.4
    pf.keep_with_next = True
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_font(p.add_run(text), HEI, size or sizes.get(level, 12), True, color)
    return p


def bullet(doc, text, size=12, level=0, bold_prefix=None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(24 + level * 18)
    pf.first_line_indent = Pt(-12)
    pf.line_spacing = 1.5
    pf.space_after = Pt(3)
    p.add_run("· " if level == 0 else "– ")
    if bold_prefix:
        _set_font(p.add_run(bold_prefix), HEI, size, True)
    _set_font(p.add_run(text), SONG, size)
    return p


def table(doc, header, rows, widths=None, size=10.5, align_center=True):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_font(p.add_run(str(h)), HEI, size, True)
        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "EDF2EF")
        hdr[i]._tc.get_or_add_tcPr().append(shade)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            if align_center:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _set_font(p.add_run(str(v)), SONG, size)
    if widths:
        t.autofit = False
        tblPr = t._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = OxmlElement("w:tblW")
            tblPr.append(tblW)
        tblW.set(qn("w:type"), "dxa")
        tblW.set(qn("w:w"), str(int(sum(Cm(w).twips for w in widths))))
        grid = t._tbl.find(qn("w:tblGrid"))
        for i, w in enumerate(widths):
            if grid is not None and i < len(grid):
                grid[i].set(qn("w:w"), str(int(Cm(w).twips)))
            for r in t.rows:
                tcPr = r.cells[i]._tc.get_or_add_tcPr()
                tcW = tcPr.find(qn("w:tcW"))
                if tcW is None:
                    tcW = OxmlElement("w:tcW")
                    tcPr.append(tcW)
                tcW.set(qn("w:type"), "dxa")
                tcW.set(qn("w:w"), str(int(Cm(w).twips)))
    return t


def caption(doc, text, size=10.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    _set_font(p.add_run(text), HEI, size, False, "555555")
    return p


def page_break(doc):
    doc.add_page_break()


def _field(paragraph, instr):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_el)
    run._r.append(fld_sep)
    run._r.append(fld_end)
    return run


def header_footer(doc, header_text=None, footer_prefix=None, size=9):
    sec = doc.sections[0]
    if header_text:
        hp = sec.header.paragraphs[0]
        hp.text = ""
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_font(hp.add_run(header_text), SONG, size, False, "777777")
        _bottom_border(hp)
    if footer_prefix is not None:
        fp = sec.footer.paragraphs[0]
        fp.text = ""
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if footer_prefix:
            _set_font(fp.add_run(footer_prefix), SONG, size, False, "777777")
        _field(fp, " PAGE ")
        _set_font(fp.add_run(" —"), SONG, size, False, "777777")


def _bottom_border(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "BBBBBB")
    borders.append(bottom)
    pPr.append(borders)


def toc(doc, entries):
    """手工目录（点线 + 页码占位），entries=[(level, text, page)]。"""
    for level, text, page in entries:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(0 if level == 1 else 18)
        pf.space_after = Pt(6)
        pf.line_spacing = 1.4
        dots = "." * max(4, 60 - len(text) - (0 if level == 1 else 4))
        _set_font(p.add_run(f"{text} {dots} {page}"), SONG if level > 1 else HEI, 11.5, level == 1)


def figure(doc, path, caption_text, width_cm=11.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(doc, caption_text)


def setup_heading_styles(doc):
    """让内置 Heading 1/2/3 变成中文论文样式（TOC 依赖样式大纲级别）。"""
    specs = {1: (16, 18, 10), 2: (14, 14, 8), 3: (12.5, 10, 6)}
    for lvl, (size, before, after) in specs.items():
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = ASCII_FONT[HEI]
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), HEI)
        pf = st.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.line_spacing = 1.4
        pf.keep_with_next = True


def h(doc, text, level=1, new_page=False):
    p = doc.add_paragraph(style=f"Heading {level}")
    if new_page:
        p.paragraph_format.page_break_before = True
    _set_font(p.add_run(text), HEI, {1: 16, 2: 14, 3: 12.5}[level], True, "000000")
    return p


def toc_field(doc, hint=None):
    """目录占位标记 [[TOC]]：导出 PDF 时由 Word 生成真正的目录（带页码）。"""
    p = doc.add_paragraph()
    _set_font(p.add_run("[[TOC]]"), SONG, 10, False, "FFFFFF")


def toc_line(doc, text, page, level=1, size=11.5, right_cm=15.6):
    """目录一行：标题 + 点线 + 页码（用制表位实现，页码右对齐）。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Pt(0 if level == 1 else 18)
    pf.space_before = Pt(6 if level == 1 else 0)
    pf.space_after = Pt(2)
    pf.line_spacing = 1.3
    pf.tab_stops.add_tab_stop(Cm(right_cm), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    _set_font(p.add_run(text), HEI if level == 1 else SONG, size, level == 1)
    _set_font(p.add_run("	" + str(page)), SONG, size, level == 1)
