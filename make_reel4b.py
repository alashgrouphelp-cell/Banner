"""Clean version of reel 4: the original video untouched (same resolution, frame timing and
colour, no zooms, no blur, no added music), only the captions from make_reel4.py burned in and
four short sounds on the key text moments, mixed over the original audio.

usage: make_reel4b.py source.mp4 fontsdir workdir out.mp4
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SRC, FONTS, WORK, OUT = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
W, H, SR = 1080, 1920, 48000
BLUE = "&H00F1973B&"


def run(cmd):
    subprocess.run(cmd, check=True)


DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC],
                           capture_output=True, text=True).stdout)

# captions: reuse the caption section of make_reel4.py as is
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_reel4.py")).read()
cap = src[src.index("# ---------------------------------------------------------------- captions"):src.index("if SKETCH:")]
ns = dict(W=W, H=H, BLUE=BLUE, DUR=DUR, WORK=WORK, os=os)
exec(cap, ns)
ass_path = ns["ass_path"]

# four sounds, only where text appears
rng = np.random.default_rng(5)
n = int(DUR * SR)


def iir(x, a):
    from itertools import accumulate
    return np.fromiter(accumulate(x * (1 - a), lambda p, c: p * a + c), np.float32, len(x))


def swish(dur=0.35):
    k = int(dur * SR)
    x = rng.standard_normal(k).astype(np.float32)
    tt = np.linspace(0, 1, k)
    x = x - iir(x, math.exp(-2 * math.pi * 500 / SR))
    lo = iir(x, math.exp(-2 * math.pi * 1500 / SR))
    x = lo * (1 - tt) + x * tt
    e = np.sin(np.pi * tt) ** 2
    return x * e / (np.abs(x * e).max() + 1e-9)


def hit(dur=0.7):
    tt = np.arange(int(dur * SR)) / SR
    f = 55 + 80 * np.exp(-tt * 20)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6)
    c = rng.standard_normal(len(tt)) * np.exp(-tt * 70) * 0.3
    x = x + c
    return x / np.abs(x).max()


def pop(f0=900, dur=0.12):
    tt = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * (f0 + 600 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 35)
    return x / np.abs(x).max()


def ding(dur=0.9):
    tt = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * 1318.5 * tt) + 0.5 * np.sin(2 * np.pi * 1975.5 * tt)) * np.exp(-tt * 5)
    return x / np.abs(x).max()


sfx = np.zeros(n, np.float32)


def place(x, at, g):
    i = int(at * SR)
    j = min(n, i + len(x))
    sfx[i:j] += (x[: j - i] * g).astype(np.float32)


place(swish(), 0.0, 0.35)      # handwritten "Шымкенттен сапалы" appears
place(hit(), 1.30, 0.55)       # big ХИМИЯЛЫҚ lands
place(pop(), 1.95, 0.30)       # ТАЗАЛАУ pops in
place(ding(), 36.40, 0.25)     # phone number appears

sfx_path = os.path.join(WORK, "sfx.wav")
with wave.open(sfx_path, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(sfx, -1, 1) * 32767).astype(np.int16).tobytes())

# original picture + captions; original audio + sounds (no music, no processing of the voice)
run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", sfx_path,
     "-filter_complex",
     f"[0:v]ass={ass_path}:fontsdir={FONTS}[v];"
     f"[0:a]aresample={SR}[a0];[1:a]aformat=channel_layouts=stereo[a1];"
     f"[a0][a1]amix=inputs=2:duration=first:normalize=0[a]",
     "-map", "[v]", "-map", "[a]", "-fps_mode", "passthrough",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT])
print("done", OUT)
