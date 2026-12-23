"""Valence glyph drawings.

`Design(t, style)` is one master: t=0 is Light, t=1 is Bold, style is
'sans', 'semi' or 'mono'. Each `g_*` method draws one glyph with its ink
between x=0 and x=w. Spacing lives in SPEC at the bottom of the file.
"""
from .geometry import Glyph, Path, bend, lerp

XH, CAP, ASC, DESC = 512, 700, 736, -192
MONO_ADVANCE = 600
TERM = dict(k=.525)  # segments that end in a cut terminal span less than a quadrant


def meet(p, d, q, e):
    """Intersection of the line p + s*d with q + u*e."""
    det = d[0] * -e[1] + e[0] * d[1]
    s = ((q[0] - p[0]) * -e[1] + e[0] * (q[1] - p[1])) / det
    return p[0] + s * d[0], p[1] + s * d[1]


class Design:
    def __init__(self, t, style="sans"):
        self.t, self.style = t, style
        self.slab = style != "sans"
        self.o = self.L(7, 8)      # overshoot, for round shapes only: flat ends sit on the line
        self.set_stem(1)

    def L(self, a, b):
        return lerp(a, b, self.t)

    def set_stem(self, f):
        """f < 1 thins the stems of crowded glyphs (m, w, @ ... in Mono)."""
        f = self.L(1 - (1 - f) * 0.45, f)
        L = self.L
        self.f = f
        self.v, self.h = L(61, 146) * f, L(54, 116) * (f + 1) / 2
        self.cv, self.ch = L(65, 153) * f, L(57, 129) * (f + 1) / 2

    # ---------------------------------------------------------------- parts
    def arch(self, g, xs, x1, v, join=None):
        """Shoulder of n h m u. `join` = (inset, drop) starts it on a previous shoulder instead of a stem."""
        L, X = self.L, XH
        inset, drop = join or (8, L(94, 64))
        top, x0, yj = X + self.o, xs - inset, X - drop
        xc, xi = lerp(xs, x1, L(.50, .475)), lerp(xs, x1 - v, L(.54, .55))
        yl, d = X * L(.44, .50), xc - x0
        p = Path(x0, yj)
        p.c(x0 + d * .27, yj + (top - yj) * .64, x0 + d * .60, top, xc, top)
        p.hv(x1, X * L(.645, .635)).l(x1, 0).l(x1 - v, 0).l(x1 - v, X * L(.635, .585))
        p.vh(xi, top - self.h * 1.02, .59).hv(xs, yl, .59).l(x0, yl)
        g.add(p.segs)

    def bowl(self, g, xs, x1, y0, y1, v, h):
        """Round bowl hanging off the right-hand side of a stem that ends at xs."""
        L = self.L
        n = L(94, 62)
        xc, ym = lerp(xs, x1, L(.45, .41)), (y0 + y1) / 2
        d = xc - xs
        p = Path(xs - 8, y1 - n)
        p.c(xs + d * .25, y1 - n * .37, xs + d * .58, y1, xc, y1)
        p.hv(x1, ym).vh(xc, y0)
        p.c(xs + d * .58, y0, xs + d * .25, y0 + n * .37, xs - 8, y0 + n)
        g.add(p.segs)
        g.oval(xs - L(1, 5), y0 + h, x1 - v, y1 - h, hole=True, k=.585)

    def cee(self, w, H, v, h, yt, yb):
        o, x = self.o, w * .515
        return Glyph().stroke([
            (w - v / 2, yt, -.16, 1, dict(cut="h", w=v)),
            (x, H + o - h / 2, -1, 0, TERM), (v / 2, H / 2, 0, -1), (x, -o + h / 2, 1, 0),
            (w - v / 2, yb, .16, 1, dict(cut="h", w=v, k=.525))], v, h)

    def ess(self, w, H, v, h, yt):
        """S: half an outline, turned about the centre, then narrowed on top."""
        o, L = self.o, self.L
        c, th, m = H / 2, h * L(1.03, 1.0), L(-.27, -.25)
        yu, yl = H * L(.735, .725), H * L(.268, .283)
        low = lambda x: (x, c - th / 2 + m * (x - w / 2))
        a, b = low(w * .43), low(w * .57)
        tl, tr = w * .02, v * .96
        half = []

        def cv(p, dp, q, dq, k=.58, spine=False):
            la = k * abs((q[0] - p[0]) * dp[0] + (q[1] - p[1]) * dp[1])
            lb = k * abs((q[0] - p[0]) * dq[0] + (q[1] - p[1]) * dq[1])
            if spine:
                la, lb = bend(p + dp, q + dq, k)
            half.append(("c", (p[0] + dp[0] * la, p[1] + dp[1] * la),
                         (q[0] - dq[0] * lb, q[1] - dq[1] * lb), q))
        r = (1 + m * m) ** .5
        d = (1 / r, m / r)
        s0, top = (w - tl, yt), (w / 2, H + o)
        cv(s0, (-.14, .99), top, (-1, 0), .525)
        cv(top, (-1, 0), (w * .015, yu), (0, -1))
        cv((w * .015, yu), (0, -1), a, d, .68, True)
        half.append(("l", b))
        cv(b, d, (w - v, yl), (0, -1), .68, True)
        bot = (w / 2, -o + h)
        cv((w - v, yl), (0, -1), bot, (-1, 0))
        cv(bot, (-1, 0), (tl + tr, H - yt), (-.2, .98), .525)
        half.append(("l", (tl, H - yt)))
        turn = [(s[0],) + tuple((w - x, H - y) for x, y in s[1:]) for s in half]
        g = Glyph().add([("m", s0)] + half + turn[:-1])
        q = L(.035, .04)
        return g.map(lambda x, y: (w / 2 + (x - w / 2) * (1 - q * max(0, min(1, y / H)) * 1.5), y))

    def slabs(self, g, x0, x1, y=0, h=None):
        h = h or self.h
        g.rect(x0, y, x1, y + h)

    def vee(self, w, H, hw, b):
        # both strokes share the same flat vertex, so their feet coincide exactly
        g, m, taper = Glyph(), w / 2, min(b / hw, .95)
        g.trap(m - b / 2, 0, hw * taper, 0, H, hw)
        g.trap(m + b / 2 - hw * taper, 0, hw * taper, w - hw, H, hw)
        return g

    def wuh(self, w, H, hw, b, bm, mid):
        g, q = Glyph(), hw * .88
        xa, xb, m = w * .275, w * .725, w / 2
        g.trap(xa - b / 2, 0, q, 0, H, hw)
        g.trap(xa + b / 2 - q, 0, q, m - bm / 2, H * mid, q)
        g.trap(xb - b / 2, 0, q, m + bm / 2 - q, H * mid, q)
        g.trap(xb + b / 2 - q, 0, q, w - hw, H, hw)
        return g

    def kay(self, w, H, A, v, hw, hl, yu, inset, s):
        g = Glyph().rect(0, 0, v, A)
        xr = w - inset
        m = (H - yu) / (xr - hw - v)
        yl = H - m * (xr - v)
        g.poly((v - 8, yu - 8 * m), (xr - hw, H), (xr, H), (v - 8, yl - 8 * m))
        e = hw * m * .25
        pa = meet((w - hl, 0), (-s, 1), (xr, H + e), (1, m))
        pb = meet((w, 0), (-s, 1), (xr, H + e), (1, m))
        g.poly((w - hl, 0), (w, 0), pb, pa)
        return g

    def zed(self, g, w, H, h, hz, inset):
        """Diagonal of z / Z with short vertical shoulders where it meets the bars."""
        e, x = self.L(3, 12), w - inset
        g.poly((0, h * .5), (0, h + e), (x - hz, H - h), (x - hz, H - h * .5),
               (x, H - h * .5), (x, H - h - e), (hz, h), (hz, h * .5))
        return g

    # ------------------------------------------------------------ lowercase
    def g_n(self, w):
        g = Glyph().rect(0, 0, self.v, XH)
        self.arch(g, self.v, w, self.v)
        return g

    def g_h(self, w):
        g = Glyph().rect(0, 0, self.v, ASC)
        self.arch(g, self.v, w, self.v)
        return g

    def g_u(self, w):
        return self.g_n(w).turn(w, XH)

    def g_m(self, w):
        v = self.v * .97
        g, m = Glyph().rect(0, 0, v, XH), (w + v) / 2
        self.arch(g, v, m, v)
        self.arch(g, m, w, v, (self.L(14, 30) * self.f, self.L(100, 84)))
        return g

    def g_r(self, w):
        L, v, X = self.L, self.v, XH
        x = 0
        if self.slab:
            x = w * L(.27, .235)
        g = Glyph().rect(x, 0, x + v, X)
        if self.slab:
            g.rect(w * .02, X - self.h, x + v / 2, X)
            self.slabs(g, 0, w * L(.80, .87))
        xs, top, yj = x + v, X, X - L(112, 84)
        d, hh = w - xs, L(60, 128)
        p = Path(xs - 8, yj)
        p.c(xs + d * .16, yj + (top - yj) * .62, xs + d * .5, top, xs + d * .82, top)
        p.l(w, top).l(w, top - hh)
        p.c(w - d * .1, top - hh, w - d * .14, top - hh, w - d * .22, top - hh)
        p.hv(xs, X * L(.42, .38)).l(xs - 8, X * L(.42, .38))
        g.add(p.segs)
        return g

    def g_b(self, w):
        g = Glyph().rect(0, 0, self.v, ASC)
        self.bowl(g, self.v, w, -self.o, XH + self.o, self.v, self.h)
        return g

    def g_p(self, w):
        g = Glyph().rect(0, DESC, self.v, XH)
        self.bowl(g, self.v, w, -self.o, XH + self.o, self.v, self.h)
        return g

    def g_d(self, w):
        return self.g_b(w).flip(w)

    def g_q(self, w):
        return self.g_p(w).flip(w)

    def g_g(self, w):
        L, v, h = self.L, self.v, self.h
        g = Glyph()
        self.bowl(g, v, w, L(12, 30), XH + self.o, v, h * L(1, .97))
        g = g.flip(w)
        g.stroke([(w - v / 2, XH, 0, -1), (w - v / 2, L(-22, 8), 0, -1, dict(line=True)),
                  (w * .5, DESC - self.o + h / 2, -1, 0),
                  (L(16, 8) + v / 2, L(-34, -14), -.14, 1, dict(cut="h", w=v, k=.5))], v, h)
        return g

    def g_o(self, w):
        return Glyph().ring(0, -self.o, w, XH + self.o, self.v * 1.03, self.h)

    def g_c(self, w):
        L = self.L
        return self.cee(w, XH, self.v * 1.01, self.h, XH * L(.66, .625), XH * L(.34, .375))

    def g_e(self, w):
        L, v, h, o = self.L, self.v * 1.01, self.h, self.o
        yb, hb = XH * L(.475, .425), L(50, 100)
        g = Glyph().stroke([
            (w - v / 2 - L(1, 2), yb, .03, 1, dict(cut="h")), (w - v / 2, XH * .53, 0, 1), (w * .50, XH + o - h / 2, -1, 0), (v / 2, XH / 2, 0, -1),
            (w * .51, -o + h / 2, 1, 0),
            (w - v / 2 - 4, XH * L(.31, .33), .18, 1, dict(cut="h", w=v, k=.525))], v, h)
        g.rect(v / 2, yb, w - v / 2, yb + hb)
        return g

    def g_a(self, w, tail=None, foot=0):
        """Double-storey a: teardrop counter, soft inside corner, short tail."""
        L, v, h, o, X = self.L, self.v, self.h, self.o, XH
        tail = L(30, 44) if tail is None else tail
        xs = w - tail                       # right edge of the stem
        sl, top = xs - v, X + o             # left edge of the stem
        x0, yt, xc = L(18, 8), X * L(.675, .655), xs * L(.505, .51)
        m, hb = L(.12, .15), h * L(.98, .86)
        xa, ya = xs * L(.44, .43), X * L(.572, .572)
        yl, xb = X * L(.270, .275), xs * L(.42, .40)
        r = L(34, 44) * (xs / L(402, 454))
        xb_, yb_ = sl - r, ya + m * (sl - r - xa)
        ye = X * L(.695, .690)
        p = Path(x0, yt)
        p.c(x0 + 9, yt + (top - yt) * .55, xc - (xc - x0) * .54, top, xc, top).hv(xs, X * L(.665, .655))
        p.l(xs, L(92, 158))
        t1 = L(44, 112)
        p.c(xs, L(62, 128), xs + tail * .30, t1, w, max(t1, foot)).l(w, foot)
        e = xs - L(2, 14)
        p.c(w - tail * .45, foot, e + tail * .30, foot, e, foot)
        nx, ny = sl + L(2, 24), L(62, 66)
        p.c(e - (e - nx) * .62, foot, nx + (e - nx) * .10, foot + (ny - foot) * .48, nx, ny)
        p.c(nx - (nx - xb) * .20, ny - (ny + o) * .62, xb + (nx - xb) * .55, -o, xb, -o)
        p.hv(0, yl)
        p.c(0, yl + (ya - yl) * .62, xa * .44, ya - m * xa * .56, xa, ya).l(xb_, yb_)
        p.c(xb_ + r * .62, yb_ + m * r * .62, sl, ye - (ye - yb_) * .52, sl, ye)
        p.vh(xc, top - h)
        ti = x0 + v * .98
        p.c(xc - (xc - ti) * .54, top - h, ti + 7, yt + (top - h - yt) * .55, ti, yt)
        g = Glyph().add(p.segs)
        yc = ya - hb                        # underside of the bar, same slope
        ys = yc + m * (sl - xa)
        q = Path(sl, ys).l(xa, yc)
        lx, bot = v * .97, -o + h * L(1, .93)
        ly = lerp(bot, yc, L(.48, .47))
        q.c(xa - (xa - lx) * .62, yc - m * (xa - lx) * .62, lx, ly + (yc - ly) * .56, lx, ly).vh(xb, bot)
        q.hv(sl, ys - L(26, 8), .56)
        return g.add(q.segs, hole=True)

    def g_a1(self, w):  # single-storey alternate (ss01)
        g = Glyph().rect(0, 0, self.v, XH)
        self.bowl(g, self.v, w, -self.o, XH + self.o, self.v, self.h)
        return g.flip(w)

    def g_f(self, w):
        L, v, h = self.L, self.v, self.h
        x = w * L(.30, .275) + v / 2 if not self.slab else w * L(.36, .29) + v / 2
        g = Glyph().stroke([
            (x, 0, 0, 1), (x, ASC - L(150, 172), 0, 1, dict(line=True)),
            (w * .93, ASC - h / 2, 1, 0, dict(k=.62)),
            (w, ASC - h / 2, 1, 0, dict(line=True, cut="v"))], v, h)
        g.rect(0 if not self.slab else w * .04, XH - h, w * .97, XH)
        if self.slab:
            self.slabs(g, 0, w * L(.88, .97))
        return g

    def g_t(self, w):
        L, v, h = self.L, self.v, self.h
        x = w * L(.29, .25) + v / 2
        g = Glyph().stroke([
            (x, XH + L(142, 146), 0, -1), (x, L(140, 168), 0, -1, dict(line=True)),
            (w * .92, h / 2, 1, 0, dict(k=.62)),
            (w, h / 2, 1, 0, dict(line=True, cut="v"))], v, h)
        g.rect(0, XH - h, w * .985, XH)
        return g

    def dot(self, g, xc, y1=ASC):
        s = self.v + self.L(18, 8)
        g.rect(xc - s / 2, y1 - self.L(88, 136) * (self.f + 1) / 2, xc + s / 2, y1)

    def g_dotlessi(self, w):
        g, v = Glyph(), self.v
        x = 0
        if self.slab:
            x = w * .515 - v / 2
            g.rect(w * .05, XH - self.h, x + v / 2, XH)
            self.slabs(g, 0, w)
        g.rect(x, 0, x + v, XH)
        g.anchors["dot"] = (x + v / 2, 0)
        return g

    def g_i(self, w):
        g = self.g_dotlessi(w)
        self.dot(g, g.anchors["dot"][0])
        return g

    def g_dotlessj(self, w):
        v, h, L = self.v, self.h, self.L
        x = w - v / 2
        g = Glyph().stroke([
            (x, XH, 0, -1), (x, L(-52, -22), 0, -1, dict(line=True)),
            (w * .13, DESC + h / 2, -1, 0, dict(k=.62)),
            (0, DESC + h / 2, -1, 0, dict(line=True, cut="v"))], v, h)
        if self.slab:
            g.rect(w * .17, XH - h, x, XH)
        g.anchors["dot"] = (x, 0)
        return g

    def g_j(self, w):
        g = self.g_dotlessj(w)
        self.dot(g, w - self.v / 2)
        return g

    def g_l(self, w):
        g, v = Glyph(), self.v
        x = 0
        if self.slab:
            x = w * .515 - v / 2
            g.rect(w * .05, ASC - self.h, x + v / 2, ASC)
            self.slabs(g, 0, w)
        return g.rect(x, 0, x + v, ASC)

    def g_k(self, w):
        L = self.L
        return self.kay(w, XH, ASC, self.v, L(88, 188), L(80, 174), XH * L(.555, .655), L(14, 12), .72)

    def g_v(self, w):
        L = self.L
        return self.vee(w, XH, L(67, 151) * self.f, L(65, 134) * self.f)

    def g_w(self, w):
        L, f = self.L, self.f
        return self.wuh(w, XH, L(64, 146) * f, L(66, 128) * f, L(64, 130) * f, 1)

    def g_x(self, w):
        hw = self.L(77, 164)
        return Glyph().trap(0, 0, hw, w - hw - 6, XH).trap(w - hw, 0, hw, 6, XH)

    def g_y(self, w):
        L, h = self.L, self.h
        hw, b = L(67, 151), L(65, 134)
        q = b
        m, g = w / 2, Glyph()
        g.trap(m - b / 2, 0, q, 0, XH, hw)
        xl = m + b / 2 - q
        s = (w - hw - xl) / XH
        ya, yi, y0 = L(-20, 44), L(-28, -6), DESC
        xt = L(74, 84)
        p = Path(w - hw, XH).l(w, XH).l(xl + q, 0).l(xl + q + s * ya, ya)
        ex, ey = p.p
        p.c(ex - s * L(96, 128), ey - L(96, 128), xt + L(74, 128), y0, xt, y0)
        p.c(xt - L(18, 26), y0, xt - L(32, 44), y0 + 2, xt - L(44, 60), y0 + L(4, 6)).l(xt - L(44, 60), y0 + h + L(4, 6)).c(xt - L(32, 44), y0 + h + 2, xt - L(18, 26), y0 + h, xt - 6, y0 + h)
        ix = xl + s * yi
        p.c(xt + (ix - xt) * .5, y0 + h, ix - s * 40 - 6, yi - 46, ix, yi)
        return g.add(p.segs)

    def g_z(self, w):
        h, hz = self.h, self.L(82, 192)
        g = Glyph().rect(0, 0, w, h).rect(5, XH - h, w - 5, XH)
        return self.zed(g, w, XH, h, hz, 5)

    def g_s(self, w):
        return self.ess(w, XH, self.v * .97, self.h * .95, XH * self.L(.70, .675))

    # ------------------------------------------------------------ uppercase
    def g_A(self, w):
        L = self.L
        hw, b = L(71, 160) * self.f, L(76, 156) * self.f
        g = self.vee(w, CAP, hw, b).turn(w, CAP)
        y = L(196, 146)
        s = (w / 2 - b / 2) / CAP
        x = s * y + hw * .5
        return g.rect(x, y, w - x, y + self.ch * .95)

    def lobe(self, g, x1, xc, y0, y1, v=None, h=None):
        """Half-round lobe attached to a stem at x=0 (B, D, P, R)."""
        v, h = v or self.cv, h or self.ch
        a = dict(line=True)
        g.stroke([(self.cv / 2, y1 - h / 2, 1, 0), (xc, y1 - h / 2, 1, 0, a),
                  (x1 - v / 2, (y0 + y1) / 2, 0, -1), (xc, y0 + h / 2, -1, 0),
                  (self.cv / 2, y0 + h / 2, -1, 0, a)], v, h)

    def g_B(self, w):
        g, H, h = Glyph().rect(0, 0, self.cv, CAP), CAP, self.ch * .96
        m = H * .53
        self.lobe(g, w * .95, w * .56, m - h / 2, H, h=h)
        self.lobe(g, w, w * .56, 0, m + h / 2, h=h)
        return g

    def g_C(self, w):
        L = self.L
        return self.cee(w, CAP, self.cv * 1.01, self.ch, CAP * L(.675, .64), CAP * L(.325, .36))

    def g_D(self, w):
        g = Glyph().rect(0, 0, self.cv, CAP)
        self.lobe(g, w, w * L_(.42, .40, self.t), 0, CAP)
        return g

    def g_E(self, w):
        g, h = Glyph().rect(0, 0, self.cv, CAP), self.ch
        g.rect(self.cv / 2, 0, w, h).rect(self.cv / 2, CAP - h, w * .985, CAP)
        y = CAP * .515 - h / 2
        return g.rect(self.cv / 2, y, w * .91, y + h * .98)

    def g_F(self, w):
        g, h = Glyph().rect(0, 0, self.cv, CAP), self.ch
        g.rect(self.cv / 2, CAP - h, w, CAP)
        y = CAP * .485 - h / 2
        return g.rect(self.cv / 2, y, w * .91, y + h * .98)

    def g_G(self, w):
        L, v, h, H, o = self.L, self.cv, self.ch, CAP, self.o
        y, x = H * L(.445, .52), w * .515
        g = Glyph().stroke([
            (w - v / 2 - 4, H * L(.685, .66), -.16, 1, dict(cut="h", w=v)),
            (x, H + o - h / 2, -1, 0, TERM), (v / 2, H / 2, 0, -1), (x, -o + h / 2, 1, 0),
            (w - v / 2, H * L(.35, .345), 0, 1),
            (w - v / 2, y, 0, 1, dict(line=True))], v, h)
        return g.rect(w * L(.54, .50), y - h * .95, w - v / 2, y)

    def g_H(self, w):
        g, h = Glyph().rect(0, 0, self.cv, CAP).rect(w - self.cv, 0, w, CAP), self.ch
        return g.rect(self.cv / 2, CAP * .51 - h / 2, w - self.cv / 2, CAP * .51 + h / 2)

    def g_I(self, w):
        g, v = Glyph(), self.cv
        x = 0
        if self.slab:
            x = w / 2 - v / 2
            g.rect(0, 0, w, self.ch).rect(0, CAP - self.ch, w, CAP)
        return g.rect(x, 0, x + v, CAP)

    def g_J(self, w):
        v, h, H = self.cv, self.ch, CAP
        a = dict(line=True)
        g = Glyph().stroke([
            (w - v / 2, H, 0, -1), (w - v / 2, H * .30, 0, -1, a),
            (w * .5, -self.o + h / 2, -1, 0), (v / 2, H * .285, 0, 1),
            (v / 2, H * self.L(.33, .375), 0, 1, a)], v, h)
        if self.slab:
            g.rect(w * .30, H - h, w - v / 2, H)
        return g

    def g_K(self, w):
        L, f = self.L, self.f
        return self.kay(w, CAP, CAP, self.cv, L(90, 198) * f, L(84, 188) * f,
                        CAP * L(.50, .60), L(16, 18), .68)

    def g_L(self, w):
        return Glyph().rect(0, 0, self.cv, CAP).rect(self.cv / 2, 0, w, self.ch)

    def g_M(self, w):
        v, H = self.cv * .96, CAP
        hw, b = self.L(82, 200) * self.f, self.L(78, 168) * self.f
        q, m = self.L(70, 146) * self.f, w / 2
        g = Glyph().rect(0, 0, v, H).rect(w - v, 0, w, H)
        g.trap(m - b / 2, 0, q, 0, H, hw)
        return g.trap(m + b / 2 - q, 0, q, w - hw, H, hw)

    def g_N(self, w):
        v, H, hw = self.cv * .98, CAP, self.L(80, 166) * self.f
        g = Glyph().rect(0, 0, v, H).rect(w - v, 0, w, H)
        return g.trap(w - hw, 0, hw, 0, H, hw)

    def g_O(self, w):
        return Glyph().ring(0, -self.o, w, CAP + self.o, self.cv * 1.02, self.ch)

    def g_P(self, w):
        g = Glyph().rect(0, 0, self.cv, CAP)
        self.lobe(g, w, w * .55, CAP * self.L(.40, .365), CAP)
        return g

    def g_Q(self, w):
        t = self.L(62, 134) * (self.f + 1) / 2
        return self.g_O(w).stroke([
            (w * self.L(.60, .545), CAP * self.L(.29, .315), .70, -.72),
            (w * self.L(.97, .945), self.L(-32, -14), .70, -.72, dict(line=True))], t, t)

    def g_R(self, w):
        L = self.L
        g = Glyph().rect(0, 0, self.cv, CAP)
        y0 = CAP * L(.415, .375)
        self.lobe(g, w * .965, w * .55, y0, CAP)
        hl = L(74, 172) * self.f
        return g.trap(w - hl, 0, hl, w * L(.53, .44), y0 + self.ch * .5, hl * .98)

    def g_S(self, w):
        return self.ess(w, CAP, self.cv * .98, self.ch * .97, CAP * self.L(.715, .695))

    def g_T(self, w):
        x = (w - self.cv) / 2
        return Glyph().rect(x, 0, x + self.cv, CAP).rect(0, CAP - self.ch, w, CAP)

    def g_U(self, w):
        v, h, a = self.cv, self.ch, dict(line=True)
        return Glyph().stroke([
            (v / 2, CAP, 0, -1), (v / 2, CAP * .345, 0, -1, a), (w / 2, -self.o + h / 2, 1, 0),
            (w - v / 2, CAP * .345, 0, 1), (w - v / 2, CAP, 0, 1, a)], v, h)

    def g_V(self, w):
        return self.vee(w, CAP, self.L(71, 162) * self.f, self.L(76, 156) * self.f)

    def g_W(self, w):
        L, f = self.L, self.f
        return self.wuh(w, CAP, L(69, 158) * f, L(74, 158) * f, L(74, 164) * f, 1)

    def g_X(self, w):
        hw = self.L(80, 176) * self.f
        return Glyph().trap(0, 0, hw, w - hw - 12, CAP).trap(w - hw, 0, hw, 12, CAP)

    def g_Y(self, w):
        v, hw, y = self.cv, self.L(76, 170) * self.f, CAP * self.L(.40, .405)
        g = Glyph().rect(w / 2 - v / 2, 0, w / 2 + v / 2, y)
        q = hw * .9
        g.trap(w / 2 - v / 2, y - 1, q, 0, CAP, hw)
        return g.trap(w / 2 + v / 2 - q, y - 1, q, w - hw, CAP, hw)

    def g_Z(self, w):
        h, hz = self.ch, self.L(84, 192)
        g = Glyph().rect(0, 0, w, h).rect(8, CAP - h, w - 4, CAP)
        return self.zed(g, w, CAP, h, hz, 4)

    # -------------------------------------------------------------- figures
    def g_zero(self, w):
        return Glyph().ring(0, -self.o, w, CAP + self.o, self.cv * .98, self.ch * .98, k=.59)

    def g_zeroslash(self, w):
        L = self.L
        hw = L(58, 88)
        g = self.g_zero(w)
        i = self.cv * .5
        return g.trap(i, CAP * .21, hw, w - i - hw, CAP * .79, hw)

    def g_one(self, w):
        L, v, H = self.L, self.cv, CAP
        x = w * .56 - v / 2 if not self.slab else w * .51 - v / 2
        g = Glyph().rect(x, 0, x + v, H)
        f = x - L(150, 138)
        yh = L(120, 104)
        g.poly((x + v * .5, H), (x, H), (f, H - yh), (f, H - yh - L(66, 148)),
               (x + 2, H - L(82, 156)), (x + v * .5, H - L(82, 156)))
        if self.slab:
            g.rect(w * .02, 0, w, self.ch)
        return g

    def g_two(self, w):
        L, v, h, H = self.L, self.cv, self.ch, CAP
        x1 = w * .975
        ex, m = L(94, 206), L(.92, .86)
        top, xl, yt = H + self.o, 4, H * L(.685, .665)
        xm, ti, e = w * .49, xl + v * .97, L(3, 12)
        p = Path(xl, yt)
        p.c(xl + 10, yt + (top - yt) * .52, xm - (xm - xl) * .52, top, xm, top).hv(x1, H * .71)
        xa, xb, f = w * L(.67, .62), w * L(.56, .44), .56      # both edges of the diagonal share slope m
        a, b = (xa, h + m * (xa - ex)), (xb, h + e + m * xb)
        toward = lambda q, x: (q[0] + (x - q[0]) * f, q[1] + m * (x - q[0]) * f)
        corner = a[1] + m * (x1 - a[0])
        p.c(x1, H * .71 + (corner - H * .71) * f, *toward(a, x1), *a)
        p.l(ex, h).l(ex, h * .5).l(0, h * .5).l(0, h + e).l(*b)
        corner = b[1] + m * (x1 - v - b[0])
        p.c(*toward(b, x1 - v), x1 - v, H * .705 + (corner - H * .705) * f, x1 - v, H * .705)
        p.vh(xm, top - h)
        p.c(xm - (xm - ti) * .52, top - h, ti + 12, yt + (top - h - yt) * .52, ti, yt)
        return Glyph().add(p.segs).rect(0, 0, w, h)

    def g_three(self, w):
        L, v, h, H, o = self.L, self.cv, self.ch * .97, CAP, self.o
        m, a = H * .528, dict(line=True)
        g = Glyph().stroke([
            (w * .03 + v / 2, H * L(.715, .695), .12, 1, dict(cut="h", w=v * .97)),
            (w * .49, H + o - h / 2, 1, 0, dict(k=.5)), (w * .955 - v / 2, H * .742, 0, -1),
            (w * .54, m, -1, 0), (w * .31, m, -1, 0, a)], v, h)
        return g.stroke([
            (v / 2, H * L(.275, .30), .12, -1, dict(cut="h", w=v * .97)),
            (w * .49, -o + h / 2, 1, 0, dict(k=.5)), (w - v / 2, H * .278, 0, 1),
            (w * .54, m, -1, 0), (w * .31, m, -1, 0, a)], v, h)

    def g_four(self, w):
        L, v, h, H = self.L, self.cv, self.ch, CAP
        x, y, hw = w * L(.70, .60), L(158, 122), L(80, 164)
        g = Glyph().rect(x, 0, x + v, H).rect(0, y, w, y + h)
        e, xr = L(3, 14), x + v * .6
        return g.poly((0, y + h * .5), (0, y + h + e), (xr - hw, H), (xr, H), (hw, y + h), (hw, y + h * .5))

    def g_five(self, w):
        L, v, h, H, o = self.L, self.cv, self.ch, CAP, self.o
        g = Glyph().rect(w * .13, H - h, w * .93, H)
        yk, yt = H * L(.365, .385), H * L(.245, .245)
        xs, xm, ti = w * .055, w * .49, v * .97
        g.trap(xs, yk, v * .97, w * .13, H, v * .97)
        yb = H * L(.65, .66)
        ys = yk + L(44, 6)
        p = Path(xs + v * .5, ys).l(xs + v * .97, ys)
        p.c(xs + v + L(34, 12), ys + L(34, 26), w * L(.38, .44), yb - h, w * .53, yb - h)
        p.hv(w - v, H * .318).vh(xm, -o + h)
        p.c(xm - (xm - ti) * .52, -o + h, ti + 12, yt - (yt + o - h) * .52, ti, yt).l(0, yt)
        p.c(10, yt - (yt + o) * .52, xm * .48, -o, xm, -o).hv(w, H * .32).vh(w * .55, yb)
        p.c(w * .40, yb, w * .26, yb - L(34, 22), xs + v * .5, yb - L(92, 50))
        return g.add(p.segs)

    def g_six(self, w):
        # One outline: a full round back like the 0, with the bowl growing out of its inside edge.
        L, v, h, H, o = self.L, self.cv, self.ch * .98, CAP, self.o
        top, y1, yt = H + o, H * L(.615, .615), H * L(.735, .72)
        xt, xm, xr = w * .515, w * .5, w * .965
        ti, jx, jy = xr - v * .97, v + L(1, 3), y1 - L(92, 52)
        p = Path(xr, yt)
        p.c(xr - 11, yt + (top - yt) * .53, xt + (xr - xt) * .53, top, xt, top)
        p.hv(0, H * .445).vh(xm, -o).hv(w, (y1 - o) / 2).vh(w * .53, y1)
        d = w * .53 - jx
        p.c(jx + d * .50, y1, jx + d * .20, jy + (y1 - jy) * .62, jx, jy)
        p.vh(xt, top - h, L(.585, .60))
        p.c(xt + (ti - xt) * .53, top - h, ti - 9, yt + (top - h - yt) * .53, ti, yt)
        return Glyph().add(p.segs).oval(v, -o + h, w - v, y1 - h, hole=True)

    def g_nine(self, w):
        return self.g_six(w).turn(w, CAP)

    def g_seven(self, w):
        L = self.L
        hw = L(74, 170)
        g = Glyph().rect(0, CAP - self.ch, w, CAP)
        h, e, x = self.ch, L(3, 12), w * L(.24, .17)
        return g.poly((w, CAP - h * .5), (w, CAP - h - e), (x + hw, 0), (x, 0), (w - hw, CAP - h), (w - hw, CAP - h * .5))

    def g_eight(self, w):
        H, h, o, v = CAP, self.ch * .95, self.o, self.cv * .98
        m = H * .53
        g = Glyph()
        i = w * .04
        g.oval(i, m - h / 2, w - i, H + o)
        g.oval(0, -o, w, m + h / 2)
        g.oval(i + v * .97, m + h / 2, w - i - v * .97, H + o - h, hole=True)
        g.oval(v, -o + h, w - v, m - h / 2, hole=True)
        return g


def L_(a, b, t):
    return lerp(a, b, t)


# name: (width Light, width Bold), left class, right class, (mono Light, mono Bold), mono stem factor
SPEC = {
    "a": ((430, 504), "c", "a", (448, 500), .95), "b": ((440, 516), "n", "o", (442, 490), .98),
    "c": ((432, 498), "o", "c", (440, 496), 1), "d": ((440, 516), "o", "n", (442, 490), .98),
    "e": ((450, 520), "o", "o", (458, 504), 1), "f": ((262, 330), "t", "t", (440, 474), .97),
    "g": ((438, 512), "o", "n", (440, 490), .98), "h": ((408, 490), "n", "n", (414, 472), .98),
    "dotlessi": ((61, 146), "n", "n", (430, 484), .97), "i": ((61, 146), "n", "n", (430, 484), .97),
    "dotlessj": ((132, 232), "j", "n", (330, 400), .97), "j": ((132, 232), "j", "n", (330, 400), .97),
    "k": ((404, 506), "n", "v", (420, 504), .97), "l": ((61, 146), "n", "n", (430, 484), .97),
    "m": ((680, 804), "n", "n", (492, 540), .74), "n": ((408, 490), "n", "n", (414, 472), .98),
    "o": ((474, 532), "o", "o", (466, 508), 1), "p": ((440, 516), "n", "o", (442, 490), .98),
    "q": ((440, 516), "o", "n", (442, 490), .98), "r": ((248, 318), "n", "t", (416, 478), .95),
    "s": ((398, 450), "s", "s", (420, 464), .98), "t": ((268, 338), "t", "t", (412, 470), .97),
    "u": ((408, 490), "n", "n", (414, 472), .98), "v": ((430, 504), "v", "v", (460, 510), .98),
    "w": ((676, 758), "v", "v", (546, 584), .74), "x": ((416, 498), "v", "v", (452, 516), 1),
    "y": ((430, 508), "v", "v", (460, 514), 1), "z": ((392, 446), "z", "z", (412, 458), .97),
    "A": ((604, 674), "A", "A", (548, 588), .93), "B": ((494, 540), "H", "O", (448, 496), .96),
    "C": ((620, 664), "O", "C", (486, 526), .96), "D": ((548, 606), "H", "O", (464, 512), .96),
    "E": ((440, 482), "H", "E", (420, 460), .96), "F": ((424, 470), "H", "E", (412, 456), .96),
    "G": ((634, 676), "O", "H", (484, 526), .94), "H": ((534, 586), "H", "H", (450, 500), .95),
    "I": ((65, 153), "H", "H", (400, 456), .98), "J": ((412, 502), "J", "H", (412, 474), .96),
    "K": ((516, 616), "H", "A", (468, 542), .93), "L": ((416, 462), "H", "E", (410, 450), .96),
    "M": ((694, 806), "H", "H", (490, 536), .76), "N": ((550, 600), "H", "H", (456, 508), .92),
    "O": ((672, 714), "O", "O", (496, 536), .95), "P": ((480, 534), "H", "O", (448, 492), .96),
    "Q": ((672, 714), "O", "O", (496, 536), .95), "R": ((502, 562), "H", "A", (460, 522), .95),
    "S": ((494, 542), "S", "S", (460, 506), .97), "T": ((500, 562), "T", "T", (484, 520), .97),
    "U": ((516, 570), "H", "H", (448, 498), .95), "V": ((596, 666), "A", "A", (548, 588), .93),
    "W": ((896, 986), "A", "A", (572, 596), .66), "X": ((552, 628), "A", "A", (528, 576), .94),
    "Y": ((556, 632), "A", "A", (532, 580), .95), "Z": ((498, 546), "z", "z", (460, 506), .97),
}
FIG = {
    "zero": (468, 520), "one": (400, 440), "two": (444, 500), "three": (450, 510),
    "four": (490, 556), "five": (450, 508), "six": (462, 516), "seven": (436, 490),
    "eight": (464, 520), "nine": (462, 516), "zeroslash": (468, 520),
}

# side bearings by class, (Light, Bold)
SB = {  # measured from the real edge of the ink, see build._fit
    "a": (20, 6), "n": (64, 38), "o": (36, 18), "c": (32, 13), "v": (8, 2), "t": (14, 6), "s": (30, 10),
    "z": (30, 18), "j": (-20, -44), "H": (74, 48), "O": (42, 25), "C": (36, 18), "A": (8, 2),
    "T": (20, 12), "S": (38, 18), "E": (30, 18), "J": (24, 10),
}
