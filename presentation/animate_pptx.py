# -*- coding: utf-8 -*-
"""给 pptx 加上真实的入场动画与切换效果（用本机 PowerPoint 的 COM 接口）。

做两件事：
1. 逐页设置切换效果（淡入 + 1 秒），让翻页不像"啪"地跳过去；
2. 按"标题先出、其余元素依次浮现（0.08 秒递进）"的节奏，给每个元素加淡入动画——
   不是全部一起出现，也不是一个一个慢慢点，讲的时候一页大约 1.2 秒完成入场。
"""

from __future__ import annotations

import os
import sys

# PowerPoint 常量
msoAnimEffectFade = 10
msoAnimTriggerWithPrevious = 2
msoAnimTriggerAfterPrevious = 3
ppTransitionFade = 1793  # PpEntryEffect.ppEffectFade


def animate(pptx_path: str) -> tuple[int, int]:
    import win32com.client as win32

    pptx_path = os.path.abspath(pptx_path)
    app = win32.gencache.EnsureDispatch("PowerPoint.Application")
    pres = None
    n_anim = 0
    n_trans = 0
    try:
        pres = app.Presentations.Open(pptx_path, WithWindow=False)
        for slide in pres.Slides:
            # 1) 切换效果
            try:
                slide.SlideShowTransition.EntryEffect = ppTransitionFade
                slide.SlideShowTransition.Duration = 1.0
                slide.SlideShowTransition.AdvanceOnTime = False
                n_trans += 1
            except Exception as exc:  # 某些版本对 Duration 单位敏感
                print(f"  切换效果失败（第 {slide.SlideIndex} 页）：{exc}")

            # 2) 入场动画：背景形状跳过，其余依次淡入
            try:
                main = slide.TimeLine.MainSequence
                while main.Count:
                    main.Item(1).Delete()
            except Exception:
                pass

            shapes = [sh for sh in slide.Shapes if sh.Name not in ("背景", ) and sh.Type != 1 or True]
            idx = 0
            for sh in slide.Shapes:
                # 全屏背景矩形不加动画
                if sh.Left <= 0 and sh.Top <= 0 and sh.Width >= pres.PageSetup.SlideWidth - 2:
                    continue
                try:
                    eff = slide.TimeLine.MainSequence.AddEffect(
                        sh,
                        msoAnimEffectFade,
                        0,  # Level
                        msoAnimTriggerAfterPrevious if idx == 0 else msoAnimTriggerWithPrevious,
                    )
                    eff.Timing.Duration = 0.45
                    if idx:
                        eff.Timing.TriggerDelayTime = round(0.08 * idx, 2)
                    idx += 1
                    n_anim += 1
                except Exception as exc:
                    print(f"  动画失败（第 {slide.SlideIndex} 页 / {sh.Name}）：{exc}")
        pres.Save()
    finally:
        if pres is not None:
            pres.Close()
        app.Quit()
    return n_anim, n_trans


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "项目展示_安骑链SafeRide.pptx",
    )
    a, t = animate(target)
    print(f"已写入动画 {a} 个 / 切换 {t} 页 → {target}")
