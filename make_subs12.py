"""Plain subtitles for the brown-jacket talking video: simple white bold text at the bottom,
inside the Instagram safe zone, nothing else (no boxes, no animation, no sounds).
Picture is not re-scaled: subtitles are burned at the source size (720x1280).

usage: make_subs12.py source.mp4 words.tsv fontsdir workdir out.mp4 [--sketch out.jpg]
"""
import os, subprocess, sys

SRC, WORDS, FONTS, WORK, OUT = sys.argv[1:6]
SKETCH = sys.argv[sys.argv.index("--sketch") + 1] if "--sketch" in sys.argv else None
os.makedirs(WORK, exist_ok=True)
T = [tuple(map(float, l.split("\t")[:2])) for l in open(WORDS).read().splitlines()]
CH = [  # (first word index, last word index, text) - her words, spelling corrected
    (0, 2, "Қайырлы күн, құрметті көрермендер!"),
    (3, 6, "Бүгін біздің Kiimchistka-ға"),
    (7, 9, "осындай күртеше келді."),
    (10, 11, "Қазір предварительный"),
    (12, 14, "чистка жасап жатырмыз."),
    (15, 19, "Одан кейін арнайы аппараттарға салынып,"),
    (20, 23, "процесс-процесспен жуылатын болады."),
    (24, 26, "Сіздерге сосын осының"),
    (27, 29, "нәтижесін көрсететін боламыз."),
    (30, 33, "Күртешеміз барлық этаптан өтті,"),
    (34, 36, "толықтай тазалап шықтық,"),
    (37, 39, "бұл — после нәтижесі."),
    (40, 42, "Бұны қазір қаптап,"),
    (43, 45, "клиентімізге табыстайтын боламыз."),
    (46, 50, "Ал егер сіздерге кәсіби химиялық"),
    (51, 53, "тазалау қажет болса,"),
    (54, 56, "киімдеріңізді Kiimchistka-ға"),
    (57, 59, "сеніп тапсырсаңыздар болады."),
]


def ts(x):
    h, r = divmod(max(0.0, x), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []
for k, (a, b, t) in enumerate(CH):
    st = T[a][0]
    en = T[b][1] + 0.25
    if k + 1 < len(CH):
        en = min(en, T[CH[k + 1][0]][0])
    ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Sub,,0,0,0,,{t}")
# 1080x1920 layout; safe zone at the bottom is x 78-888, so lines wrap inside 78..888 and end above y 1500
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,KMB,76,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H80000000&,0,0,0,0,100,100,0,0,1,4,1,2,90,200,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
ap = os.path.join(WORK, "subs.ass"); open(ap, "w").write(ass)
vf = f"ass={ap}:fontsdir={FONTS}"
if SKETCH:
    from PIL import Image
    ims = []
    for i, t in enumerate([2.5, 5.5, 12.5, 48.5]):
        p = os.path.join(WORK, f"sk{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ss", str(t), "-frames:v", "1", "-vf", vf, p], check=True)
        ims.append(Image.open(p).convert("RGB").resize((360, 640)))
    c = Image.new("RGB", (370 * 4 - 10, 640), "white")
    for i, im in enumerate(ims):
        c.paste(im, (i * 370, 0))
    c.save(SKETCH, quality=90); print("sketch"); sys.exit()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", vf, "-fps_mode", "passthrough", "-c:v", "libx264",
                "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT], check=True)
print("done")
