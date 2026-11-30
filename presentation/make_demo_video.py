# -*- coding: utf-8 -*-
"""把 puppeteer 逐帧录屏（%TEMP%/rec）合成演示视频：真实操作 + 步骤字幕 + 背景音乐。

字幕用 PIL 预渲染成透明 PNG，再用 overlay 按时间段叠上去——
避开 ffmpeg drawtext 在 Windows 上对中文路径/冒号的解析坑。
"""

import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

from presentation.make_video import make_music

REC = r"C:\Users\xianyu\AppData\Local\Temp\rec"
TMP = r"C:\Users\xianyu\AppData\Local\Temp\recbuild"
OUT = r"D:\CollegeCourses\Internet Thinking and Practice\演示视频_安骑链SafeRide.mp4"
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
W, H = 1440, 900


def build_concat(meta, path):
    frames = sorted(f for f in os.listdir(REC) if f.startswith("f") and f.endswith(".jpg"))
    lines = []
    for i, f in enumerate(frames):
        t = meta["frame_times"][i]
        nxt = meta["frame_times"][i + 1] if i + 1 < len(frames) else meta["total"]
        lines.append("file '" + os.path.join(REC, f).replace("\\", "/") + "'")
        lines.append("duration %.3f" % max(0.033, nxt - t))
    lines.append("file '" + os.path.join(REC, frames[-1]).replace("\\", "/") + "'")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def caption_png(text, path, size=26):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, size)
    pad_x, pad_y = 20, 14
    box = dr.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y = 64, 56
    dr.rounded_rectangle(
        [x, y, x + tw + pad_x * 2, y + th + pad_y * 2], radius=12,
        fill=(11, 26, 29, 190),
    )
    dr.text((x + pad_x, y + pad_y - box[1]), text, font=font, fill=(245, 244, 239, 255))
    img.save(path)


def main():
    meta = json.load(open(os.path.join(REC, "marks.json"), encoding="utf-8"))
    os.makedirs(TMP, exist_ok=True)
    build_concat(meta, os.path.join(TMP, "list.txt"))
    total = meta["total"]
    music = os.path.join(TMP, "music.wav")
    make_music(music, total)

    marks = meta["marks"]
    caps = []
    for i, m in enumerate(marks):
        start = max(0.0, m["t"] - 2.2)
        end = marks[i + 1]["t"] - 2.2 if i + 1 < len(marks) else total - 0.4
        if end <= start:
            end = start + 1.2
        p = os.path.join(TMP, "cap%d.png" % i)
        caption_png(m["text"], p)
        caps.append((p, start, end))

    args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", os.path.join(TMP, "list.txt"),
            "-i", music]
    for p, _, _ in caps:
        args += ["-i", p]
    chain = ["[0:v]fps=30,scale=%d:%d:flags=lanczos[v0]" % (W, H)]
    last = "v0"
    for i, (_, s, e) in enumerate(caps):
        nxt = "v%d" % (i + 1)
        chain.append("[%s][%d:v]overlay=0:0:enable='between(t,%.2f,%.2f)'[%s]" % (last, i + 2, s, e, nxt))
        last = nxt
    fc = ";".join(chain)
    args += ["-filter_complex", fc, "-map", "[%s]" % last, "-map", "1:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-r", "30", "-c:a", "aac", "-b:a", "160k", "-shortest",
             "-movflags", "+faststart", OUT]
    subprocess.run(args, check=True)
    print("已生成：", OUT)


if __name__ == "__main__":
    main()
