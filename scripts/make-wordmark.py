import os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
D = "/usr/share/fonts/opentype/inter/"
class Face:
    def __init__(s, f):
        s.F = TTFont(D + f); s.GS = s.F.getGlyphSet(); s.CM = s.F.getBestCmap(); s.U = s.F["head"].unitsPerEm; s.K = {}
        for lk in s.F["GPOS"].table.LookupList.Lookup:
            for st in lk.SubTable:
                if lk.LookupType == 9: st = st.ExtSubTable
                if getattr(st, "LookupType", 2) != 2 and lk.LookupType not in (2, 9): continue
                if not hasattr(st, "Format") or not hasattr(st, "Coverage"): continue
                cov = st.Coverage.glyphs
                if st.Format == 1:
                    for i, g1 in enumerate(cov):
                        for pv in st.PairSet[i].PairValueRecord:
                            v = pv.Value1.XAdvance if pv.Value1 and hasattr(pv.Value1, "XAdvance") else 0
                            if v: s.K.setdefault((g1, pv.SecondGlyph), v)
                elif st.Format == 2:
                    c1, c2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                    s.K2 = getattr(s, "K2", []); s.K2.append((set(cov), c1, c2, st.Class1Record))
    def kern(s, a, b):
        if (a, b) in s.K: return s.K[(a, b)]
        for cov, c1, c2, rec in getattr(s, "K2", []):
            if a in cov:
                v = rec[c1.get(a, 0)].Class2Record[c2.get(b, 0)].Value1
                x = getattr(v, "XAdvance", 0) if v else 0
                if x: return x
        return 0
def run(face, s, x, y, size, track=0.0):
    """outline a line of text: returns path data and the advance"""
    sc = size / face.U; out = []; px = x; prev = None
    for ch in s:
        g = face.CM[ord(ch)]
        if prev: px += face.kern(prev, g) * sc
        p = SVGPathPen(face.GS); face.GS[g].draw(TransformPen(p, (sc, 0, 0, -sc, px, y))); out.append(p.getCommands())
        px += face.GS[g].width * sc + track * size; prev = g
    return " ".join(out), px - x - track * size
def svg(w, h, body, title="Living Art Museum"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{title}"><title>{title}</title>\n{body}\n</svg>\n'
SB, LT, LI, MD = Face("InterDisplay-SemiBold.otf"), Face("InterDisplay-Light.otf"), Face("InterDisplay-LightItalic.otf"), Face("InterDisplay-Medium.otf")
OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else None
def write(name, build):
    for suf, ink in [("", "#191b1f"), ("-white", "#ffffff")]:
        w, h, body = build(ink); open(f"{OUT}/{name}{suf}.svg", "w").write(svg(w, h, body))
pad = 4
# A — one line, like the site's corner logo, tightened
def A(ink):
    d, w = run(SB, "Living Art Museum", pad, 46, 48, -0.02); return w + pad * 2, 60, f'<path fill="{ink}" d="{d}"/>'
# B — two lines, tight leading
def B(ink):
    d1, w1 = run(SB, "Living Art", pad, 50, 56, -0.025); d2, w2 = run(SB, "Museum", pad, 106, 56, -0.025)
    return max(w1, w2) + pad * 2, 120, f'<path fill="{ink}" d="{d1} {d2}"/>'
# C — "Living" light italic, "Art Museum" semibold: the word that moves, leans
def C(ink):
    d1, w1 = run(LI, "Living", pad, 46, 48, -0.01); d2, w2 = run(SB, "Art Museum", pad + w1 + 12, 46, 48, -0.02)
    return pad + w1 + 12 + w2 + pad, 60, f'<path fill="{ink}" d="{d1} {d2}"/>'
# D — spaced capitals, a museum's lintel
def D_(ink):
    d1, w1 = run(MD, "LIVING ART", pad, 34, 34, 0.2); d2, w2 = run(MD, "MUSEUM", pad, 96, 34, 0.2)
    W = max(w1, w2); d2, w2 = run(MD, "MUSEUM", pad + (W - w2) / 2, 96, 34, 0.2); d1, _ = run(MD, "LIVING ART", pad + (W - w1) / 2, 34, 34, 0.2)
    return W + pad * 2, 106, f'<path fill="{ink}" d="{d1} {d2}"/><rect x="{pad + W / 2 - 18}" y="52" width="36" height="2" fill="{ink}"/>'
if OUT:
  for n, f in [("wordmark-a-oneline", A), ("wordmark-b-stacked", B), ("wordmark-c-italic", C), ("wordmark-d-caps", D_)]: write(n, f)
if OUT: print("ok")
