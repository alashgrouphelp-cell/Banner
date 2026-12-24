"""Subtitles for the "химчистка іздеп жүрсіз бе?" video.

First sentence: a special hook caption (big Montserrat Black, words pop in one by one, key phrase
on a brand-blue box). The rest: the reference style (SF Pro Semibold, white, soft shadow, the whole
phrase shown and each word lighting up as it is spoken).

usage: make_subs4.py out.ass
"""
import sys

W, H = 1080, 1920
BLUE = "&H00F1973B&"   # #3B97F1 in ASS BGR

# (start, end, text); word timings come from the transcript, text spelled correctly
HOOK = [  # (word, start, end, highlighted)
    ("Шымкенттен", 0.00, 0.80, False),
    ("сапалы", 0.80, 1.30, False),
    ("химиялық", 1.30, 1.95, True),
    ("тазалау", 1.95, 2.45, True),
    ("орталығын", 2.45, 2.95, False),
    ("іздеп", 2.95, 3.20, False),
    ("жүрсіз бе?", 3.20, 3.56, False),
]
HOOK_LINES = [["Шымкенттен", "сапалы"], ["химиялық", "тазалау"], ["орталығын", "іздеп"], ["жүрсіз бе?"]]

# rest: (group text words, [(start,end) per word])
GROUPS = [
    ("Kiimchistka —", 3.64, 4.60),
    ("киімдеріңізге сапалы күтім", 4.60, 6.10),
    ("жасайтын орталық.", 6.10, 7.08),
    ("Пальто, күртеше, костюм", 7.14, 9.00),
    ("және ерекше күтімді", 9.00, 10.20),
    ("қажет ететін киімдерді", 10.20, 11.60),
    ("арнайы құралдар мен", 11.60, 12.90),
    ("заманауи жабдықтардың", 12.90, 14.40),
    ("көмегімен тазалаймыз.", 14.40, 15.56),
    ("Күрделі дақтарды кетіруге,", 15.56, 17.40),
    ("түтілген киімдердің", 17.40, 18.70),
    ("сыртқы көрінісін", 18.70, 19.80),
    ("қалпына келтіруге көмектесеміз.", 19.80, 21.30),
    ("Әр киімнің мата ерекшелігіне", 21.38, 23.30),
    ("қарай жеке тазалау", 23.30, 24.48),
    ("әдісін қолданамыз.", 24.48, 25.62),
    ("Біз үшін киімнің", 25.62, 26.92),
    ("сапасы мен тазалығы", 26.92, 28.12),
    ("өте маңызды.", 28.12, 28.80),
    ("Сүйікті киіміңізге", 28.92, 30.34),
    ("екінші өмір сыйлаңыз.", 30.34, 31.68),
    ("Мекенжайымыз:", 31.68, 32.34),
    ("Шымкент қаласы,", 32.34, 33.06),
    ("Шаяхметов көшесі, 3/2.", 33.06, 34.90),
    ("Толық ақпарат алу үшін", 34.90, 36.38),
    ("төмендегі нөмірге хабарласыңыз.", 36.38, 38.06),
]


def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


ev = []

# ---- hook: 4 short lines, each word pops in at its spoken time, then the block stays
h_end = 3.56
line_h = 104
top = 1010 - line_h * (len(HOOK_LINES) - 1) / 2
timing = {w: (a, b, hl) for w, a, b, hl in HOOK}
for li, line in enumerate(HOOK_LINES):
    y = top + li * line_h
    a = timing[line[0]][0]
    parts = []
    for w in line:
        wa, _, hl = timing[w]
        t0 = int((wa - a) * 1000)
        parts.append(f"{{\\alpha&HFF&\\t({t0},{t0 + 1},\\alpha&H00&)"
                     f"\\fscx60\\fscy60\\t({t0},{t0 + 160},\\fscx112\\fscy112)\\t({t0 + 160},{t0 + 260},\\fscx100\\fscy100)}}{w}")
    style = "HookBox" if timing[line[0]][2] else "Hook"
    ev.append(f"Dialogue: 2,{ts(a)},{ts(h_end + 0.06)},{style},,0,0,0,,"
              f"{{\\an5\\pos(540,{y:.0f})\\fad(0,60)}}" + " ".join(parts))

# ---- rest: reference word-reveal
for text, a, b in GROUPS:
    words = text.split()
    n = len(words)
    step = (b - a) / n

    def body(shadow):
        out = []
        for k, w in enumerate(words):
            if k == 0:
                out.append(w)
                continue
            t0 = int(k * step * 1000)
            dim = "\\alpha&HFF&" if shadow else "\\alpha&H70&\\blur1"
            on = "\\alpha&HA0&" if shadow else "\\alpha&H00&\\blur0"
            out.append(f"{{{dim}\\t({t0},{t0 + 120},{on})}}{w}")
        return " ".join(out)

    ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,"
              f"{{\\an5\\pos(542,1155)\\fad(60,40)\\c&H000000&\\3c&H000000&\\alpha&H80&\\blur10}}{body(True)}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\an5\\pos(540,1150)\\fad(60,40)}}{body(False)}")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,KSFSB,60,&H00FFFFFF&,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,0,0,0,0,100,100,-1.5,0,1,1,0,5,0,0,0,1
Style: Hook,KMont9,86,&H00FFFFFF&,&H00FFFFFF&,&H00472A0E&,&H64000000&,0,0,0,0,100,100,0,0,1,7,3,5,0,0,0,1
Style: HookBox,KMont9,86,&H00FFFFFF&,&H00FFFFFF&,{BLUE},&H00000000&,0,0,0,0,100,100,0,0,3,16,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n"
open(sys.argv[1], "w").write(ass)
print("ok", len(ev))
