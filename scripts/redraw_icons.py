"""Draw the STL icons that are defined in code (concrete-object style, see ICON-STYLE-GUIDE.md). Keeps each file's title and tags.

Usage: python scripts/redraw_icons.py <Roboto-Bold.ttf> custom-icons   (Roboto Bold from Google Fonts)
"""
"""
import math, os, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT, OUT = sys.argv[1], sys.argv[2]
font = TTFont(FONT)
glyphs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font['hmtx']
CAP = font['OS/2'].sCapHeight


def n(v):
    return f'{round(v, 2):g}'

def p(d, extra=''):
    return f'<path d="{d}"{extra}/>'

def circ(cx, cy, r):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"/>'

def dot(cx, cy, r=.75):
    return f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="currentColor" stroke="none"/>'

def rect(x, y, w, h, rx=1):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(rx)}"/>'

def mast(cx, top, h, w, waves=True, wr=3.2):
    """Style-guide mast: node r1, legs, base overhanging .5, waves at +-35 degrees."""
    y1, yb = top + 1, top + 1 + h
    s = circ(cx, top, 1) + p(f'M{n(cx)} {n(y1)}L{n(cx-w)} {n(yb)}M{n(cx)} {n(y1)}L{n(cx+w)} {n(yb)}M{n(cx-w-.5)} {n(yb)}h{n(2*w+1)}')
    if waves:
        dx, dy = wr * .819, wr * .574
        s += p(f'M{n(cx-dx)} {n(top-dy)}a{n(wr)} {n(wr)} 0 0 0 0 {n(2*dy)}M{n(cx+dx)} {n(top-dy)}a{n(wr)} {n(wr)} 0 0 1 0 {n(2*dy)}')
    return s

def mast_on(cx, top, base_y, w, wr=3.2):
    """Mast standing on something: no base line, legs end at base_y."""
    dx, dy = wr * .819, wr * .574
    return (circ(cx, top, 1) + p(f'M{n(cx)} {n(top+1)}L{n(cx-w)} {n(base_y)}M{n(cx)} {n(top+1)}L{n(cx+w)} {n(base_y)}')
            + p(f'M{n(cx-dx)} {n(top-dy)}a{n(wr)} {n(wr)} 0 0 0 0 {n(2*dy)}M{n(cx+dx)} {n(top-dy)}a{n(wr)} {n(wr)} 0 0 1 0 {n(2*dy)}'))

def cloud(x, y):
    return f'<g transform="translate({n(x)} {n(y)})">' + p('M3.5 8a3 3 0 0 1-.3-5.98A4 4 0 0 1 10.6 3.2 2.4 2.4 0 0 1 10.5 8z') + '</g>'

def small_cloud(x, y):
    return f'<g transform="translate({n(x)} {n(y)})">' + p('M2.63 6a2.25 2.25 0 0 1-.23-4.49A3 3 0 0 1 7.95 2.4 1.8 1.8 0 0 1 7.88 6z') + '</g>'

def phone(x, y, w, h):
    return rect(x, y, w, h, 1.25) + p(f'M{n(x+w/2-.75)} {n(y+h-2.25)}h1.5')

def house(x, y, w, h):
    r = h * .4
    return p(f'M{n(x-1)} {n(y+r+1)}L{n(x+w/2)} {n(y)}l{n(w/2+1)} {n(r+1)}M{n(x+1)} {n(y+r)}V{n(y+h)}h{n(w-2)}V{n(y+r)}')

def person(cx, cy):
    return circ(cx, cy, 1.75) + p(f'M{n(cx-3.5)} {n(cy+8)}v-.5a3.5 3.5 0 0 1 7 0v.5')

def chat(x, y, w, h):
    return p(f'M{n(x+1.5)} {n(y)}h{n(w-3)}a1.5 1.5 0 0 1 1.5 1.5v{n(h-3)}a1.5 1.5 0 0 1-1.5 1.5H{n(x+4)}l-2.5 2.5v-2.5H{n(x+1.5)}a1.5 1.5 0 0 1-1.5-1.5v-{n(h-3)}A1.5 1.5 0 0 1 {n(x+1.5)} {n(y)}z')

def nodes(points, links, r=1.5):
    s = ''.join(circ(x, y, r) for x, y in points)
    d = ''
    for a, b in links:
        (x1, y1), (x2, y2) = points[a], points[b]
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        d += f'M{n(x1+ux*r)} {n(y1+uy*r)}L{n(x2-ux*r)} {n(y2-uy*r)}'
    return s + p(d)

def text(t, cx, cy, cap):
    """Roboto Bold outlines, filled, centred on (cx, cy)."""
    scale = cap / CAP
    x, xmin, xmax, placed = 0, None, None, []
    for ch in t:
        name = cmap[ord(ch)]
        bp = BoundsPen(glyphs); glyphs[name].draw(bp)
        if bp.bounds:
            xmin = bp.bounds[0] + x if xmin is None else min(xmin, bp.bounds[0] + x)
            xmax = bp.bounds[2] + x if xmax is None else max(xmax, bp.bounds[2] + x)
        placed.append((name, x)); x += hmtx[name][0]
    left = cx - (xmax - xmin) * scale / 2 - xmin * scale
    pen = SVGPathPen(glyphs, ntos=lambda v: f'{round(v, 2):g}')
    for name, gx in placed:
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, left + gx * scale, cy + cap / 2)))
    return f'<path d="{pen.getCommands()}" fill="currentColor" stroke="none"/>'

RING = p('M20.5 9A9 9 0 0 0 4.3 7.2M3.5 15a9 9 0 0 0 16.2 1.8M4 3.5v3.9h3.9M20 20.5v-3.9h-3.9')

BODIES = {
    'capex': p('M7.5 2.5L3 5M7.5 2.5L21 5M3 5h18M6 5v16M9 5v16M6 9h3M6 13h3M6 17h3M4 21h7M16.5 5v6.5')
             + circ(16.5, 14.5, 3) + p('M16.5 13.75v1.5'),
    'roadmap': p('M12 21V3M9 21h6M12 5h7l2 2-2 2h-7M12 11.5H5l-2 2 2 2h7'),
    'techco': mast_on(12, 4, 10.5, 2.5) + p('M4 10.5h16v8H4zM4 18.5L2.5 21h19L20 18.5')
              + p('M10.25 12.75l-1.75 1.75 1.75 1.75M13.75 12.75l1.75 1.75-1.75 1.75'),
    'monetisation': p('M9 3h6l-1.5 3.25h-3zM10.5 6.25C6.5 8.5 4.5 12 4.5 15.5a5.5 5.5 0 0 0 5.5 5.5h4a5.5 5.5 0 0 0 5.5-5.5c0-3.5-2-7-6-9.25')
                    + text('£', 12, 15.25, 6),
    'wholesale': p('M3 21V9l9-5.5 9 5.5v12M7 21v-8h10v8M7 15.5h10M7 18.25h10M2 21h20'),
    'servco': p('M5 14v-2a7 7 0 0 1 14 0v2') + rect(3.5, 13.5, 3, 5.5, 1.25) + rect(17.5, 13.5, 3, 5.5, 1.25)
              + p('M19 19v.25a2.25 2.25 0 0 1-2.25 2.25H14') + dot(12.75, 21.5, 1),
    'platform': rect(5.5, 2, 13, 20, 2) + rect(8, 5, 2.75, 2.75, .6) + rect(13.25, 5, 2.75, 2.75, .6)
                + rect(8, 10.25, 2.75, 2.75, .6) + rect(13.25, 10.25, 2.75, 2.75, .6) + p('M11.25 18.5h1.5'),
    'payments': rect(2, 6, 13, 11, 2) + p('M2 9.5h13') + rect(4.5, 12, 3, 2.5, .5)
                + p('M17.5 9.25a3.5 3.5 0 0 1 0 4.5M20 7.5a6.5 6.5 0 0 1 0 8'),
    'partner-ecosystem': p('M2.5 6h8v4a2 2 0 1 1 0 4v4h-8z') + p('M14.5 6h7v12h-7v-4a2 2 0 1 0 0-4z'),
    'organisational-change': RING + circ(12, 8.75, 1.75) + p('M8.5 16.75v-.25a3.5 3.5 0 0 1 7 0v.25'),
    'churn': circ(9, 7.5, 3.5) + p('M2.5 21v-1.5a4 4 0 0 1 4-4h5a4 4 0 0 1 4 4V21') + p('M17.5 11h4.5'),
    '5g': mast(6.5, 6, 14, 3) + text('5G', 17, 14, 6),
    '6g': mast(6.5, 6, 14, 3) + text('6G', 17, 14, 6),
    'network-api': mast(17, 5, 15, 3) + rect(3, 11, 6, 5, 1.5) + p('M4.5 11V8.5M7.5 11V8.5M6 16v1a2 2 0 0 0 2 2h6.4'),
    'operator': p('M6.5 2.5h7.5l4 4v13a1.5 1.5 0 0 1-1.5 1.5h-10A1.5 1.5 0 0 1 5 19.5V4A1.5 1.5 0 0 1 6.5 2.5z')
                + circ(11.5, 9.5, 1) + p('M11.5 10.5L9 17.5M11.5 10.5L14 17.5M8.5 17.5h6')
                + p('M8.88 7.66a3.2 3.2 0 0 0 0 3.68M14.12 7.66a3.2 3.2 0 0 1 0 3.68'),
    'telco-cloud': mast_on(12, 4.5, 11, 2.5) + rect(5, 11, 14, 10.5, 1.5) + p('M5 16.25h14')
                   + dot(7.5, 13.6, .6) + dot(7.5, 18.9, .6),
    'sovereign-cloud': cloud(1.5, 3) + rect(15, 14, 6.5, 6, 1) + p('M16.5 14v-1.75a1.75 1.75 0 0 1 3.5 0V14') + dot(18.25, 17, .9),
    'multi-cloud': small_cloud(2, 3.5) + small_cloud(12, 14) + p('M6.5 12v3a2 2 0 0 0 2 2H10M8.5 15.5L10 17l-1.5 1.5M17.5 10.75V9a2 2 0 0 0-2-2H14M15.5 5.5L14 7l1.5 1.5'),
    'fixed-mobile-convergence': p('M2 11.5L12 3l10 8.5M4 10v11h16V10') + phone(9, 11, 6, 8.5),
    'ftth': p('M1.75 11.25L8 5l6.25 6.25M3 10V21h10V10M6.5 21v-4.5h3V21') + p('M13 17h5') + rect(18, 13, 4, 8, 1) + p('M19.5 15.5h1'),
    'intent-based-networking': chat(2, 3, 20, 15) + nodes([(12, 6.75), (8, 13), (16, 13)], [(0, 1), (0, 2), (1, 2)], 1.3),
    'low-latency': circ(14.5, 13, 6.5) + p('M12.5 3h4M14.5 3v3.5M14.5 13l3-3M2 10h3M1.75 13h3.25M2 16h3'),
    'massive-mimo': rect(6, 2.5, 12, 10.5, 1.5)
                    + ''.join(dot(x, y, .6) for x in (8.5, 12, 15.5) for y in (5, 7.75, 10.5))
                    + p('M12 13v8M9 21h6'),
    'beamforming': mast(5, 8, 12, 2.5, waves=False) + p('M8.24 6.69a3.5 3.5 0 0 1 0 2.62M10.33 5.84a5.75 5.75 0 0 1 0 4.32M12.42 5a8 8 0 0 1 0 6') + phone(15.5, 3, 6, 10),
    'coverage': mast_on(12, 4, 14, 2.5) + p('M2 15l5-2 5 2 5-2 5 2v6l-5-2-5 2-5-2-5 2zM7 13v6M17 13v6'),
    'rack-density': rect(3.5, 2.5, 10, 19, 1.5) + p('M3.5 6.3h10M3.5 10.1h10M3.5 13.9h10M3.5 17.7h10') + ''.join(dot(5.5, y, .5) for y in (4.4, 8.2, 12, 15.8, 19.6)) + p('M18.25 15V4.75a1.25 1.25 0 0 1 2.5 0V15a2.5 2.5 0 1 1-2.5 0z') + dot(19.5, 17.17, 1),
    'cloud-gaming': p('M7 12h10a4.5 4.5 0 0 1 4.5 4.5V18a3 3 0 0 1-5.4 1.8L15 18.5H9l-1.1 1.3A3 3 0 0 1 2.5 18v-1.5A4.5 4.5 0 0 1 7 12z') + p('M7 14.25v2.5M5.75 15.5h2.5') + dot(17.5, 14.75, .75) + dot(16, 16.25, .75) + p('M8 5.5a5.66 5.66 0 0 1 8 0M10 7.75a2.83 2.83 0 0 1 4 0') + dot(12, 9.75, .75),
    'mining': p('M5 16v-1a7 7 0 0 1 14 0v1M3.5 16h17a1 1 0 0 1 1 1v.5a1 1 0 0 1-1 1h-17a1 1 0 0 1-1-1V17a1 1 0 0 1 1-1z')
              + circ(12, 12, 1.5),
    'connected-health': rect(2.5, 3, 12, 18, 1.25) + p('M7.75 18.75h1.5') + p('M5 12h1.5l1.25-2.5 1.5 5 1.25-2.5H12') + p('M17 7a2.5 2.5 0 0 1 2.5 2.5M17 4.5a5 5 0 0 1 5 5'),
    'heat-reuse': RING + '<g transform="translate(12 12) scale(.55) translate(-12 -11.35)">' + p('M12 10.941c2.333-3.308.167-7.823-1-8.941c0 3.395-2.235 5.299-3.667 6.706c-1.43 1.408-2.333 3.621-2.333 5.588c0 3.704 3.134 6.706 7 6.706s7-3.002 7-6.706c0-1.712-1.232-4.403-2.333-5.588c-2.084 3.353-3.257 3.353-4.667 2.235', ' stroke-width="2.73"') + '</g>',
    'agritech': p('M10 21V12M10 16c-3.5 0-5.5-2.5-5.5-6 3.5 0 5.5 2.5 5.5 6zM10 14c0-3 1.75-5.25 4.75-5.25 0 3-1.75 5.25-4.75 5.25zM4 21h12') + p('M17.5 9.75a2.25 2.25 0 0 1 2.25 2.25M17.5 7.5a4.5 4.5 0 0 1 4.5 4.5'),
    'arpu': circ(8, 4, 1.75) + p('M4.5 12v-.5a3.5 3.5 0 0 1 7 0v.5') + circ(17.5, 15.5, 3.5) + p('M17.5 14.28v2.45') + p('M15 5h5M17.5 2.5V8'),
    'customer-research': circ(8, 4, 1.75) + p('M4.5 12v-.5a3.5 3.5 0 0 1 7 0v.5') + circ(17, 15, 3.5) + p('M19.5 17.5l2.5 2.5'),
    'digital-identity': rect(2, 5, 20, 14, 2) + circ(8, 9.5, 1.75) + p('M4.8 16.5a3.2 3.2 0 0 1 6.4 0M14 9.5h5M14 12.5h5M14 15.5h3'),
    'expert-network': circ(12, 4, 1.75) + p('M8.5 12v-.5a3.5 3.5 0 0 1 7 0v.5') + circ(4.5, 17.5, 1.8) + circ(19.5, 17.5, 1.8) + circ(12, 19.5, 1.8) + p('M9.5 13.75l-3.56 2.67M14.5 13.75l3.56 2.67M12 13.75v3.95'),
    'smb': p('M3 21V9h9M12 21V13.5h9v7.5M2 21h20M6 12h3M6 15h3M15 17h3') + circ(18, 3.5, 1.5) + p('M15 11v-.5a3 3 0 0 1 6 0v.5'),
    'benchmarking': p('M3 21h18M5 21v-8h4v8M10 21V9.5h4v11.5M15 21v-5h4v5') + p('M12 2l.8 1.6 1.7.2-1.2 1.2.3 1.7-1.6-.8-1.6.8.3-1.7-1.2-1.2 1.7-.2z'),
    'connected-car': p('M5 17H3.5v-4.5l2-5h9l4 5h1a1.5 1.5 0 0 1 1.5 1.5v3h-1.5M15 17H9M3.5 12.5h16M10 7.5v5') + circ(7, 17, 2) + circ(17, 17, 2) + p('M17 5a2 2 0 0 1 2 2M17 2.8a4.2 4.2 0 0 1 4.2 4.2'),
    'logistics': p('M4 17.5H2.5V6h11v11.5M8 17.5h7M13.5 9h4l3.5 4v4.5H19') + circ(6, 17.5, 2) + circ(17, 17.5, 2) + p('M9.3 10.5a1.8 1.8 0 1 0-3.6 0c0 1.4 1.8 3 1.8 3s1.8-1.6 1.8-3z'),
    'data-sovereignty': p('M2.5 6c0-1.4 2.5-2.5 5.5-2.5s5.5 1.1 5.5 2.5-2.5 2.5-5.5 2.5-5.5-1.1-5.5-2.5zM2.5 6v12c0 1.4 2.5 2.5 5.5 2.5s5.5-1.1 5.5-2.5V6M2.5 12c0 1.4 2.5 2.5 5.5 2.5s5.5-1.1 5.5-2.5') + p('M17 21V3.5M15 21h4M17 4h4.5l-1.5 2.25 1.5 2.25H17'),
    'digital-twin': p('M6.5 9.5l4.25 2.4v4.9l-4.25 2.4-4.25-2.4v-4.9zM2.25 11.9l4.25 2.4 4.25-2.4M6.5 14.3v4.9') + p('M17.5 4.5l4.25 2.4v4.9l-4.25 2.4-4.25-2.4V6.9zM13.25 6.9l4.25 2.4 4.25-2.4M17.5 9.3v4.9', ' stroke-dasharray="2 2.5"'),
    'fwa': p('M3 15L12 8l9 7M5 13.5V21h14v-7.5M10.5 21v-4.5h3V21') + circ(12, 4, 1) + p('M12 5v3') + p('M9.38 2.16a3.2 3.2 0 0 0 0 3.68M14.62 2.16a3.2 3.2 0 0 1 0 3.68'),
    'gpu-cluster': rect(2, 6.5, 20, 11, 1.5) + circ(7.5, 12, 3.25) + circ(16.5, 12, 3.25) + dot(7.5, 12, 1) + dot(16.5, 12, 1) + p('M6 17.5V20h10v-2.5'),
    'hybrid-cloud': cloud(1.5, 2) + rect(13, 13, 9, 8.5, 1) + p('M13 17.25h9') + dot(15, 15.1, .6) + dot(15, 19.4, .6) + p('M8.5 10v5h4.5'),
    'hyperscale-data-centre': rect(2, 9, 20, 12, 1) + p('M4.5 9V6.5a.5.5 0 0 1 .5-.5h2a.5.5 0 0 1 .5.5V9M10.5 9V6.5a.5.5 0 0 1 .5-.5h2a.5.5 0 0 1 .5.5V9M16.5 9V6.5a.5.5 0 0 1 .5-.5h2a.5.5 0 0 1 .5.5V9') + p('M6 12v6M10 12v6M14 12v6M18 12v6'),
    'interconnection': rect(2.5, 4, 6, 16, 1) + rect(15.5, 4, 6, 16, 1) + p('M2.5 9.3h6M2.5 14.6h6M15.5 9.3h6M15.5 14.6h6') + p('M8.5 7h7M8.5 17h7'),
    'mmwave': mast(6, 5, 15, 2.5) + p('M11 12q1-2.5 2 0t2 0t2 0t2 0t2 0'),
    'network-slicing': rect(2, 3, 20, 18, 4) + p('M2 9h20M2 15h20') + p('M6 6h9M14 5.25l1 .75-1 .75') + p('M6 12h6M11 11.25l1 .75-1 .75') + p('M6 18h11M16 17.25l1 .75-1 .75'),
    'neural-network': nodes([(4.5, 5), (4.5, 12), (4.5, 19), (12, 8.5), (12, 15.5), (19.5, 12)], [(0, 3), (1, 3), (1, 4), (2, 4), (3, 5), (4, 5)], 1.75),
    'rural-connectivity': p('M2 20.5h20M2.5 20.5l4.5-7 3 4.25 2.5-3 1.5 5.75') + mast_on(18.5, 7, 20.5, 2),
    'spectrum-sharing': p('M2 8c2-3 4-3 6 0s4 3 6 0 4-3 6 0') + p('M2 16c2 3 4 3 6 0s4-3 6 0 4 3 6 0'),
    'subsea-cable': p('M2 5c1.5-1.3 3-1.3 4.5 0s3 1.3 4.5 0 3-1.3 4.5 0 3 1.3 4.5 0') + p('M2 14h7.5M14.5 14H22') + rect(9.5, 12.5, 5, 3, 1.5) + p('M2 20c3.3-1.6 6.7-1.6 10 0s6.7 1.6 10 0'),
}

for name, body in BODIES.items():
    path = os.path.join(OUT, name + '.svg')
    head = re.match(r'(?s)(<svg[^>]*>)', open(path, encoding='utf-8').read()).group(1)
    open(path, 'w', encoding='utf-8', newline='\n').write(head + '\n  ' + body + '\n</svg>\n')
print('redrew', len(BODIES))
