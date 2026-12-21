"""Build an ASS subtitle file (word-highlight captions + opening hook) in kiimchistka brand colours.

usage: make_subs.py words.json out.ass [preset]
words.json: list of segments from faster-whisper, each with "words": [[start, end, word], ...]
"""
import json
import os
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
PRESET = sys.argv[3] if len(sys.argv) > 3 else "D"

# brand colours (logo): blue drop + navy wordmark + white
BLUE = "&H00F1973B&"   # #3B97F1 in ASS BGR
NAVY = "&H00472A0E&"   # #0E2A47
WHITE = "&H00FFFFFF&"

# style presets: font, size, text, outline, active-word mode, uppercase
#   mode "color": active word recoloured; mode "blob": active word sits on a thick coloured outline
PRESETS = {
    "A": dict(font="KNunito", size=80, text=WHITE, line=NAVY, bord=6, mode="blob", hi=BLUE, upper=False),
    "B": dict(font="KRubik", size=78, text=WHITE, line=BLUE, bord=7, mode="color", hi=NAVY, upper=False),
    "C": dict(font="KRubik", size=74, text=WHITE, line=NAVY, bord=16, mode="color", hi="&H00FFBF6F&", upper=False, box=True),
    "D": dict(font="KMont9", size=72, text=WHITE, line="&H00000000&", bord=4, mode="blob", hi=BLUE, upper=True),
    # "R": like the reference reel — clean Inter Display, white, no outline, soft shadow,
    # sits a little below centre; hook in handwritten Caveat, white + brand blue
    "R": dict(font="KSFSB", size=66, text=WHITE, line=WHITE, bord=0, mode="none", hi=BLUE, upper=False,
              soft=True, y=1290, hook="chalk"),
}
P = PRESETS[PRESET]
if "y" in P:
    SUB_Y = P["y"]

HOOK = "Бұл пальтоны\\Nқұтқаруға бола ма?"
HOOK_END = 3.0

# recogniser spelling fixes only (the spoken words themselves are kept)
FIX = {"үшкі": "ішкі", "қайтын": "қайтадан"}

# subtitle anchor: inside the Reels safe zone (x 78–888, bottom < 1543 at 1080x1920)
SUB_X, SUB_Y = 483, 1500
MAX_WORDS, MAX_CHARS = 3, 18


def ts(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


words = []
for seg in json.load(open(SRC)):
    for st, en, w in seg["words"]:
        w = w.strip()
        if w.startswith("-") and words:  # "бір" + "-екі" -> "бір-екі"
            words[-1][2] += w
            words[-1][1] = en
            continue
        core = w.strip(".,!?")
        w = w.replace(core, FIX.get(core, core))
        words.append([st, en, w])

# group into short chunks
chunks, cur = [], []
for w in words:
    text = " ".join(x[2] for x in cur + [w])
    gap = cur and w[0] - cur[-1][1] > 0.6
    if cur and (len(cur) >= MAX_WORDS or len(text) > MAX_CHARS or gap or cur[-1][2][-1] in ".,!?"):
        chunks.append(cur)
        cur = []
    cur.append(w)
if cur:
    chunks.append(cur)

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{P["font"]},{P["size"]},{P["text"]},{P["text"]},{P["line"]},&H80000000&,0,0,0,0,100,100,0,0,{3 if P.get("box") else 1},{P["bord"]},{0 if P.get("box") or P.get("soft") else 3},2,0,0,0,1
Style: Hook,{P["font"]},84,{WHITE},{WHITE},{BLUE},&H00000000&,0,0,0,0,100,100,0,0,3,22,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
HOOK_FONT = os.environ.get("HOOK_FONT", "KCaveat")
HOOK_SCALE = float(os.environ.get("HOOK_SCALE", "1"))
if os.environ.get("NO_HOOK") == "1":
    pass  # captions only, no opening hook
elif P.get("hook") == "chalk":
    l1, l2 = HOOK.split("\\N")
    anim = "\\fad(200,250)\\fscx70\\fscy70\\t(0,260,\\fscx104\\fscy104)\\t(260,400,\\fscx100\\fscy100)"
    for (x, y, txt, col, size, delay) in ((470, 500, l1, WHITE, 172, 0), (555, 640, l2, BLUE, 150, 180)):
        a = anim  # \t times are relative to the event start, which is already delayed
        for layer, extra in ((3, "\\c&H1A0D05&\\3c&H1A0D05&\\bord14\\alpha&H58&\\blur22"), (4, f"\\c{col}")):
            ev.append(f"Dialogue: {layer},{ts(delay / 1000)},{ts(HOOK_END)},Hook,,0,0,0,,"
                      f"{{\\an5\\pos({x + (4 if layer == 3 else 0)},{y + (6 if layer == 3 else 0)})\\fn{HOOK_FONT}\\fs{round(size * HOOK_SCALE)}\\bord0\\shad0\\frz-3{a}{extra}}}{txt}")
else:
  # hook: pops in, settles, fades out — centred on screen
  ev.append(
    f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,"
    f"{{\\an5\\pos(540,560)\\fad(150,250)\\fscx60\\fscy60\\t(0,220,\\fscx108\\fscy108)\\t(220,360,\\fscx100\\fscy100)}}{HOOK.upper()}"
)

for i, ch in enumerate(chunks):
    if P["mode"] == "none":  # whole chunk at once, soft shadow layer underneath
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else ch[-1][1] + 0.6
        end_chunk = min(nxt, ch[-1][1] + 0.8)
        t = " ".join(x[2] for x in ch)
        t = t.upper() if P["upper"] else t
        fade = "\\fad(80,60)"
        ev.append(f"Dialogue: 0,{ts(ch[0][0])},{ts(end_chunk)},Sub,,0,0,0,,{{\\an2\\pos({SUB_X + 3},{SUB_Y + 4}){fade}\\c&H000000&\\alpha&H60&\\blur9\\fsp-1}}{t}")
        ev.append(f"Dialogue: 1,{ts(ch[0][0])},{ts(end_chunk)},Sub,,0,0,0,,{{\\an2\\pos({SUB_X},{SUB_Y}){fade}\\fsp-1}}{t}")
        continue
    nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else ch[-1][1] + 0.6
    end_chunk = min(nxt, ch[-1][1] + 0.8)
    for j, w in enumerate(ch):
        st = w[0]
        en = ch[j + 1][0] if j + 1 < len(ch) else end_chunk
        parts = []
        for k, x in enumerate(ch):
            t = x[2].upper() if P["upper"] else x[2]
            if k != j:
                parts.append(t)
            elif P["mode"] == "color" and P.get("box"):
                parts.append(f"{{\\c{P['hi']}}}{t}{{\\c{P['text']}}}")
            elif P["mode"] == "color":
                parts.append(f"{{\\c{P['hi']}\\3c{WHITE}}}{t}{{\\c{P['text']}\\3c{P['line']}}}")
            else:
                parts.append(f"{{\\c{WHITE}\\3c{P['hi']}\\bord16\\shad0}}{t}{{\\r}}")
        pop = "\\fscx92\\fscy92\\t(0,120,\\fscx100\\fscy100)" if j == 0 else ""
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},Sub,,0,0,0,,{{\\an2\\pos({SUB_X},{SUB_Y}){pop}}}{' '.join(parts)}")

open(OUT, "w").write(head + "\n".join(ev) + "\n")
print(len(chunks), "chunks")
for ch in chunks:
    print(f"{ch[0][0]:5.1f}  " + " ".join(x[2] for x in ch))
