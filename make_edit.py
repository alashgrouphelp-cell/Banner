"""Reference-style edit of the coat video: cinematic grade, punch-in zooms on talking parts,
short defocus flashes at every cut, SF Pro captions. The logo end card is left untouched.

usage: make_edit.py input.mp4 subs.ass fontsdir out.mp4 [--frames t1,t2,...]
"""
import subprocess
import sys

SRC, ASS, FONTS, OUT = sys.argv[1:5]
FRAMES = sys.argv[6].split(",") if len(sys.argv) > 6 and sys.argv[5] == "--frames" else None

END_CARD = 53.3  # logo card starts here: no grade / effects after this
CUTS = [6.04, 8.12, 10.66, 14.75, 21.60, 23.82, 25.76, 27.16, 28.89, 30.90, 32.63, 34.41,
        36.55, 39.25, 41.58, 42.68, 43.68, 45.72, 48.35, 49.81, 51.26]
# talking-head parts: alternate wide / close every phrase, like "changing the angle"
ZOOM = [(1.9, 4.1), (10.66, 12.7), (14.75, 16.6), (18.8, 21.6)]


def between(spans):
    return "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in spans)


zoom_on = between(ZOOM)
blur_on = between([(c - 0.06, c + 0.12) for c in CUTS])
grade_on = f"lt(t,{END_CARD})"

fc = (
    "[0:v]scale=1080:1920:flags=lanczos,setsar=1,split=2[base][zsrc];"
    # close-up: tighter crop around the speaker's face, scaled back up
    "[zsrc]crop=880:1564:60:170,scale=1080:1920:flags=lanczos[zoom];"
    f"[base][zoom]overlay=0:0:enable='{zoom_on}'[z];"
    # cinematic grade: darker, crushed whites, teal shadows / warm highlights, less saturation
    f"[z]eq=contrast=1.12:brightness=-0.05:saturation=0.82:gamma=0.92:enable='{grade_on}',"
    f"curves=all='0/0 0.2/0.14 0.55/0.48 1/0.86':enable='{grade_on}',"
    f"colorbalance=rs=-0.06:gs=-0.01:bs=0.07:rm=0.02:bm=-0.02:rh=0.06:gh=0.02:bh=-0.06:enable='{grade_on}',"
    f"vignette=angle=PI/4.2:enable='{grade_on}',"
    f"noise=alls=5:allf=t:enable='{grade_on}'[g];"
    "[g]split[g1][g2];"
    "[g2]gblur=sigma=28[gb];"
    f"[g1][gb]overlay=0:0:enable='{blur_on}'[fx];"
    f"[fx]ass={ASS}:fontsdir={FONTS}[v]"
)

if FRAMES:
    for t in FRAMES:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[v]",
                        "-ss", t, "-frames:v", "1", f"{OUT}_{t}.jpg"], check=True)
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc,
                    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT],
                   check=True)
print("done", OUT)
