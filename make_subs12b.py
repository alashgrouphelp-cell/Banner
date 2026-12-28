"""Subtitles for the brown-jacket talking video in the style of the user's reference
(d05fe8fa): lowercase rounded Montserrat Bold (KMB), words come up one by one as she says
them, the second word arrives a little lower and settles onto the line, and some phrases end
with a blue handwritten word (Andantino) written in underneath. White text with a soft
shadow at the bottom, inside the Instagram safe zone (x 78-888, above y 1540). No sounds.

usage: make_subs12b.py source.mp4 words.tsv fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import os, subprocess, sys
from PIL import ImageFont

SRC, WORDS, FONTS, WORK, OUT = sys.argv[1:6]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
os.makedirs(WORK, exist_ok=True)
T = [tuple(map(float, l.split("\t")[:2])) for l in open(WORDS).read().splitlines()]
BLUE = "&H00F1973B&"
CX = 540                      # centred on the frame; widest line still ends before x 888
Y1, Y2 = 1320, 1380           # main line, handwritten line
SIZE, SSIZE = 74, 140
KM, KA = 0.64, 0.856          # libass size -> PIL px (win metrics)
FM = ImageFont.truetype(os.path.join(FONTS, "KMB.ttf"), round(SIZE * KM))
FA = ImageFont.truetype(os.path.join(FONTS, "KAnd.ttf"), round(SSIZE * KA))

# (main words with whisper word index of each, handwritten word(s) and their index or None)
CH = [
    ([("қайырлы", 0), ("күн,", 0), ("құрметті", 1)], ("көрермендер!", 2)),
    ([("бүгін", 3), ("біздің", 4), ("kiimchistka-ға", 5)], None),
    ([("осындай", 7)], ("күртеше келді", 8)),
    ([("қазір", 10), ("предварительный", 11)], None),
    ([("чистка", 12), ("жасап", 13), ("жатырмыз.", 14)], None),
    ([("одан", 15), ("кейін", 16), ("арнайы", 17)], None),
    ([("аппараттарға", 18), ("салынып,", 19)], None),
    ([("процесс-процесспен", 20)], ("жуылатын болады", 22)),
    ([("сіздерге", 24), ("сосын", 25), ("осының", 26)], None),
    ([("нәтижесін", 27), ("көрсететін", 28)], ("боламыз", 29)),
    ([("күртешеміз", 30), ("барлық", 31)], None),
    ([("этаптан", 32), ("өтті,", 33)], None),
    ([("толықтай", 34), ("тазалап", 35)], ("шықтық", 36)),
    ([("бұл", 37), ("после", 38)], ("нәтижесі", 39)),
    ([("бұны", 40), ("қазір", 41), ("қаптап,", 42)], None),
    ([("клиентімізге", 43), ("табыстайтын", 44)], ("боламыз", 45)),
    ([("ал", 46), ("егер", 47), ("сіздерге", 48)], None),
    ([("кәсіби", 49), ("химиялық", 50), ("тазалау", 51)], ("қажет болса", 52)),
    ([("киімдеріңізді", 54)], ("kiimchistka-ға", 55)),
    ([("сеніп", 57), ("тапсырсаңыздар", 58)], ("болады", 59)),
]


def ts(x):
    h, r = divmod(max(0.0, x), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def last_idx(k):
    main, hw = CH[k]
    i = hw[1] if hw else main[-1][1]
    nxt = {0: 2, 2: 9, 7: 23, 9: 29, 12: 36, 13: 39, 17: 53, 18: 56, 19: 59}  # last whisper word of the phrase
    return nxt.get(k, i)


SH = "\\bord0\\shad3\\4c&H000000&\\4a&H70&"
ev = []
sp = FM.getlength(" ")
for k, (main, hw) in enumerate(CH):
    a = T[main[0][1]][0]
    b = T[last_idx(k)][1] + 0.35
    if k + 1 < len(CH):
        b = min(b, T[CH[k + 1][0][0][1]][0] - 0.02)
    ws = [FM.getlength(w) for w, _ in main]
    tot = sum(ws) + sp * (len(ws) - 1)
    assert CX + tot / 2 < 888, (main, tot)
    x = CX - tot / 2
    for j, ((w, i), wd) in enumerate(zip(main, ws)):
        st = max(a, T[i][0] - 0.05)
        if j > 0 and main[j - 1][1] == i:
            st += 0.12
        off = int((st - a) * 1000)
        drop = 26 if j == 1 else 0      # the second word lands lower, then settles on the line
        y0 = Y1 + 40 + drop
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Main,,0,0,0,,{{\\an4\\move({x:.0f},{y0},{x:.0f},{Y1},{off},{off + 260})"
                  f"\\alpha&HFF&\\t({off},{off + 120},\\alpha&H00&){SH}\\fad(0,120)}}{w}")
        x += wd + sp
    if hw:   # second line: same plain white font, tight under the first line
        t, i = hw
        st = max(a, T[i][0] - 0.05)
        off = int((st - a) * 1000)
        wd = FM.getlength(t)
        assert CX + wd / 2 < 888, (t, wd)
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Main,,0,0,0,,{{\\an4\\move({CX - wd / 2:.0f},{Y2 + 40},{CX - wd / 2:.0f},{Y2},{off},{off + 260})"
                  f"\\alpha&HFF&\\t({off},{off + 120},\\alpha&H00&){SH}\\fad(0,120)}}{t}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,KMB,{SIZE},&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H70000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1
Style: Hand,KAnd,{SSIZE},&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H70000000&,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ap = os.path.join(WORK, "subs_b.ass"); open(ap, "w").write(ass)
vf = f"ass={ap}:fontsdir={FONTS}"
if SKETCH:
    from PIL import Image
    ims = []
    for i, t in enumerate([2.3, 4.5, 11.0, 40.5, 49.6]):
        p = os.path.join(WORK, f"skb{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ss", str(t), "-frames:v", "1", "-vf", vf, p], check=True)
        ims.append(Image.open(p).convert("RGB").resize((360, 640)))
    c = Image.new("RGB", (370 * len(ims) - 10, 640), "white")
    for i, im in enumerate(ims):
        c.paste(im, (i * 370, 0))
    c.save(SKETCH, quality=90); print("sketch"); sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", vf, "-fps_mode", "passthrough", "-c:v", "libx264",
                "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT], check=True)
print("done")
