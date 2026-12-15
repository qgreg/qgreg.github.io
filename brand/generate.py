import math, sys
R, SW = 89, 22           # centerline radius, stroke weight (outer r = 100)
GX, QX, CY = 130, 250, 130
INK, PAPER, GRID = "#1c1c1a", "#f4f1ea", "#a8a397"
def pt(cx, a, r=R): return (cx + r*math.cos(math.radians(a)), CY + r*math.sin(math.radians(a)))
def f(p): return f"{p[0]:.1f} {p[1]:.1f}"

# G: arc opens upper-right (mouth from -55deg to 0deg); bar runs in and fuses into the Q's bowl
# shared-stroke ligature: G arc runs from its mouth round to where it meets the Q bowl;
# the Q's left side doubles as the G's spine, with the G's bar coming off it.
g0, g1 = pt(GX, -64), pt(GX, 50)
G = f"M{f(g0)} A{R} {R} 0 1 0 {f(g1)}"
GB = f"M{QX-R} {CY} L{GX-12} {CY}"
# Q: full circle + tail
Q = f"M{QX-R} {CY} a{R} {R} 0 1 0 {2*R} 0 a{R} {R} 0 1 0 {-2*R} 0Z"
t0, t1 = pt(QX, 45, R-38), pt(QX, 45, R+48)
QT = f"M{f(t0)} L{f(t1)}"
# W: same weight, cap height matched to circle (30..230)
top, bot = CY-R, CY+R
def ext(a,b,k=1.6): return (a[0]+(a[0]-b[0])*k*0.25, a[1]+(a[1]-b[1])*k*0.25)
WP = [(372+SW/2,top-SW/2),(426,bot+SW/2),(476,top+56),(526,bot+SW/2),(580-SW/2,top-SW/2)]
WP = [ext(WP[0],WP[1])] + WP[1:-1] + [ext(WP[-1],WP[-2])]
W = "M" + " L".join(f(p) for p in WP)
# crossing of Q bowl with G bowl at bottom (G passes over Q here -> weave)
dx = (QX-GX)/2; dy = math.sqrt(R*R-dx*dx); bx, by = GX+dx, CY+dy

def mark(grid=True, tag=True, w=True):
    width = 620 if w else 380
    H = 330 if tag else 260
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {H}" role="img" aria-label="GQW — Greg Quinlan Work">',
         '<title>GQW — Greg Quinlan Work</title>',
         f'<defs><clipPath id="wc"><rect x="0" y="{CY-R-SW/2}" width="{width}" height="{2*R+SW}"/></clipPath><clipPath id="x"><circle cx="{bx:.1f}" cy="{by:.1f}" r="34"/></clipPath></defs>']
    if grid:
        g = [f'<g fill="none" stroke="{GRID}" stroke-width="0.75" opacity=".8">',
             f'<line x1="10" y1="{top}" x2="{width-10}" y2="{top}"/>',
             f'<line x1="10" y1="{bot}" x2="{width-10}" y2="{bot}"/>',
             f'<line x1="10" y1="{CY}" x2="{width-10}" y2="{CY}" stroke-dasharray="6 4 1 4"/>',
             f'<circle cx="{GX}" cy="{CY}" r="{R+SW/2}"/><circle cx="{QX}" cy="{CY}" r="{R+SW/2}"/>',
             f'<line x1="{GX}" y1="15" x2="{GX}" y2="245"/><line x1="{QX}" y1="15" x2="{QX}" y2="245"/>',
             f'<line x1="{GX-75}" y1="{CY-75}" x2="{QX+75}" y2="{CY+75}" opacity=".6"/>',
             f'<line x1="{GX-75}" y1="{CY+75}" x2="{QX+75}" y2="{CY-75}" opacity=".6"/>']
        if w: g += [f'<line x1="{x}" y1="15" x2="{x}" y2="245" opacity=".6"/>' for x in (372,476,580)]
        g.append('</g>'); s += g
    ink = f'fill="none" stroke="{INK}" stroke-width="{SW}"'
    halo = f'fill="none" stroke="{PAPER}" stroke-width="{SW+12}"'
    s += [f'<path d="{G}" {ink} stroke-linecap="butt" stroke-linejoin="miter"/>',
          f'<path d="{GB}" {ink}/>', f'<path d="{Q}" {ink}/>',
          f'<path d="{QT}" {halo} stroke-linecap="butt"/><path d="{QT}" {ink} stroke-linecap="butt"/>']
    if w: s.append(f'<path d="{W}" {ink} clip-path="url(#wc)" stroke-linejoin="miter" stroke-miterlimit="10"/>')
    if tag:
        s.append(f'<g fill="{INK}" font-family="Oswald, Helvetica, Arial, sans-serif" text-anchor="middle">'
                 f'<text x="{width/2}" y="285" font-size="22" letter-spacing="8">GREG QUINLAN WORK</text>'
                 f'<text x="{width/2}" y="315" font-size="13" letter-spacing="5" fill="#5f5b52">SYSTEMS · SPATIAL · SERVERLESS AI</text></g>')
    s.append('</svg>'); return "\n".join(s)

def favicon():
    # solid, no grid, no halo gaps that vanish at 16px: rounded-square tile with GQ in paper color
    sc = 0.74; ox = 256 - (QX+GX)/2*sc; oy = 256 - CY*sc - 6
    p = f'fill="none" stroke="{PAPER}" stroke-width="{SW*1.35}"'
    h = f'fill="none" stroke="{INK}" stroke-width="{SW*1.35+14}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="96" fill="{INK}"/>'
            f'<g transform="translate({ox:.1f} {oy:.1f}) scale({sc})">'
            f'<path d="{G}" {p}/><path d="{GB}" {p}/><path d="{Q}" {p}/>'
            f'<path d="{QT}" {h}/><path d="{QT}" {p}/></g></svg>')

out = sys.argv[1]
open(f"{out}/gqw-logo.svg","w").write(mark())
open(f"{out}/gqw-logo-clean.svg","w").write(mark(grid=False, tag=False))
open(f"{out}/gq-favicon.svg","w").write(favicon())
