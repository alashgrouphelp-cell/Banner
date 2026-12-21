"""Build an ASS subtitle file (word-highlight captions + opening hook) in kiimchistka brand colours.

usage: make_subs.py words.json out.ass
words.json: list of segments from faster-whisper, each with "words": [[start, end, word], ...]
"""
import json
import sys

SRC, OUT = sys.argv[1], sys.argv[2]

# brand colours (logo): blue drop + navy wordmark + white
BLUE = "&H00F1973B&"   # #3B97F1 in ASS BGR
NAVY = "&H00472A0E&"   # #0E2A47
WHITE = "&H00FFFFFF&"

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
Style: Sub,KiimXB,78,{WHITE},{WHITE},{NAVY},&H80000000&,0,0,0,0,100,100,0,0,1,7,3,2,0,0,0,1
Style: Hook,KiimXB,84,{WHITE},{WHITE},{BLUE},&H00000000&,0,0,0,0,100,100,0,0,3,22,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
# hook: pops in, settles, fades out — centred on screen
ev.append(
    f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,"
    f"{{\\an5\\pos(540,560)\\fad(150,250)\\fscx60\\fscy60\\t(0,220,\\fscx108\\fscy108)\\t(220,360,\\fscx100\\fscy100)}}{HOOK.upper()}"
)

for i, ch in enumerate(chunks):
    nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else ch[-1][1] + 0.6
    end_chunk = min(nxt, ch[-1][1] + 0.8)
    for j, w in enumerate(ch):
        st = w[0]
        en = ch[j + 1][0] if j + 1 < len(ch) else end_chunk
        parts = []
        for k, x in enumerate(ch):
            t = x[2].upper()
            parts.append(f"{{\\c{BLUE}}}{t}{{\\c{WHITE}}}" if k == j else t)
        pop = "\\fscx92\\fscy92\\t(0,120,\\fscx100\\fscy100)" if j == 0 else ""
        ev.append(f"Dialogue: 1,{ts(st)},{ts(en)},Sub,,0,0,0,,{{\\an2\\pos({SUB_X},{SUB_Y}){pop}}}{' '.join(parts)}")

open(OUT, "w").write(head + "\n".join(ev) + "\n")
print(len(chunks), "chunks")
for ch in chunks:
    print(f"{ch[0][0]:5.1f}  " + " ".join(x[2] for x in ch))
