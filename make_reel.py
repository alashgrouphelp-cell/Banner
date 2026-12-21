"""Cinematic Reels edit of the kiimchistka coat video.

Video: 1080x1920 @30fps, teal & orange grade, alternating wide/medium/close framing with smooth
zooms, motion blur on sped-up B-roll, speed ramps, defocus flashes on cuts, pauses removed.
Captions: Inter Bold, white, no shadow/outline/box, slightly below centre, 2-5 words,
key words in yellow, one handwritten animated accent.
Audio: cleaned voice, soft synthesized cinematic pad under the talk, the video's own music under
the B-roll, synthesized whooshes / impacts; voice always on top.

usage: make_reel.py source.mp4 fontsdir workdir out.mp4
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

SRC, FONTS, WORK, OUT = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
FPS = 30
W, H = 1080, 1920
SR = 48000


def run(cmd):
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- edit decision list
# kind: talk (voice kept, speed 1) | broll (no voice, speed ramp) | card (untouched end card)
# zoom: (start zoom, end zoom, focus x, focus y) – focus as a fraction of the frame
FACE = (0.44, 0.42)
EDL = [
    # talk: alternate wide / close / medium on phrase boundaries
    dict(kind="talk", s=0.00, e=1.90, zoom=(1.00, 1.05, *FACE)),            # wide, slow push in
    dict(kind="talk", s=1.90, e=4.10, zoom=(1.32, 1.38, *FACE)),            # close-up
    dict(kind="talk", s=4.10, e=6.04, zoom=(1.16, 1.10, *FACE)),            # medium, pull out
    dict(kind="talk", s=6.04, e=6.85, zoom=(1.00, 1.06, 0.5, 0.5)),         # lining detail (B-roll over voice)
    dict(kind="talk", s=7.25, e=8.12, zoom=(1.06, 1.12, 0.5, 0.5)),         # pause 6.85-7.25 removed
    dict(kind="talk", s=8.12, e=10.66, zoom=(1.12, 1.00, 0.5, 0.5)),        # zoom out reveal
    dict(kind="talk", s=10.66, e=12.70, zoom=(1.30, 1.36, *FACE)),          # close-up
    dict(kind="talk", s=12.70, e=14.47, zoom=(1.00, 1.04, *FACE)),          # wide
    dict(kind="talk", s=14.60, e=16.60, zoom=(1.18, 1.24, *FACE)),          # pause 14.47-14.60 removed
    dict(kind="talk", s=16.60, e=18.80, zoom=(1.04, 1.00, *FACE)),          # wide, pull out
    dict(kind="talk", s=18.80, e=21.45, zoom=(1.30, 1.40, *FACE)),          # close-up push on the promise
    # B-roll process: speed ramps (fast -> real time), motion blur
    dict(kind="broll", s=21.60, e=23.82, ramp=(2.6, 1.0), zoom=(1.10, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=23.82, e=25.76, ramp=(2.4, 1.0), zoom=(1.00, 1.08, 0.5, 0.5)),
    dict(kind="broll", s=25.76, e=27.16, ramp=(2.0, 1.0), zoom=(1.08, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=27.16, e=28.89, ramp=(2.2, 1.0), zoom=(1.00, 1.08, 0.5, 0.5)),
    dict(kind="broll", s=28.89, e=30.90, ramp=(2.6, 1.2), zoom=(1.00, 1.06, 0.5, 0.45)),
    dict(kind="broll", s=30.90, e=32.63, ramp=(2.4, 1.0), zoom=(1.10, 1.00, 0.5, 0.45)),
    dict(kind="broll", s=32.63, e=34.41, ramp=(2.2, 1.0), zoom=(1.00, 1.08, 0.5, 0.5)),
    dict(kind="broll", s=34.41, e=36.55, ramp=(2.4, 1.0), zoom=(1.08, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=36.55, e=39.25, ramp=(2.8, 1.2), zoom=(1.00, 1.08, 0.5, 0.5)),
    dict(kind="broll", s=39.25, e=41.58, ramp=(2.8, 1.2), zoom=(1.08, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=41.58, e=42.68, ramp=(1.6, 1.0), zoom=(1.00, 1.06, 0.5, 0.5)),
    dict(kind="broll", s=42.68, e=43.68, ramp=(1.6, 1.0), zoom=(1.06, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=43.68, e=45.72, ramp=(2.2, 1.0), zoom=(1.00, 1.08, 0.5, 0.5)),
    dict(kind="broll", s=45.72, e=48.35, ramp=(1.5, 1.0), zoom=(1.08, 1.00, 0.5, 0.5)),
    dict(kind="broll", s=48.35, e=49.81, ramp=(1.6, 1.0), zoom=(1.00, 1.06, 0.5, 0.45)),
    dict(kind="broll", s=49.81, e=51.26, ramp=(1.6, 1.0), zoom=(1.06, 1.00, 0.5, 0.45)),
    dict(kind="broll", s=51.26, e=53.34, ramp=(1.4, 0.8), zoom=(1.00, 1.10, 0.5, 0.45)),  # result: slow-mo
    dict(kind="card", s=53.34, e=57.10, zoom=(1.0, 1.0, 0.5, 0.5)),
]

GRADE = (
    # natural look: keep the real colours and brightness, just a touch of contrast and saturation
    "eq=contrast=1.05:saturation=1.07:gamma=1.0"
)


def ramp_out_dur(d, v0, v1):
    return d / v0 if abs(v1 - v0) < 1e-6 else d / (v1 - v0) * math.log(v1 / v0)


def zoompan(z, nframes):
    z0, z1, fx, fy = z
    n = max(nframes - 1, 1)
    # ease in-out
    zexpr = f"{z0}+({z1}-{z0})*(0.5-0.5*cos(PI*min(on,{n})/{n}))"
    x = f"max(0,min(iw-iw/zoom,{fx}*iw-iw/zoom/2))"
    y = f"max(0,min(ih-ih/zoom,{fy}*ih-ih/zoom/2))"
    return f"zoompan=z='{zexpr}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS}"


# ---------------------------------------------------------------- render segments
seg_files, timeline = [], []  # timeline: (out_start, out_end, seg)
t_out = 0.0
for i, seg in enumerate(EDL):
    d = seg["e"] - seg["s"]
    if seg["kind"] == "broll":
        v0, v1 = seg["ramp"]
        dur = ramp_out_dur(d, v0, v1)
        T = "(PTS-STARTPTS)*TB"
        setpts = (f"setpts='(({d}/({v1}-{v0}))*log(({v0}+({v1}-{v0})*{T}/{d})/{v0}))/TB'"
                  if abs(v1 - v0) > 1e-6 else f"setpts=(PTS-STARTPTS)/{v0}")
        mblur = "tmix=frames=3:weights='1 3 1',"  # motion blur from the sped-up frames
    else:
        dur = d
        setpts = "setpts=PTS-STARTPTS"
        mblur = ""
    nframes = round(dur * FPS)
    grade = "" if seg["kind"] == "card" else GRADE + ","
    flash = "" if seg["kind"] == "card" or i == 0 else "gblur=sigma=26:steps=2:enable='lt(t,0.07)',"
    vf = (f"trim={seg['s']}:{seg['e']},{setpts},{mblur}"
          f"scale=1620:2880:flags=bicubic,{zoompan(seg['zoom'], nframes)},"
          f"{grade}{flash}format=yuv420p,trim=end_frame={nframes},setpts=N/{FPS}/TB")
    out = os.path.join(WORK, f"seg{i:02d}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]",
         "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-an", out])
    real = nframes / FPS
    timeline.append((t_out, t_out + real, seg))
    t_out += real
    seg_files.append(out)
    print(f"seg {i:02d} {seg['kind']:5} src {seg['s']:.2f}-{seg['e']:.2f} -> out {timeline[-1][0]:.2f}-{t_out:.2f}")

TOTAL = t_out
with open(os.path.join(WORK, "list.txt"), "w") as f:
    for p in seg_files:
        f.write(f"file '{os.path.abspath(p)}'\n")
video_raw = os.path.join(WORK, "video_raw.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"),
     "-c", "copy", video_raw])


def src_to_out(ts):
    for a, b, seg in timeline:
        if seg["kind"] == "talk" and seg["s"] - 0.02 <= ts <= seg["e"] + 0.02:
            return a + min(max(ts - seg["s"], 0), b - a)
    # inside a removed pause: snap to the next kept segment
    for a, b, seg in timeline:
        if seg["kind"] == "talk" and ts < seg["s"]:
            return a
    return None


# ---------------------------------------------------------------- captions
# words with source timings (from the transcription), spelling corrected
WORDS = [
    (0.00, "Бұл"), (0.40, "клиентіміздің"), (1.10, "пальтосында"), (1.90, "бір-екі"),
    (3.00, "проблемалары"), (3.55, "бар."),
    (4.10, "Бұл"), (4.30, "ішкі"), (4.80, "жағында"), (5.20, "осындай"), (5.80, "түктелген,"),
    (6.90, "сыртқы"), (7.70, "жағында"), (8.10, "да"), (8.40, "түктелген,"),
    (9.20, "бір-екі"), (9.90, "жерінде"), (10.20, "моменттер"), (10.60, "бар."),
    (10.90, "И"), (11.30, "майда-майда"), (12.70, "көзге"), (13.20, "түсетін"), (13.70, "дақтар"), (14.30, "бар."),
    (14.60, "Бұны"), (15.10, "біз"), (15.50, "жақсылап,"), (16.00, "тазалап,"), (16.60, "үтіктеп,"),
    (17.20, "түктелген"), (17.50, "жерін"), (17.70, "барлығын"), (18.50, "құртып,"),
    (18.80, "қайтадан"), (19.40, "жаңа"), (20.00, "күйіне"), (20.40, "келтіретін"), (21.00, "боламыз."),
]
SPEECH_END = 21.35
# caption groups (2-5 words), split on meaning
GROUPS = [
    ["Бұл", "клиентіміздің"], ["пальтосында", "бір-екі"], ["проблемалары", "бар."],
    ["Бұл", "ішкі", "жағында"], ["осындай", "түктелген,"],
    ["сыртқы", "жағында"], ["да", "түктелген,"], ["бір-екі", "жерінде"], ["моменттер", "бар."],
    ["И", "майда-майда", "көзге"], ["түсетін", "дақтар", "бар."],
    ["Бұны", "біз", "жақсылап,"], ["тазалап,", "үтіктеп,"],
    ["түктелген", "жерін"], ["барлығын", "құртып,"],
    ["қайтадан", "жаңа", "күйіне"], ["келтіретін", "боламыз."],
]
YELLOW_WORDS = set()  # plain white captions
HANDWRITTEN_GROUP = None  # "қайтадан жаңа күйіне" -> handwritten, animated accent
YELLOW = "&H003DC8FF&"  # #FFC83D
WHITE = "&H00FFFFFF&"


def ts(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


idx = 0
events = []
for gi, g in enumerate(GROUPS):
    words = WORDS[idx: idx + len(g)]
    assert [w for _, w in words] == g, (g, words)
    idx += len(g)
    start = src_to_out(words[0][0])
    nxt = WORDS[idx][0] if idx < len(WORDS) else SPEECH_END
    end = src_to_out(min(nxt, SPEECH_END)) if idx < len(WORDS) else src_to_out(SPEECH_END) + 0.4
    if gi == HANDWRITTEN_GROUP:
        events.append(
            f"Dialogue: 1,{ts(start)},{ts(end)},Hand,,0,0,0,,"
            f"{{\\an5\\pos(540,1150)\\fad(60,120)\\frz-4\\fscx40\\fscy40\\t(0,220,\\fscx112\\fscy112)"
            f"\\t(220,340,\\fscx100\\fscy100)}}{g[0]} {{\\c{YELLOW}}}{' '.join(g[1:])}")
        continue
    # reference style: the whole phrase is on screen, words not yet spoken are faint and soft,
    # each word "lights up" to solid white when it is said
    def body(shadow):
        parts = []
        for k, (wt, w) in enumerate(words):
            at = int(round((src_to_out(wt) - start) * 1000))
            if k == 0 or at <= 0:
                parts.append(w)
                continue
            dim = "\\alpha&HFF&" if shadow else "\\alpha&HA8&\\blur2"
            on = "\\alpha&HA0&" if shadow else "\\alpha&H00&\\blur0"
            parts.append(f"{{{dim}\\t({at - 40},{at + 110},{on})}}{w}")
        return " ".join(parts)
    pos = "\\an5\\pos(540,1170)\\fad(70,60)"
    events.append(f"Dialogue: 0,{ts(start)},{ts(end)},Sub,,0,0,0,,"
                  f"{{\\an5\\pos(542,1175)\\fad(70,60)\\c&H000000&\\3c&H000000&\\alpha&HA0&\\blur10}}{body(True)}")
    events.append(f"Dialogue: 1,{ts(start)},{ts(end)},Sub,,0,0,0,,{{{pos}}}{body(False)}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,KSFSB,76,{WHITE},{WHITE},{WHITE},&H00000000&,0,0,0,0,100,100,-1.5,0,1,1,0,5,0,0,0,1
Style: Hand,KCaveat,132,{WHITE},{WHITE},{WHITE},&H00000000&,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n"
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write(ass)

# ---------------------------------------------------------------- audio
broll_start = next(a for a, b, s in timeline if s["kind"] == "broll")
card_start = next(a for a, b, s in timeline if s["kind"] == "card")


def extract(src_s, src_e, path):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src_s}", "-to", f"{src_e}", "-i", SRC, "-ac", "1",
         "-ar", str(SR), "-f", "wav", path])
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


n_total = int(TOTAL * SR) + SR
voice = np.zeros(n_total, np.float32)
for a, b, seg in timeline:
    if seg["kind"] != "talk":
        continue
    x = extract(seg["s"], seg["e"], os.path.join(WORK, "v.wav"))
    x = x[: int((b - a) * SR)]
    f = int(0.012 * SR)  # tiny fades: no clicks at the cuts
    x[:f] *= np.linspace(0, 1, f)
    x[-f:] *= np.linspace(1, 0, f)
    i0 = int(a * SR)
    voice[i0: i0 + len(x)] += x
voice_path = os.path.join(WORK, "voice_raw.wav")


def write(path, x, ch=1):
    x = np.clip(x, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


write(voice_path, voice)
voice_clean = os.path.join(WORK, "voice_clean.wav")
# clean: rumble cut, spectral denoise, de-ess-ish top cut, gentle compression, level
run(["ffmpeg", "-v", "error", "-y", "-i", voice_path, "-af",
     "highpass=f=85,afftdn=nr=14:nf=-38:tn=1,lowpass=f=12500,"
     "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3,"
     "equalizer=f=3200:t=q:w=1.2:g=2",
     "-ar", str(SR), voice_clean])
with wave.open(voice_clean) as w:
    voice = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
voice = np.pad(voice, (0, max(0, n_total - len(voice))))[:n_total]
pk = np.percentile(np.abs(voice[voice != 0]), 99.5) if np.any(voice) else 1
voice *= 0.55 / pk

rng = np.random.default_rng(7)
t = np.arange(n_total) / SR


def lowpass(x, cutoff):
    # one-pole low-pass, applied twice
    a = math.exp(-2 * math.pi * cutoff / SR)
    for _ in range(2):
        y = np.empty_like(x)
        acc = 0.0
        # vectorised IIR via scipy-free trick: chunked python loop is slow; use cumulative filter
        y = _iir(x, a)
        x = y
    return x


def _iir(x, a):
    # y[n] = (1-a) x[n] + a y[n-1]   computed with a fast recursive approach in blocks
    from itertools import accumulate
    out = np.fromiter(accumulate(x * (1 - a), lambda p, c: p * a + c), np.float32, len(x))
    return out


# cinematic pad under the talk: soft A-minor(add9) drone, slow swell, filtered
pad = np.zeros(n_total, np.float32)
pad_end = broll_start + 1.0
for f0, amp in ((110.0, 0.5), (164.81, 0.35), (220.0, 0.3), (261.63, 0.22), (246.94, 0.18), (329.63, 0.12)):
    for det in (-0.6, 0.6):
        pad += amp * np.sin(2 * np.pi * (f0 + det) * t + rng.uniform(0, 6.28)).astype(np.float32)
pad *= (0.75 + 0.25 * np.sin(2 * np.pi * t / 7.0)).astype(np.float32)
pad = lowpass(pad, 1400)
env = np.clip(t / 2.0, 0, 1) * np.clip((pad_end - t) / 1.2, 0, 1)
pad *= env.astype(np.float32)
pad *= 0.045 / (np.abs(pad).max() + 1e-9)

# the video's own music under the B-roll and end card
music_len = TOTAL - broll_start + 0.3
mus = extract(21.55, 21.55 + music_len, os.path.join(WORK, "m.wav"))
music = np.zeros(n_total, np.float32)
i0 = int((broll_start - 0.25) * SR)
mus = mus[: n_total - i0]
fi = int(0.35 * SR)
mus[:fi] *= np.linspace(0, 1, fi)
fo = int(1.2 * SR)
mus[-fo:] *= np.linspace(1, 0, fo)
music[i0: i0 + len(mus)] = mus
music *= 0.5 / (np.percentile(np.abs(mus), 99.5) + 1e-9)


# sound design
def whoosh(dur=0.45, up=True, gain=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    tt = np.linspace(0, 1, n)
    hp = _iir(x, math.exp(-2 * math.pi * 300 / SR))
    x = x - hp  # crude high-pass
    sweep = tt if up else 1 - tt
    lo = _iir(x, math.exp(-2 * math.pi * 900 / SR))
    x = lo * (1 - sweep) + x * sweep
    e = np.sin(np.pi * tt) ** 2
    return (x * e * gain / (np.abs(x * e).max() + 1e-9)).astype(np.float32)


def impact(dur=1.1, gain=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = 48 + 60 * np.exp(-tt * 18)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4.0)
    click = rng.standard_normal(n) * np.exp(-tt * 60) * 0.4
    click = _iir(click.astype(np.float32), math.exp(-2 * math.pi * 2500 / SR))
    x = body + click
    return (x * gain / (np.abs(x).max() + 1e-9)).astype(np.float32)


def tick(gain=1.0):
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n) * np.exp(-tt * 90)
    return (x * gain / (np.abs(x).max() + 1e-9)).astype(np.float32)


sfx = np.zeros(n_total, np.float32)


def place(x, at):
    i = int(at * SR)
    j = min(n_total, i + len(x))
    if i < 0:
        return
    sfx[i:j] += x[: j - i]


cut_times = [a for a, b, s in timeline][1:]
for k, (a, b, seg) in enumerate(timeline):
    if k == 0:
        continue
    prev = timeline[k - 1][2]
    if seg["kind"] == "card":
        place(whoosh(0.7, up=True, gain=0.9), a - 0.55)
        place(impact(1.4, gain=1.0), a)
    elif seg["kind"] == "broll" and prev["kind"] == "talk":
        place(whoosh(0.6, up=True, gain=1.0), a - 0.45)
        place(impact(1.0, gain=0.8), a)
    elif seg["kind"] == "broll":
        place(whoosh(0.35, up=(k % 2 == 0), gain=0.55), a - 0.18)
        place(tick(0.25), a)
    elif abs(seg["zoom"][0] - prev["zoom"][1]) > 0.1:  # framing jumps in the talk
        place(whoosh(0.3, up=True, gain=0.35), a - 0.15)

# duck everything under the voice
venv = _iir(np.abs(voice), math.exp(-2 * math.pi * 4 / SR))
duck = 1 - 0.55 * np.clip(venv / (venv.max() * 0.25 + 1e-9), 0, 1)
mix = voice + (pad + music) * duck + 0.22 * sfx * (1 - 0.4 * (duck < 0.7))
mix *= 0.89 / (np.abs(mix).max() + 1e-9)
mix_path = os.path.join(WORK, "mix.wav")
write(mix_path, mix[: int(TOTAL * SR)])

# ---------------------------------------------------------------- final
run(["ffmpeg", "-v", "error", "-y", "-i", video_raw, "-i", mix_path,
     "-vf", f"ass={ass_path}:fontsdir={FONTS}", "-r", str(FPS),
     "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
     "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
     "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT])
print(f"done {OUT}  {TOTAL:.2f}s")
