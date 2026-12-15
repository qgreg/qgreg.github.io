"""Generates the GQW mark. G sits on top of Q; a mask cuts the Q wherever it falls inside the G's footprint,
so the G reads as on top. Works on any background (no paper-coloured halo)."""
import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

FONT_FILE = os.environ.get("GQW_FONT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Jost-VF.ttf")
NAME_WGHT, TAG_WGHT = 500, 400
_fonts = {}
def font():
    if FONT_FILE not in _fonts: _fonts[FONT_FILE] = TTFont(FONT_FILE)
    return _fonts[FONT_FILE]

def natural_width(text, wght, cap_h):
    f_ = font(); gs = f_.getGlyphSet(location={"wght": wght}); cmap = f_.getBestCmap()
    k = cap_h / f_["OS/2"].sCapHeight
    names = [cmap[ord(c)] for c in text]
    bp = BoundsPen(gs); gs[names[0]].draw(bp); lsb = bp.bounds[0]
    bp = BoundsPen(gs); gs[names[-1]].draw(bp); rsb = gs[names[-1]].width - bp.bounds[2]
    return (sum(gs[n].width for n in names) - lsb - rsb) * k

def fit_cap(text, wght, width, track=0.2, cap_max=None):
    """Largest cap height at which text, tracked at `track` x cap, spans `width`."""
    per_cap = natural_width(text, wght, 1.0) + track*(len(text)-1)
    cap = width / per_cap
    return min(cap, cap_max) if cap_max else cap

def text_outline(text, wght, cap_h, x0, x1, baseline):
    """Set text as outlines, cap height cap_h, tracked so the ink spans exactly x0..x1."""
    f_ = font(); gs = f_.getGlyphSet(location={"wght": wght}); cmap = f_.getBestCmap()
    k = cap_h / f_["OS/2"].sCapHeight
    names = [cmap[ord(c)] for c in text]
    adv = [gs[n].width for n in names]
    def bounds(n):
        bp = BoundsPen(gs); gs[n].draw(bp); return bp.bounds
    lsb = bounds(names[0])[0]; rsb = adv[-1] - bounds(names[-1])[2]
    natural = (sum(adv) - lsb - rsb) * k
    track = (x1 - x0 - natural) / (len(text) - 1)
    if track < 0: raise ValueError(f"{text!r} too wide at cap {cap_h}")
    pen = SVGPathPen(gs); x = x0 - lsb*k
    for n, a in zip(names, adv):
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, baseline)))
        x += a*k + track
    return pen.getCommands()
R, SW, GAP = 89, 22, 7          # centerline radius, stroke weight, cut width each side of G
GX, QX, CY = 130, 250, 130
MOUTH = -30                      # angle of the G's upper terminal (G opening runs MOUTH..0 deg)
WX = 344                         # W tucked against the Q: ~7px gap, same as the G cut
INK, PAPER, GRID = "#1c1c1a", "#f4f1ea", "#a8a397"
top, bot = CY - R - SW/2, CY + R + SW/2

def pt(cx, a, r=R): return (cx + r*math.cos(math.radians(a)), CY + r*math.sin(math.radians(a)))
def f(p): return f"{p[0]:.1f} {p[1]:.1f}"

g0, g1 = pt(GX, MOUTH), pt(GX, 0)
G = f"M{f(g0)} A{R} {R} 0 1 0 {f(g1)} L{GX+8} {CY}"          # bowl, spine, bar
Q = f"M{QX-R} {CY} a{R} {R} 0 1 0 {2*R} 0 a{R} {R} 0 1 0 {-2*R} 0Z"
QT = f"M{f(pt(QX, 45, R-38))} L{f(pt(QX, 45, R+48))}"

# W: diagonals extended past cap/base lines, then clipped flat
WP = [(WX, top-12), (WX+54, bot+12), (WX+104, top+56), (WX+154, bot+12), (WX+208, top-12)]
W = "M" + " L".join(f(p) for p in WP)
W_RIGHT = WX + 208 + SW/2

def mark(grid=True, tag=True, w=True, paper=PAPER):
    width = int(W_RIGHT + 30) if w else 390
    H = 330 if tag else 260
    ink = f'fill="none" stroke="{INK}" stroke-width="{SW}"'
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {H}" role="img" aria-label="GQW: Greg Quinlan Work">',
         '<title>GQW: Greg Quinlan Work</title>',
         f'<defs><mask id="gq"><rect width="{width}" height="{H}" fill="#fff"/><circle cx="{GX}" cy="{CY}" r="{R+SW/2+GAP}" fill="#000"/></mask><clipPath id="wc"><rect x="0" y="{top}" width="{width}" height="{bot-top}"/></clipPath></defs>']
    if grid:
        s += [f'<g fill="none" stroke="{GRID}" stroke-width="0.75" opacity=".8">',
              f'<line x1="10" y1="{top}" x2="{width-10}" y2="{top}"/><line x1="10" y1="{bot}" x2="{width-10}" y2="{bot}"/>',
              f'<line x1="10" y1="{CY}" x2="{width-10}" y2="{CY}" stroke-dasharray="6 4 1 4"/>',
              f'<circle cx="{GX}" cy="{CY}" r="{R+SW/2}"/><circle cx="{QX}" cy="{CY}" r="{R+SW/2}"/>',
              f'<line x1="{GX}" y1="15" x2="{GX}" y2="245"/><line x1="{QX}" y1="15" x2="{QX}" y2="245"/>',
              f'<line x1="{GX-75}" y1="{CY-75}" x2="{QX+75}" y2="{CY+75}" opacity=".6"/>',
              f'<line x1="{GX-75}" y1="{CY+75}" x2="{QX+75}" y2="{CY-75}" opacity=".6"/>']
        if w: s += [f'<line x1="{x}" y1="15" x2="{x}" y2="245" opacity=".6"/>' for x in (WX+SW/2, WX+104, WX+208-SW/2)]
        s.append('</g>')
    s += [f'<path d="{Q}" {ink} mask="url(#gq)"/>', f'<path d="{QT}" {ink}/>',
          f'<path d="{G}" {ink}/>']   # the mask cuts the Q; no paper halo, so it works on any background
    if w: s.append(f'<path d="{W}" {ink} clip-path="url(#wc)" stroke-linejoin="miter" stroke-miterlimit="10"/>')
    if tag:
        # Both lines span the mark's full width. Name cap height is the largest that fits with
        # tracking of 0.2 cap (max 2 strokes); tagline cap is half the name's. Gaps scale with name cap.
        x0, x1 = GX - R - SW/2, W_RIGHT
        nc = fit_cap("GREG QUINLAN WORK", NAME_WGHT, x1 - x0, 0.2, 2*SW)
        tc = nc / 2
        nb = bot + 1.25*nc + nc
        tb = nb + 0.9*nc + tc
        s.append(f'<path fill="{INK}" d="{text_outline("GREG QUINLAN WORK", NAME_WGHT, nc, x0, x1, nb)}"/>')
        if tag != "name":
            s.append(f'<path fill="#5f5b52" d="{text_outline("SYSTEMS · SOCIAL · SPATIAL", TAG_WGHT, tc, x0, x1, tb)}"/>')
        H = int((tb if tag != "name" else nb) + 30)
        s[0] = s[0].replace(f'0 0 {width} 330', f'0 0 {width} {H}')
    s.append('</svg>')
    return "\n".join(s)

def favicon(sw=SW*1.7, gap=GAP*1.4):
    """GQW, no tile: transparent, heavy stroke for 16-32px, light ink when the browser is dark."""
    grow = sw - SW
    wx = WX + grow*1.1                      # keep the Q/W gap as the strokes thicken
    t, b = CY - R - sw/2, CY + R + sw/2
    wp = [(wx, t-14), (wx+54, b+14), (wx+104, t+62), (wx+154, b+14), (wx+208, t-14)]
    w = "M" + " L".join(f(p) for p in wp)
    x0, x1 = GX - R - sw/2, wx + 208 + sw/2
    size = x1 - x0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {CY-size/2:.1f} {size:.1f} {size:.1f}">'
            f'<style>.i{{stroke:{INK}}}@media (prefers-color-scheme:dark){{.i{{stroke:{PAPER}}}}}</style>'
            f'<defs><mask id="gq" maskUnits="userSpaceOnUse" x="-500" y="-500" width="1600" height="1600">'
            f'<rect x="-500" y="-500" width="1600" height="1600" fill="#fff"/>'
            f'<circle cx="{GX}" cy="{CY}" r="{R+sw/2+gap}" fill="#000"/></mask>'
            f'<clipPath id="wc"><rect x="-500" y="{t:.1f}" width="1600" height="{b-t:.1f}"/></clipPath></defs>'
            f'<g fill="none" stroke-width="{sw:.1f}" class="i">'
            f'<path d="{Q}" mask="url(#gq)"/><path d="{QT}" mask="url(#gq)"/><path d="{G}"/>'
            f'<path d="{w}" clip-path="url(#wc)" stroke-linejoin="miter" stroke-miterlimit="10"/></g></svg>')

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    open(f"{out}/gqw-logo.svg", "w").write(mark())
    open(f"{out}/gqw-logo-clean.svg", "w").write(mark(grid=False, tag=False))
    open(f"{out}/gqw-logo-name.svg", "w").write(mark(grid=False, tag="name"))
    open(f"{out}/gqw-favicon.svg", "w").write(favicon())
