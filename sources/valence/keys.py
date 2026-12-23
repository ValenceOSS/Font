"""Mac modifier keys: command, option and control.

Each is drawn on the cap height (0-700) as a line drawing of thickness t.
Mono draws them at the same proportions, scaled to fit one column.
"""
from math import hypot

from .geometry import Glyph
from .glyphs import CAP

LINE = dict(line=True)
NAMES = {"command": "⌘", "option": "⌥", "control": "⌃"}


def _offset(pts, d):
    """Shift an open polyline sideways by d with mitred corners."""
    out = []
    for i, (x, y) in enumerate(pts):
        dirs = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if a >= 0 and b < len(pts):
                (ax, ay), (bx, by) = pts[a], pts[b]
                k = hypot(bx - ax, by - ay)
                dirs.append(((bx - ax) / k, (by - ay) / k))
        (ux, uy), (vx, vy) = dirs[0], dirs[-1]
        mx, my = -(uy + vy), ux + vx
        s = d * 2 / (mx * mx + my * my)
        out.append((x + mx * s, y + my * s))
    return out


def pen(g, pts, t):
    return g.poly(*_offset(pts, t / 2), *reversed(_offset(pts, -t / 2)))


def keys(d):
    L, mono, out = d.L, d.style == "mono", {}
    base = L(52, 92) if not mono else L(48, 76)

    def put(name, draw, w):
        f = min(1, 548 / w) if mono else 1
        g = draw(w, base / f).map(lambda x, y: (x * f, 350 + (y - 350) * f))
        sb = L(48, 40) if not mono else 0
        out[name] = (g.shift(sb), w * f + 2 * sb)

    def command(w, t):
        r = w * L(.133, .131)               # centre-line radius of the loops
        a = t / 2 + 2 * r
        c = t / 2 + r
        loop = Glyph().stroke([(a, w / 2, 0, -1), (a, c, 0, -1, LINE), (c, t / 2, -1, 0), (t / 2, c, 0, 1),
                               (c, a, 1, 0), (w / 2, a, 1, 0, LINE)], t, t, .552)
        g = Glyph()
        for q in (loop, loop.flip(w), loop.turn(w, w), loop.map(lambda x, y: (x, w - y))):
            g.join(q)
        # carry the sides across the middle, where the four loops meet
        for x0, y0, x1, y1 in ((a - t / 2, c, a + t / 2, w - c), (w - a - t / 2, c, w - a + t / 2, w - c),
                               (c, a - t / 2, w - c, a + t / 2), (c, w - a - t / 2, w - c, w - a + t / 2)):
            g.rect(x0, y0, x1, y1)
        return g

    def option(w, t):
        hi, lo = 610 - t / 2, 90 + t / 2
        return pen(Glyph(), [(0, hi), (w * .33, hi), (w * .68, lo), (w, lo)], t).rect(w * .62, hi - t / 2, w, hi + t / 2)

    def control(w, t):
        return pen(Glyph(), [(t * .36, 240), (w / 2, 240 + w * .5), (w - t * .36, 240)], t)

    put("command", command, CAP)
    put("option", option, 720)
    put("control", control, 560)
    return out
