"""Second kiimchistka Reel: the full journey of a coat, built from 16 phone clips.

1080x1920 @30fps, natural colour, gentle push-in on every shot, light speed-up, on-screen text in
the reference style (SF Pro, white, soft shadow, words revealed one by one), the brand music bed
and the logo end card from the first reel.

usage: make_reel2.py clips_dir first_reel_source.mp4 fontsdir workdir out.mp4
"""
import os
import subprocess
import sys

CLIPS, CARD_SRC, FONTS, WORK, OUT = sys.argv[1:6]
os.makedirs(WORK, exist_ok=True)
W, H, FPS = 1080, 1920, 30


def run(cmd):
    subprocess.run(cmd, check=True)


def clip(n):
    return next(os.path.join(CLIPS, f) for f in os.listdir(CLIPS) if f.endswith(f"IMG_{n}.mov"))


# (clip, source start, output duration, speed, caption index)
SHOTS = [
    ("1439", 0.6, 1.8, 1.5, 0),   # client hands the coat over
    ("1440", 1.0, 2.0, 1.5, 1),   # inspection
    ("1441", 0.5, 2.0, 1.5, 2),   # stain pads
    ("1442", 1.0, 2.0, 1.5, 3),   # brushing
    ("1443", 0.5, 2.0, 1.5, 4),   # into the machine
    ("1444", 0.8, 1.8, 1.5, 5),   # programme
    ("1452", 0.5, 2.0, 1.5, 6),   # steam form
    ("1453", 1.0, 2.0, 1.8, 7),   # ironing
    ("1456", 1.0, 1.8, 1.5, 8),   # on the form
    ("1460", 1.0, 2.0, 1.5, 9),   # lint removal
    ("1461", 0.5, 1.8, 1.5, 9),
    ("1462", 2.0, 2.0, 2.0, 10),  # lint shaver
    ("1463", 0.5, 2.0, 1.5, 10),
    ("1464", 1.0, 2.0, 1.5, 11),  # packaging
    ("1465", 1.0, 2.0, 2.5, 11),
    ("1466", 1.5, 2.5, 2.0, 12),  # back to the client
]
CAPTIONS = [
    "Пальтоңыз түтеленіп кетті ме?",
    "Лақтыруға асықпаңыз!",
    "Алдымен әр дақты жеке өңдейміз",
    "Қолмен мұқият тазалаймыз",
    "Итальяндық құрылғыда химиялық тазалау",
    "Матаға сай бағдарлама таңдаймыз",
    "Бумен пішінін қалпына келтіреміз",
    "Әр тігісін үтіктейміз",
    "Пішіні жаңадай",
    "Түтілген жерлерін тазартамыз",
    "Бір де бір түк қалмайды",
    "Арнайы қапқа салып дайындаймыз",
    "Пальтоңыз қайтадан жаңа күйінде!",
]
CARD_TEXT = "Киіміңізді kiimchistka-ға\\Nсеніп тапсырыңыз"
CARD = (53.34, 57.10)  # logo end card in the first reel's source
MUSIC = 21.55          # the brand music starts here in the first reel's source

SF_FILE = next(os.path.join(CLIPS, f) for f in os.listdir(CLIPS) if f.endswith("SF-Pro-Display-Semibold.otf"))
GRADE = "eq=contrast=1.05:saturation=1.07"

segs, t, cap_spans = [], 0.0, {}
for i, (n, s, dur, sp, ci) in enumerate(SHOTS):
    nfr = round(dur * FPS)
    src_len = dur * sp + 0.2
    z = f"1+0.05*(0.5-0.5*cos(PI*on/{nfr - 1}))"  # gentle eased push-in
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
          f"crop={W}:{H},scale=1620:2880,"
          f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},"
          f"{GRADE},format=yuv420p,trim=end_frame={nfr},setpts=N/{FPS}/TB")
    out = os.path.join(WORK, f"s{i:02d}.mp4")
    if not os.path.exists(out):
      run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s}", "-t", f"{src_len}", "-i", clip(n), "-an",
         "-vf", vf, "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "15", out])
    real = nfr / FPS
    a, b = cap_spans.get(ci, (t, t))
    cap_spans[ci] = (min(a, t), t + real)
    t += real
    segs.append(out)
    print(f"{n}: {t - real:.2f}-{t:.2f}")

card_start = t
card = os.path.join(WORK, "card.mp4")
run(["ffmpeg", "-v", "error", "-y", "-ss", f"{CARD[0]}", "-to", f"{CARD[1]}", "-i", CARD_SRC, "-an",
     "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p", "-r", str(FPS),
     "-c:v", "libx264", "-preset", "fast", "-crf", "15", card])
segs.append(card)
TOTAL = card_start + (CARD[1] - CARD[0])

with open(os.path.join(WORK, "list.txt"), "w") as f:
    f.writelines(f"file '{os.path.abspath(p)}'\n" for p in segs)
raw = os.path.join(WORK, "raw.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "list.txt"),
     "-c", "copy", raw])


# captions: reference style, words revealed one by one
def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []
for ci, text in enumerate(CAPTIONS):
    a, b = cap_spans[ci]
    words = text.split()
    # wrap long captions onto two lines (SF Pro 64px, keep inside ~880px)
    from PIL import ImageFont
    fnt = ImageFont.truetype(SF_FILE, 64)
    if fnt.getlength(text) - 1.5 * len(text) > 880:
        half = fnt.getlength(text) / 2
        acc = 0
        for k, w in enumerate(words):
            acc += fnt.getlength(w + " ")
            if acc >= half:
                words[k] = w + "\\N"
                break
    step = min(160, int(700 / max(1, len(words))))

    def body(shadow):
        out = []
        for k, w in enumerate(words):
            if k == 0:
                out.append(w)
                continue
            dim = "\\alpha&HFF&" if shadow else "\\alpha&HA8&\\blur2"
            on = "\\alpha&HA0&" if shadow else "\\alpha&H00&\\blur0"
            out.append(f"{{{dim}\\t({k * step},{k * step + 140},{on})}}{w}")
        return " ".join(out).replace("\\N ", "\\N")

    ev.append(f"Dialogue: 0,{ts(a + 0.05)},{ts(b - 0.05)},Sub,,0,0,0,,"
              f"{{\\an5\\pos(542,1155)\\fad(80,80)\\c&H000000&\\3c&H000000&\\alpha&HA0&\\blur10}}{body(True)}")
    ev.append(f"Dialogue: 1,{ts(a + 0.05)},{ts(b - 0.05)},Sub,,0,0,0,,"
              f"{{\\an5\\pos(540,1150)\\fad(80,80)}}{body(False)}")
ev.append(f"Dialogue: 1,{ts(card_start + 0.3)},{ts(TOTAL)},Card,,0,0,0,,"
          f"{{\\an5\\pos(540,340)\\fad(250,0)}}{CARD_TEXT}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,KSFSB,64,&H00FFFFFF&,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,0,0,0,0,100,100,-1.5,0,1,1,0,5,0,0,0,1
Style: Card,KSFSB,56,&H00472A0E&,&H00472A0E&,&H00472A0E&,&H00000000&,0,0,0,0,100,100,-1,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ass_path = os.path.join(WORK, "captions.ass")
open(ass_path, "w").write(ass)

# brand music bed from the first reel, faded at both ends
run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ss", f"{MUSIC}", "-t", f"{TOTAL}", "-i", CARD_SRC,
     "-map", "0:v", "-map", "1:a",
     "-vf", f"ass={ass_path}:fontsdir={FONTS}",
     "-af", f"afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11",
     "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT])
print(f"done {OUT} {TOTAL:.2f}s")
