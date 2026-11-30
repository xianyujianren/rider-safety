# -*- coding: utf-8 -*-
"""用本机 Word 把 docx 导出为 PDF（高保真，保留样式与页码域）。"""

import os
import sys


def docx_to_pdf(src: str, dst: str) -> str:
    import win32com.client as win32
    from win32com.client import constants as C

    src = os.path.abspath(src)
    dst = os.path.abspath(dst)
    if os.path.exists(dst):
        os.remove(dst)

    word = win32.gencache.EnsureDispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(src, ReadOnly=False)
        doc.Fields.Update()
        for i in range(1, doc.TablesOfContents.Count + 1):
            doc.TablesOfContents(i).Update()
        doc.Repaginate()
        doc.SaveAs(dst, FileFormat=17)  # wdFormatPDF
    finally:
        if doc is not None:
            doc.Close(SaveChanges=0)
        word.Quit()
    return dst


if __name__ == "__main__":
    s, d = sys.argv[1], sys.argv[2]
    print("已导出：", docx_to_pdf(s, d))
