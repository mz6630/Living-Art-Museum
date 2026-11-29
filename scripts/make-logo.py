from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import colorsys
F = TTFont("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf")
GS, CM, UPM = F.getGlyphSet(), F.getBestCmap(), F["head"].unitsPerEm
def text_path(s, x, y, size, track=-0.012):
    sc = size / UPM; d = []; pen_x = x
    for ch in s:
        g = CM[ord(ch)]; p = SVGPathPen(GS)
        GS[g].draw(TransformPen(p, (sc, 0, 0, -sc, pen_x, y)))
        d.append(p.getCommands()); pen_x += GS[g].width * sc + track * size
    return " ".join(d), pen_x - x - track * size
PAL = ["#f0b357", "#e2763a", "#d0527a", "#8a5bd0", "#3aa0ff", "#2ec4a6"]
def hx(c): return tuple(int(c[i:i+2], 16) / 255 for i in (1, 3, 5))
def mix(t):
    t = max(0, min(1, t)) * (len(PAL) - 1); i = min(int(t), len(PAL) - 2); f = t - i
    a, b = hx(PAL[i]), hx(PAL[i + 1]); return "#%02x%02x%02x" % tuple(round((a[k] + (b[k] - a[k]) * f) * 255) for k in range(3))
def mark(ink, ox=0, oy=0, s=1.0):
    """a frame, and inside it a grid of glyph-dots that come alive along a diagonal wave into coloured tiles"""
    o = [f'<g transform="translate({ox} {oy}) scale({s})">',
         f'<rect x="5" y="5" width="110" height="110" rx="28" fill="none" stroke="{ink}" stroke-width="6"/>']
    N, a, step = 5, 25, 17.5
    for j in range(N):
        for i in range(N):
            cx, cy = a + i * step, a + j * step
            w = (i + j) / (2 * (N - 1))                 # 0 top-left .. 1 bottom-right: how alive the cell is
            col = mix((i - j + (N - 1)) / (2 * (N - 1)) * .9 + w * .1)
            if w < .3:   o.append(f'<circle cx="{cx}" cy="{cy}" r="2.3" fill="{ink}" opacity=".42"/>')
            elif w < .55: o.append(f'<circle cx="{cx}" cy="{cy}" r="{3.2 + (w - .3) * 7:.1f}" fill="{col}"/>')
            else:
                h = 5.2 + (w - .55) / .45 * 2.4; o.append(f'<rect x="{cx - h:.1f}" y="{cy - h:.1f}" width="{2 * h:.1f}" height="{2 * h:.1f}" rx="{h * .42:.1f}" fill="{col}"/>')
    o.append('</g>'); return "\n".join(o)
def svg(w, h, body, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title>\n{body}\n</svg>\n'
T = "Living Art Museum"
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo") + "/"
for name, ink in [("", "#191b1f"), ("-white", "#ffffff")]:
    open(OUT + f"mark{name}.svg", "w").write(svg(120, 120, mark(ink), T))
    # stacked: the mark, then two lines
    d1, w1 = text_path("Living Art", 146, 54, 44); d2, w2 = text_path("Museum", 146, 106, 44)
    W = 146 + max(w1, w2) + 4
    open(OUT + f"logo-stacked{name}.svg", "w").write(svg(round(W), 120, mark(ink) + f'\n<path fill="{ink}" d="{d1} {d2}"/>', T))
    # one line, for headers
    d, w = text_path(T, 78, 42, 34)
    open(OUT + f"logo-horizontal{name}.svg", "w").write(svg(round(78 + w + 4), 60, mark(ink, 0, 0, .5) + f'\n<path fill="{ink}" d="{d}"/>', T))
print("ok")
