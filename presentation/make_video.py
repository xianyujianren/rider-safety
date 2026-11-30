# -*- coding: utf-8 -*-
"""用页面截图 + 程序化生成的背景音乐，合成 1080p 演示视频（无旁白、屏上有字）。

流程：静帧 → 轻微推近 + 淡入 → xfade 交叉转场拼接 → 混入背景音乐 → 输出 mp4。
音乐全部由 numpy 合成（A 小调 pad + 拨弦琶音 + 轻鼓），无版权问题。
"""

from __future__ import annotations

import math
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COURSE = os.path.dirname(ROOT)
FRAMES = os.path.join(os.environ.get("TEMP", "/tmp"), "vid")
WORK = os.path.join(os.environ.get("TEMP", "/tmp"), "vid_work")
FFMPEG = "ffmpeg"

SLIDE_SECONDS = 3.4
XFADE = 0.5
FPS = 30


def make_music(path: str, seconds: float, sr: int = 44100) -> str:
    """生成一段柔和的电子 pad + 琶音，A 小调，96 BPM。"""
    n = int(seconds * sr)
    t = np.arange(n) / sr
    rng = np.random.default_rng(20260112)

    # 和弦进行 Am - F - C - G（每 4 秒一个和弦）
    chords = [
        [220.00, 261.63, 329.63],   # Am
        [174.61, 220.00, 261.63],   # F
        [261.63, 329.63, 392.00],   # C
        [196.00, 246.94, 293.66],   # G
    ]
    pad = np.zeros(n)
    bar = 4.0
    for i in range(int(math.ceil(seconds / bar))):
        start = int(i * bar * sr)
        end = min(n, start + int(bar * sr))
        if end <= start:
            continue
        seg_t = np.arange(end - start) / sr
        env = np.minimum(1.0, seg_t / 0.9) * np.minimum(1.0, (seg_t[-1] - seg_t) / 0.9 + 0.02)
        for f in chords[i % len(chords)]:
            for detune in (-0.35, 0.0, 0.35):
                pad[start:end] += 0.16 * env * np.sin(2 * np.pi * (f + detune) * seg_t)

    # 拨弦琶音：每 0.25 拍一个音
    arp = np.zeros(n)
    step = 60.0 / 96 / 2  # 八分音符
    idx = 0
    pos = 0.0
    while pos < seconds:
        chord = chords[int(pos // bar) % len(chords)]
        f = chord[idx % len(chord)] * (2 if idx % 4 == 3 else 1)
        start = int(pos * sr)
        dur = int(0.5 * sr)
        end = min(n, start + dur)
        if end > start:
            seg = np.arange(end - start) / sr
            env = np.exp(-seg * 6.0) * np.minimum(1.0, seg / 0.005)
            arp[start:end] += 0.10 * env * np.sin(2 * np.pi * f * 2 * seg)
        idx += 1
        pos += step

    # 轻鼓：底鼓 + 高频沙沙
    drums = np.zeros(n)
    beat = 60.0 / 96
    pos = 0.0
    while pos < seconds:
        start = int(pos * sr)
        dur = int(0.22 * sr)
        end = min(n, start + dur)
        if end > start:
            seg = np.arange(end - start) / sr
            env = np.exp(-seg * 22) * np.minimum(1.0, seg / 0.004)
            drums[start:end] += 0.22 * env * np.sin(2 * np.pi * (58 - 18 * seg) * seg)
        hstart = int((pos + beat / 2) * sr)
        hend = min(n, hstart + int(0.08 * sr))
        if hend > hstart:
            noise = rng.normal(0, 1, hend - hstart) * np.exp(-np.linspace(0, 26, hend - hstart))
            drums[hstart:hend] += 0.05 * noise
        pos += beat

    mix = pad + arp + drums
    # 整体淡入淡出
    fade_in = int(1.2 * sr)
    fade_out = int(2.4 * sr)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)
    mix /= max(1e-9, np.max(np.abs(mix))) * 1.25

    data = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as fh:
        fh.setnchannels(1)
        fh.setsampwidth(2)
        fh.setframerate(sr)
        fh.writeframes(data.tobytes())
    return path


def run(cmd: list[str]) -> None:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"命令失败：{' '.join(cmd[:6])}…\n{res.stderr[-1200:]}")


def main() -> None:
    frames = sorted(f for f in os.listdir(FRAMES) if f.endswith(".png"))
    if not frames:
        raise SystemExit(f"没有找到静帧：{FRAMES}")
    os.makedirs(WORK, exist_ok=True)

    clips = []
    for i, name in enumerate(frames):
        src = os.path.join(FRAMES, name)
        dst = os.path.join(WORK, f"clip{i:02d}.mp4")
        frames_n = int(SLIDE_SECONDS * FPS)
        vf = (
            f"scale=1920:1080,"
            f"zoompan=z='min(zoom+0.00035,1.06)':d={frames_n}"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps={FPS},"
            f"fade=t=in:st=0:d=0.32,fade=t=out:st={SLIDE_SECONDS - 0.32}:d=0.32,format=yuv420p"
        )
        run([FFMPEG, "-y", "-loop", "1", "-i", src, "-t", str(SLIDE_SECONDS),
             "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", dst])
        clips.append(dst)
        print(f"  片段 {i + 1}/{len(frames)}")

    # 直接拼接（每段已自带淡入淡出，接缝处是干净的过黑）
    lst = os.path.join(WORK, "list.txt")
    with open(lst, "w", encoding="utf-8") as fh:
        for c in clips:
            fh.write("file " + repr(c.replace(os.sep, "/")) + chr(10))
    total = len(clips) * SLIDE_SECONDS
    music = make_music(os.path.join(WORK, "music.wav"), total + 0.5)
    merged = os.path.join(WORK, "merged.mp4")
    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", merged])

    out = os.path.join(COURSE, "演示视频_安骑链SafeRide.mp4")
    run([FFMPEG, "-y", "-i", merged, "-i", music, "-c:v", "copy",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out])
    print(f"已生成：{out}（{total:.1f} 秒）")


if __name__ == "__main__":
    main()
