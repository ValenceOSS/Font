"""Outline primitives.

Every primitive emits the same number and type of points whatever its
dimensions are. That is what keeps the Light and Bold masters interpolable:
never branch on weight when deciding *which* points to draw.
"""
from math import hypot

K = 0.575  # curve tension: 0.552 is a circle, higher is squarer


def lerp(a, b, t):
    return a + (b - a) * t


def _unit(x, y):
    n = hypot(x, y)
    return x / n, y / n


def bend(a, b, k):
    """Handle lengths as a share of the way to where the two tangents (x, y, dx, dy) meet.

    Projecting on the chord, as strokes do by default, only suits right-angle turns; on a
    sloped spine it overshoots and leaves a corner in the shoulder.
    """
    cross = a[2] * b[3] - a[3] * b[2]
    x, y = b[0] - a[0], b[1] - a[1]
    return k * abs((x * b[3] - y * b[2]) / cross), k * abs((x * a[3] - y * a[2]) / cross)


class Glyph:
    """A list of contours; each contour is a list of segments.

    ('m', p) opens a contour, ('l', p) is a line, ('c', c1, c2, p) a cubic.
    """

    def __init__(self):
        self.contours = []
        self.anchors = {}

    # -- raw contours -------------------------------------------------
    def add(self, segs, hole=False):
        if (_area(segs) < 0) != hole:
            segs = _reverse(segs)
        self.contours.append((segs, hole))
        return self

    def poly(self, *pts, hole=False):
        return self.add([("m", pts[0])] + [("l", p) for p in pts[1:]], hole)

    def rect(self, x0, y0, x1, y1):
        return self.poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))

    def trap(self, x0, y0, w0, x1, y1, w1=None):
        """Diagonal with horizontal cuts. x0/x1 are left edges at y0/y1."""
        w1 = w0 if w1 is None else w1
        return self.poly((x0, y0), (x0 + w0, y0), (x1 + w1, y1), (x1, y1))

    def oval(self, x0, y0, x1, y1, hole=False, k=K):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        p = Path(x1, cy).vh(cx, y1, k).hv(x0, cy, k).vh(cx, y0, k).hv(x1, cy, k)
        return self.add(p.segs, hole)

    def ring(self, x0, y0, x1, y1, v, h, k=K):
        self.oval(x0, y0, x1, y1, k=k)
        return self.oval(x0 + v, y0 + h, x1 - v, y1 - h, hole=True, k=k)

    # -- strokes ------------------------------------------------------
    def stroke(self, nodes, v, h, k=K):
        """Expand a centre line. v / h are the thickness of vertical / horizontal parts.

        Each node is (x, y, dx, dy[, options]); (dx, dy) is the travel
        direction. Options: cut='h'|'v' squares a terminal to an axis,
        w= overrides thickness there, line=True draws a straight segment
        *to* this node, bend=True sizes handles for a sloped spine, k= overrides tension of the segment to this node.
        """
        left, right = [], []
        for n in nodes:
            x, y, dx, dy = n[:4]
            o = n[4] if len(n) > 4 else {}
            dx, dy = _unit(dx, dy)
            nx, ny = -dy, dx
            if o.get("cut") == "h":
                ox, oy = (1 if nx > 0 else -1) * o.get("w", v) / 2, 0
            elif o.get("cut") == "v":
                ox, oy = 0, (1 if ny > 0 else -1) * o.get("w", h) / 2
            else:
                s = o.get("s", 1)
                ox, oy = nx * v / 2 * s, ny * h / 2 * s
            left.append((x + ox, y + oy, dx, dy, o))
            right.append((x - ox, y - oy, dx, dy, o))

        def side(pts, back):
            segs = []
            seq = list(zip(pts, pts[1:]))
            for a, b in reversed(seq) if back else seq:
                o = b[4]
                chord = (b[0] - a[0], b[1] - a[1])
                kk = o.get("k", k)
                la = kk * abs(chord[0] * a[2] + chord[1] * a[3])
                lb = kk * abs(chord[0] * b[2] + chord[1] * b[3])
                if o.get("bend"):
                    la, lb = bend(a, b, kk)
                c1 = (a[0] + a[2] * la, a[1] + a[3] * la)
                c2 = (b[0] - b[2] * lb, b[1] - b[3] * lb)
                if back:
                    segs.append(("l", a[:2]) if o.get("line") else ("c", c2, c1, a[:2]))
                else:
                    segs.append(("l", b[:2]) if o.get("line") else ("c", c1, c2, b[:2]))
            return segs

        return self.add(
            [("m", left[0][:2])] + side(left, False)
            + [("l", right[-1][:2])] + side(right, True)
        )

    # -- composition --------------------------------------------------
    def map(self, f):
        out = Glyph()
        for segs, hole in self.contours:
            out.add([(s[0],) + tuple(f(*p) for p in s[1:]) for s in segs], hole)
        out.anchors = {n: f(*p) for n, p in self.anchors.items()}
        return out

    def shift(self, dx, dy=0):
        return self.map(lambda x, y: (x + dx, y + dy))

    def flip(self, w):
        return self.map(lambda x, y: (w - x, y))

    def turn(self, w, h):
        return self.map(lambda x, y: (w - x, h - y))

    def scale(self, sx, sy=None):
        sy = sx if sy is None else sy
        return self.map(lambda x, y: (x * sx, y * sy))

    def join(self, other, dx=0, dy=0):
        self.contours += other.shift(dx, dy).contours
        return self

    def bounds(self):
        xs, ys = [], []
        for poly in self.flatten():
            for x, y in poly:
                xs.append(x)
                ys.append(y)
        return min(xs), min(ys), max(xs), max(ys)

    def flatten(self, n=10):
        out = []
        for segs, _ in self.contours:
            pts = []
            for s in segs:
                if s[0] == "c":
                    p0 = pts[-1]
                    for i in range(1, n + 1):
                        t = i / n
                        u = 1 - t
                        pts.append(tuple(
                            u**3 * p0[j] + 3 * u * u * t * s[1][j]
                            + 3 * u * t * t * s[2][j] + t**3 * s[3][j] for j in (0, 1)))
                else:
                    pts.append(s[1])
            out.append(pts)
        return out


class Path:
    """Freeform contour builder for joins that a constant stroke cannot describe."""

    def __init__(self, x, y):
        self.segs = [("m", (x, y))]
        self.p = (x, y)

    def l(self, x, y):
        self.segs.append(("l", (x, y)))
        self.p = (x, y)
        return self

    def c(self, x1, y1, x2, y2, x, y):
        self.segs.append(("c", (x1, y1), (x2, y2), (x, y)))
        self.p = (x, y)
        return self

    def hv(self, x, y, k=K):
        """Leave horizontally, arrive vertically."""
        a, b = self.p
        return self.c(a + (x - a) * k, b, x, y + (b - y) * k, x, y)

    def vh(self, x, y, k=K):
        """Leave vertically, arrive horizontally."""
        a, b = self.p
        return self.c(a, b + (y - b) * k, x + (a - x) * k, y, x, y)


def _area(segs):
    pts = [p for s in segs for p in s[1:]]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2


def _reverse(segs):
    ends = [s[-1] for s in segs]
    out = [("m", ends[-1])]
    for i in range(len(segs) - 1, 0, -1):
        s = segs[i]
        out.append(("c", s[2], s[1], ends[i - 1]) if s[0] == "c" else ("l", ends[i - 1]))
    return out
