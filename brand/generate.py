"""Generates the GQW mark. G sits on top of Q; a paper-coloured halo around the G cuts the Q where they overlap,
and the Q is hidden entirely inside the G's footprint."""
import math, sys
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
    halo = f'fill="none" stroke="{paper}" stroke-width="{SW+2*GAP}"'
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
          f'<path d="{G}" {halo}/>', f'<path d="{G}" {ink}/>']
    if w: s.append(f'<path d="{W}" {ink} clip-path="url(#wc)" stroke-linejoin="miter" stroke-miterlimit="10"/>')
    if tag:
        s.append(f'<g fill="{INK}" font-family="Oswald, Helvetica, Arial, sans-serif" text-anchor="middle">'
                 f'<text x="{width/2}" y="285" font-size="22" letter-spacing="8">GREG QUINLAN WORK</text>'
                 f'<text x="{width/2}" y="315" font-size="13" letter-spacing="5" fill="#5f5b52">SYSTEMS · SOCIAL · SPATIAL</text></g>')
    s.append('</svg>')
    return "\n".join(s)

def favicon(sw=SW*1.6, gap=GAP*1.3, qx=GX+122):
    """No tile: ink GQ on transparent, heavier stroke for 16-32px, light ink when the browser is dark."""
    q = f"M{qx-R} {CY} a{R} {R} 0 1 0 {2*R} 0 a{R} {R} 0 1 0 {-2*R} 0Z"
    tail = lambda r: (qx + r*math.cos(math.radians(45)), CY + r*math.sin(math.radians(45)))
    qt = f"M{f(tail(R-6))} L{f(tail(R+44))}"
    x0, y0 = GX - R - sw/2, CY - R - sw/2
    x1 = qx + R + sw/2
    size = x1 - x0                       # square viewBox sized to the width, letters vertically centred
    vy = CY - size/2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {vy:.1f} {size:.1f} {size:.1f}">'
            f'<style>.i{{stroke:{INK}}}@media (prefers-color-scheme:dark){{.i{{stroke:{PAPER}}}}}</style>'
            f'<defs><mask id="gq" maskUnits="userSpaceOnUse" x="-500" y="-500" width="1500" height="1500">'
            f'<rect x="-500" y="-500" width="1500" height="1500" fill="#fff"/>'
            f'<circle cx="{GX}" cy="{CY}" r="{R+sw/2+gap}" fill="#000"/></mask></defs>'
            f'<g fill="none" stroke-width="{sw:.1f}" class="i">'
            f'<path d="{q}" mask="url(#gq)"/><path d="{qt}" mask="url(#gq)"/><path d="{G}"/></g></svg>')

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    open(f"{out}/gqw-logo.svg", "w").write(mark())
    open(f"{out}/gqw-logo-clean.svg", "w").write(mark(grid=False, tag=False))
    open(f"{out}/gq-favicon.svg", "w").write(favicon())
