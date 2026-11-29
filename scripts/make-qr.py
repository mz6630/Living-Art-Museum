import cv2, numpy as np, random, math, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from importlib import import_module; sys.modules["wordmark"] = import_module("make-wordmark"); 
URL = "https://mz6630.github.io/Living-Art-Museum/"
p = cv2.QRCodeEncoder_Params(); p.correction_level = cv2.QRCODE_ENCODER_CORRECT_LEVEL_H
M = cv2.QRCodeEncoder.create(p).encode(URL)
M = (M[2:-2, 2:-2] == 0); N = M.shape[0]                       # True = dark module
# keep-out zones: the three finders and the alignment pattern get drawn as frames, not dabs
def in_finder(r, c): return (r < 7 and c < 7) or (r < 7 and c >= N - 7) or (r >= N - 7 and c < 7)
ver = (N - 17) // 4; AP = [6, 4 * ver + 10] if ver > 1 else []
def in_align(r, c): return any(abs(r - a) <= 2 and abs(c - b) <= 2 for a in AP for b in AP if not ((a == 6 and b == 6) or (a == 6 and b == AP[-1]) or (a == AP[-1] and b == 6)))
# oil-paint darks: every one well under half luminance, so scanners read them as black
PAINT = ["#1d2a5e", "#24306e", "#5b1e2c", "#6a2432", "#1c4a3e", "#245446", "#3a2352", "#3d2a1c", "#191b1f", "#2b2f45"]
GOLD, PALE = "#c9a24a", "#e6d6a8"
def dab(cx, cy, s, rnd, col):
    """a pointillist touch: three overlapping strokes of one colour, a touch lighter and darker"""
    out = []
    for k in range(3):
        a = rnd.uniform(0, 180); rx = s * rnd.uniform(.36, .46); ry = s * rnd.uniform(.28, .38)
        ox, oy = rnd.uniform(-.07, .07) * s, rnd.uniform(-.07, .07) * s
        out.append(f'<ellipse cx="{cx + ox:.2f}" cy="{cy + oy:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" transform="rotate({a:.0f} {cx + ox:.2f} {cy + oy:.2f})" fill="{col}"/>')
    out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{s * .3:.2f}" fill="{col}"/>')        # a solid heart, so every dark module stays dark at its centre
    return out
def frame(x, y, s, inner):
    """a finder pattern as a little gilt-edged picture frame with a dark painting inside"""
    o = [f'<rect x="{x + .5 * s:.2f}" y="{y + .5 * s:.2f}" width="{6 * s:.2f}" height="{6 * s:.2f}" rx="{1.1 * s:.2f}" fill="none" stroke="#191b1f" stroke-width="{s:.2f}"/>',
         f'<rect x="{x + 1.55 * s:.2f}" y="{y + 1.55 * s:.2f}" width="{3.9 * s:.2f}" height="{3.9 * s:.2f}" rx="{.6 * s:.2f}" fill="none" stroke="{PALE}" stroke-width="{.14 * s:.2f}"/>',
         f'<rect x="{x + 2 * s:.2f}" y="{y + 2 * s:.2f}" width="{3 * s:.2f}" height="{3 * s:.2f}" rx="{.45 * s:.2f}" fill="{inner}"/>']
    return o
def small_frame(x, y, s):
    return [f'<rect x="{x + .5 * s:.2f}" y="{y + .5 * s:.2f}" width="{4 * s:.2f}" height="{4 * s:.2f}" rx="{.8 * s:.2f}" fill="none" stroke="#191b1f" stroke-width="{s:.2f}"/>',
            f'<circle cx="{x + 2.5 * s:.2f}" cy="{y + 2.5 * s:.2f}" r="{.52 * s:.2f}" fill="#5b1e2c"/>']
def qr_body(ox, oy, s, seed=7):
    rnd = random.Random(seed); o = []
    for r in range(N):
        for c in range(N):
            if in_finder(r, c) or in_align(r, c): continue
            cx, cy = ox + (c + .5) * s, oy + (r + .5) * s
            if M[r, c]:
                # colour drifts in broad patches, like a painting, rather than confetti
                t = (math.sin(c * .23 + r * .11) + math.sin(r * .19 - c * .07 + 1.3)) * .25 + .5
                col = PAINT[min(len(PAINT) - 1, int(t * len(PAINT) + rnd.uniform(-1, 1)) % len(PAINT))]
                o += dab(cx, cy, s, rnd, col)
            elif rnd.random() < .16:                                     # a few pale flecks on the light ground, as on a canvas
                o.append(f'<circle cx="{cx + rnd.uniform(-.2, .2) * s:.2f}" cy="{cy + rnd.uniform(-.2, .2) * s:.2f}" r="{s * rnd.uniform(.09, .15):.2f}" fill="{rnd.choice(["#e7cfa6", "#d9dbe6", "#e3c9c6", "#d4e0d2"])}"/>')
    o += frame(ox, oy, s, "#1d2a5e") + frame(ox + (N - 7) * s, oy, s, "#5b1e2c") + frame(ox, oy + (N - 7) * s, s, "#1c4a3e")
    for a in AP:
        for b in AP:
            if in_align(a, b): o += small_frame(ox + (b - 2) * s, oy + (a - 2) * s, s)
    return o
def svg(w, h, body, title="Living Art Museum QR"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title>\n' + "\n".join(body) + "\n</svg>\n"
CANVAS = "#f6f1e7"
S = 14; Q = 4                                                         # module size; quiet zone in modules
side = (N + 2 * Q) * S
# 1) the QR alone, on its canvas
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "qr", "qr-museum.svg"), "w").write(svg(side, side, [f'<rect width="{side}" height="{side}" fill="{CANVAS}"/>'] + qr_body(Q * S, Q * S, S)))
# 2) hung on the gallery wall: a frame, a mat, and a caption plaque with the wordmark
import re
wm = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo", "wordmark-d-caps-white.svg")).read()
vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', wm).group(1).split()]; inner = re.search(r"</title>\n(.*)\n</svg>", wm, re.S).group(1)
fr = 26; mat = 40; art = side; W = int(art + 2 * mat + 2 * fr + 140); fx = (W - (art + 2 * mat + 2 * fr)) / 2; fy = 70
H = int(fy + art + 2 * mat + 2 * fr + 260)
body = [f'<rect width="{W}" height="{H}" fill="#15171b"/>',
        f'<defs><radialGradient id="spot" cx="50%" cy="34%" r="62%"><stop offset="0" stop-color="#ffffff" stop-opacity=".10"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="gilt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e2c27a"/><stop offset=".5" stop-color="#a77c34"/><stop offset="1" stop-color="#d9b466"/></linearGradient></defs>',
        f'<rect width="{W}" height="{H}" fill="url(#spot)"/>',                                                        # a gallery spotlight on the wall
        f'<rect x="{fx + 8}" y="{fy + 14}" width="{art + 2 * mat + 2 * fr}" height="{art + 2 * mat + 2 * fr}" rx="4" fill="#000" opacity=".45"/>',   # its shadow
        f'<rect x="{fx}" y="{fy}" width="{art + 2 * mat + 2 * fr}" height="{art + 2 * mat + 2 * fr}" rx="3" fill="url(#gilt)"/>',
        f'<rect x="{fx + 7}" y="{fy + 7}" width="{art + 2 * mat + 2 * fr - 14}" height="{art + 2 * mat + 2 * fr - 14}" rx="2" fill="none" stroke="#7a5822" stroke-width="2"/>',
        f'<rect x="{fx + fr}" y="{fy + fr}" width="{art + 2 * mat}" height="{art + 2 * mat}" fill="#fbf8f2"/>',
        f'<rect x="{fx + fr + mat - 3}" y="{fy + fr + mat - 3}" width="{art + 6}" height="{art + 6}" fill="none" stroke="#d8cfbf" stroke-width="1.5"/>']
body += [f'<g transform="translate({fx + fr + mat} {fy + fr + mat})"><rect width="{art}" height="{art}" fill="{CANVAS}"/>'] + qr_body(Q * S, Q * S, S) + ['</g>']
# the caption: wordmark, then a small line of text drawn as outlines
ws = 1.15; wx = (W - vb[2] * ws) / 2; wy = fy + art + 2 * mat + 2 * fr + 56
body.append(f'<g transform="translate({wx:.1f} {wy:.1f}) scale({ws})">{inner}</g>')
from wordmark import run, MD
d, w = run(MD, "SCAN TO ENTER THE GALLERY", 0, 0, 13, .26)
body.append(f'<path transform="translate({(W - w) / 2:.1f} {wy + vb[3] * ws + 34:.1f})" fill="#ffffff" fill-opacity=".55" d="{d}"/>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "qr", "qr-museum-card.svg"), "w").write(svg(W, H, body))
print(N, ver, AP)
