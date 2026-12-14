# Draws public/art/eddies-left.svg and eddies-right.svg, the spirals of the background
# (src/styles/silver.css). Usage: python3 -I scripts/draw-eddies.py public/art
import math, sys, random

def pts_spiral(cx, cy, r0, growth, turns, rot, step=0.05):
    out, t, end = [], 0.0, turns * 2 * math.pi
    while t <= end:
        r = r0 * math.exp(growth * t)
        out.append((cx + r * math.cos(t + rot), cy + r * math.sin(t + rot)))
        t += step
    return out

def tail(pts, length, curl, n=40):
    # Continue from the spiral's last point along its tangent, bending gently.
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    out, x, y = [], x1, y1
    for i in range(n):
        a += curl / n
        x += math.cos(a) * length / n
        y += math.sin(a) * length / n
        out.append((x, y))
    return pts + out

def stroke(pts, color, w0, w1, op, blur):
    # Tapered: short overlapping segments whose width grows from w0 to w1.
    segs, n, k = [], len(pts), 4
    for i in range(0, n - 1, k):
        seg = pts[i:i + k + 1]
        f = i / max(1, n - 1)
        w = w0 + (w1 - w0) * f
        o = op * (0.35 + 0.65 * math.sin(math.pi * min(1, f * 1.15)) ** 0.6)
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in seg)
        segs.append(f'<path d="{d}" stroke="{color}" stroke-width="{w:.1f}" opacity="{o:.2f}"/>')
    return f'<g fill="none" stroke-linecap="round" filter="url(#{blur})">' + ''.join(segs) + '</g>'

INK = {'#3fb4cf': '#3d7f95', '#6f5cff': '#5a4fb0', '#5a66ff': '#4a55a8'}


def eddy(cx, cy, r0, growth, turns, rot, tl, curl, color, glow, scale=1.0):
    p = tail(pts_spiral(cx, cy, r0, growth, turns, rot), tl, curl)
    if LIGHT:
        # On paper: ink lines with a gold hairline beside them, no glow.
        return [stroke(p, INK.get(color, color), 0.6 * scale, 3.2 * scale, 0.55, 'n'), stroke(p, '#b8995a', 0.3 * scale, 1.0 * scale, 0.5, 'n')]
    return [stroke(p, color, 3 * scale, 34 * scale, 0.26, 'g'), stroke(p, color, 0.8 * scale, 4.5 * scale, 0.55, 's'),
            stroke(p, glow, 0.4 * scale, 1.4 * scale, 0.45, 'n')]

def ring(cx, cy, r, color, op, dots=0):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="1.2" opacity="{op}" filter="url(#s)"/>'
    for i in range(dots):
        a = 2 * math.pi * i / dots + 0.4
        s += f'<circle cx="{cx + r*math.cos(a):.1f}" cy="{cy + r*math.sin(a):.1f}" r="2.2" fill="{color}" opacity="{op*1.4:.2f}" filter="url(#s)"/>'
    return s

def svg(w, h, items):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            '<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>'
            '<filter id="s" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>'
            '<filter id="n" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="0.4"/></filter></defs>'
            + ''.join(items) + '</svg>')

def build(ring_color):
    left = []
    left += eddy(250, 790, 4, 0.15, 3.4, 0.3, 300, -2.2, '#3fb4cf', '#c9f3ff', 1.2)
    left += eddy(320, 270, 3, 0.16, 3.0, 3.6, 320, 1.9, '#6f5cff', '#e2dcff', 1.0)
    left.append(ring(200, 110, 34, ring_color, 0.32, 3))
    left.append(ring(200, 110, 22, ring_color, 0.22))
    right = []
    right += eddy(280, 330, 4, 0.155, 3.3, 2.9, 300, 2.0, '#5a66ff', '#dfe3ff', 1.2)
    right += eddy(210, 870, 3, 0.16, 2.9, 0.9, 240, -1.8, '#3fb4cf', '#c9f3ff', 0.95)
    right.append(ring(360, 640, 40, ring_color, 0.26, 4))
    right.append(ring(360, 640, 26, ring_color, 0.2))
    return left, right


for LIGHT, suffix, ring_color in ((False, '', '#c8d0ff'), (True, '-light', '#8a7440')):
    left, right = build(ring_color)
    open(f'{sys.argv[1]}/eddies-left{suffix}.svg', 'w').write(svg(560, 1100, left))
    open(f'{sys.argv[1]}/eddies-right{suffix}.svg', 'w').write(svg(520, 1100, right))
