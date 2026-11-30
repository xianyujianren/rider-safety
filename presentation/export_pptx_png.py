# -*- coding: utf-8 -*-
"""用本机 PowerPoint 把 pptx 导出成 PNG（逐页），用于视觉验收。"""

import os
import shutil
import sys


def pptx_to_png(pptx_path: str, out_dir: str, width: int = 1600) -> list[str]:
    import win32com.client as win32

    pptx_path = os.path.abspath(pptx_path)
    out_dir = os.path.abspath(out_dir)
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)

    app = win32.gencache.EnsureDispatch("PowerPoint.Application")
    try:
        app.Visible = True  # PowerPoint 不允许 Visible=False
    except Exception:
        pass
    pres = None
    try:
        pres = app.Presentations.Open(pptx_path, WithWindow=False)
        pres.Export(out_dir, "PNG", width, int(width * pres.PageSetup.SlideHeight / pres.PageSetup.SlideWidth))
    finally:
        if pres is not None:
            pres.Close()
        app.Quit()
    return sorted(os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.lower().endswith(".png"))


if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else "C:/Users/xianyu/AppData/Local/Temp/pptx_png"
    files = pptx_to_png(src, dst)
    print(f"导出 {len(files)} 张 → {dst}")
