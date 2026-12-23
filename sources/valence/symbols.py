"""Punctuation, symbols, special letters and accents.

`symbols(d)` returns {name: (glyph, advance)} for the proportional design;
the builder recentres them on the fixed advance for Mono.
"""
from .geometry import Glyph, Path, lerp
from . import keys as keyboard
from .glyphs import ASC, CAP, DESC, FIG, SB, SPEC, TERM, XH, Design

LINE = dict(line=True)
DIGITS = "zero one two three four five six seven eight nine".split()

UNICODES = {
    "space": 0x20, "nbspace": 0xA0, "period": ".", "comma": ",", "colon": ":", "semicolon": ";",
    "exclam": "!", "exclamdown": "¡", "question": "?", "questiondown": "¿", "quotesingle": "'",
    "quotedbl": '"', "quoteleft": "‘", "quoteright": "’", "quotedblleft": "“", "quotedblright": "”",
    "quotesinglbase": "‚", "quotedblbase": "„", "guillemetleft": "«", "guillemetright": "»",
    "guilsinglleft": "‹", "guilsinglright": "›", "hyphen": "-", "softhyphen": 0xAD, "endash": "–",
    "emdash": "—", "minus": "−", "underscore": "_", "parenleft": "(", "parenright": ")",
    "bracketleft": "[", "bracketright": "]", "braceleft": "{", "braceright": "}", "slash": "/",
    "backslash": "\\", "bar": "|", "brokenbar": "¦", "ampersand": "&", "at": "@", "numbersign": "#",
    "percent": "%", "perthousand": "‰", "asterisk": "*", "plus": "+", "equal": "=", "less": "<",
    "greater": ">", "asciitilde": "~", "asciicircum": "^", "grave": "`", "acute": "´",
    "dieresis": "¨", "macron": "¯", "cedilla": "¸", "circumflex": "ˆ", "caron": "ˇ", "breve": "˘",
    "dotaccent": "˙", "ring": "˚", "ogonek": "˛", "tilde": "˜", "hungarumlaut": "˝",
    "periodcentered": "·", "bullet": "•", "ellipsis": "…", "dagger": "†", "daggerdbl": "‡",
    "section": "§", "paragraph": "¶", "copyright": "©", "registered": "®", "trademark": "™",
    "ordfeminine": "ª", "ordmasculine": "º", "one.sups": "¹", "two.sups": "²",
    "three.sups": "³", "onehalf": "½", "onequarter": "¼", "threequarters": "¾",
    "cent": "¢", "sterling": "£", "Euro": "€", "yen": "¥", "dollar": "$", "florin": "ƒ",
    "currency": "¤", "plusminus": "±", "multiply": "×", "divide": "÷", "notequal": "≠",
    "lessequal": "≤", "greaterequal": "≥", "approxequal": "≈", "infinity": "∞", "logicalnot": "¬",
    "mu": "µ", "degree": "°", "arrowleft": "←", "arrowup": "↑", "arrowright": "→", "arrowdown": "↓",
    "arrowupright": "↗", "fraction": "⁄",
    "ae": "æ", "oe": "œ", "oslash": "ø", "germandbls": "ß", "uni1E9E": "ẞ", "eth": "ð", "thorn": "þ",
    "dcroat": "đ", "hbar": "ħ", "lslash": "ł", "eng": "ŋ", "tbar": "ŧ", "AE": "Æ", "OE": "Œ",
    "Oslash": "Ø", "Eth": "Ð", "Dcroat": "Đ", "Thorn": "Þ", "Hbar": "Ħ", "Lslash": "Ł", "Eng": "Ŋ",
    "Tbar": "Ŧ", "dotlessi": "ı", "dotlessj": "ȷ", "kgreenlandic": "ĸ",
    "f_i": "ﬁ", "f_l": "ﬂ", "ij": "ĳ", "IJ": "Ĳ", "ldot": "ŀ", "Ldot": "Ŀ", "napostrophe": "ŉ",
    "longs": "ſ", "schwa": "ə", "Schwa": "Ə", "partialdiff": "∂", "summation": "∑", "product": "∏", "radical": "√",
    "lozenge": "◊", "increment": "∆", "Delta": "Δ", "Omega": "Ω", "Ohm": 0x2126, "pi": "π",
    "integral": "∫", "numero": "№", "minute": "′", "second": "″", "nonbreakinghyphen": 0x2011,
    "figuredash": 0x2012, "horizontalbar": 0x2015, "enspace": 0x2002, "emspace": 0x2003,
    "figurespace": 0x2007, "thinspace": 0x2009, "hairspace": 0x200A, "narrownbspace": 0x202F,
    "modapostrophe": 0x2BC, "okina": 0x2BB, "turnedv": "ʌ",
}
UNICODES |= keyboard.NAMES
UNICODES |= {n + ".sups": 0x2070 + i for i, n in enumerate(DIGITS) if i not in (1, 2, 3)}
UNICODES |= {n + ".subs": 0x2080 + i for i, n in enumerate(DIGITS)}
CASE = {  # caps-height versions: vertical shift
    **{n: 30 for n in ("parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright")},
    **{n: 88 for n in ("hyphen", "endash", "emdash", "guilsinglleft", "guilsinglright", "guillemetleft",
                       "guillemetright", "periodcentered", "nonbreakinghyphen", "figuredash", "horizontalbar")},
    "colon": 88, "semicolon": 88, "exclamdown": CAP - XH, "questiondown": CAP - XH, "at": 60,
}


def _comma(d, x=0, y=0):
    s, L = d.v + d.L(20, 14), d.L
    return Glyph().poly((x, y), (x, y + s), (x + s, y + s), (x + s, y + L(6, 14)),
                        (x + s - L(34, 72), y - L(84, 112)), (x + s - L(78, 146), y - L(84, 112)),
                        (x + s * .42, y))


def _small(d, name, scale, y):
    """Superior-size figure or letter with stems compensated for the reduction."""
    e = Design(min(1.0, d.t * .62 + .34), "sans")
    w = FIG.get(name) or SPEC[name][0]
    w = lerp(*w, d.t) if isinstance(w, tuple) else w
    return getattr(e, "g_" + name)(w).scale(scale).shift(0, y), w * scale


def symbols(d):
    L, v, h, cv, ch, o = d.L, d.v, d.h, d.cv, d.ch, d.o
    mono = d.style == "mono"
    out = {}

    def put(name, g, w, sb):
        """Ink occupies 0..w; sb is the side bearing on both sides."""
        l, r = sb if isinstance(sb, tuple) else (sb, sb)
        g = g.shift(l)
        out[name] = (g, w + l + r)
        return g

    s = v + L(20, 14)                      # punctuation dot
    ps = L(52, 38)
    dot = lambda x=0, y=0: Glyph().rect(x, y, x + s, y + s)
    put("space", Glyph(), 0, L(118, 106))
    put("nbspace", Glyph(), 0, L(118, 106))
    put("period", dot(), s, ps)
    put("comma", _comma(d), s, ps)
    put("colon", dot().join(dot(), 0, XH - s - 20), s, ps)
    put("semicolon", _comma(d).join(dot(), 0, XH - s - 20), s, ps)
    put("periodcentered", dot(0, 300 - s / 2), s, ps)
    e = L(222, 272)
    put("ellipsis", dot().join(dot(), e).join(dot(), 2 * e) if not mono else
        dot().join(dot(), 196).join(dot(), 392), (2 * e if not mono else 392) + s, ps)
    r = L(92, 116)
    put("bullet", Glyph().oval(0, 350 - r, 2 * r, 350 + r), 2 * r, 70)

    x = s / 2
    ex = Glyph().poly((x - v * .40, L(190, 212)), (x + v * .40, L(190, 212)), (x + v * .54, CAP), (x - v * .54, CAP)).join(dot())
    put("exclam", ex, s, L(66, 50))
    put("exclamdown", ex.turn(s, XH), s, L(66, 50))
    w = L(384, 450)
    q = Glyph().stroke([
        (v / 2, CAP * L(.70, .685), .10, 1, dict(cut="h", w=v)), (w * .5, CAP + o - h / 2, 1, 0),
        (w - v / 2, CAP * .735, 0, -1), (w * .665, CAP * .485, -.62, -.70, dict(k=.46)),
        (w * .49, L(192, 212), 0, -1, dict(k=.52))], v, h).join(dot(), w * .49 - s / 2)
    put("question", q, w, L(36, 24))
    put("questiondown", q.turn(w, XH), w, L(36, 24))

    qh, qw = L(236, 270), v * 1.02
    tick = lambda x=0: Glyph().poly((x + qw * .14, CAP - qh), (x + qw * .86, CAP - qh), (x + qw, CAP + 20), (x, CAP + 20))
    put("quotesingle", tick(), qw, ps)
    gp = L(62, 46)
    put("quotedbl", tick().join(tick(), qw + gp), 2 * qw + gp, ps)
    cy = CAP + 20 - s
    rq = _comma(d, 0, cy)
    lq = rq.turn(s, 2 * CAP + 20 - L(84, 112) - s + 20)
    qs, sg = L(38, 28), s + L(40, 30)
    put("quoteright", rq, s, qs)
    put("quoteleft", lq, s, qs)
    put("quotedblright", rq.join(rq, 0) if False else Glyph().join(rq).join(rq, sg), sg + s, qs)
    put("quotedblleft", Glyph().join(lq).join(lq, sg), sg + s, qs)
    put("quotesinglbase", _comma(d), s, qs)
    put("quotedblbase", _comma(d).join(_comma(d), sg), sg + s, qs)

    gw, gy, gh, gx = L(172, 220), 256, L(150, 168), L(72, 146)
    ch1 = Glyph().poly((0, gy), (gw - gx, gy + gh), (gw, gy + gh), (gx, gy), (gw, gy - gh), (gw - gx, gy - gh))
    step = L(150, 196)
    put("guilsinglleft", ch1, gw, ps)
    put("guilsinglright", ch1.flip(gw), gw, ps)
    dbl = Glyph().join(ch1).join(ch1, step)
    put("guillemetleft", dbl, gw + step, ps)
    put("guillemetright", dbl.flip(gw + step), gw + step, ps)

    dash = lambda w, y=262: Glyph().rect(0, y - h / 2, w, y + h / 2)
    put("hyphen", dash(L(248, 268) if not mono else 330), L(248, 268) if not mono else 330, L(42, 34))
    put("softhyphen", dash(L(248, 268) if not mono else 330), L(248, 268) if not mono else 330, L(42, 34))
    put("endash", dash(480), 480, 30)
    put("emdash", dash(900 if not mono else 600), 900 if not mono else 600, 30 if not mono else 0)
    put("underscore", Glyph().rect(0, -90 - h, 520 if not mono else 600, -90), 520 if not mono else 600, 0)

    # brackets
    top, bot, w = 790, -150, L(196, 256)
    p = Glyph().stroke([(w - v / 2 - 2, top, -.50, -.86, dict(cut="h", w=v * 1.05)), (v / 2, 320, 0, -1, dict(k=.40)),
                        (w - v / 2 - 2, bot, .50, -.86, dict(cut="h", w=v * 1.05, k=.40))], v, v)
    put("parenleft", p, w, (L(58, 44), L(26, 16)))
    put("parenright", p.flip(w), w, (L(26, 16), L(58, 44)))
    w = L(170, 236)
    b = Glyph().rect(0, bot, v, top).rect(0, bot, w, bot + h * .95).rect(0, top - h * .95, w, top)
    put("bracketleft", b, w, (L(76, 58), L(26, 16)))
    put("bracketright", b.flip(w), w, (L(26, 16), L(76, 58)))
    w = L(232, 300)
    x, k = w * L(.46, .50), h * .95
    b = Glyph()
    for sy in (1, -1):
        f = lambda y: 320 + sy * (y - 320)
        b.stroke([(w, top - k / 2 if sy > 0 else bot + k / 2, -1, 0), (x + v * .35, f(top - k / 2), -1, 0, LINE),
                  (x, f(top - L(118, 160)), 0, -sy), (x, f(320 + L(110, 150)), 0, -sy, LINE),
                  (v * .30, f(320 + k * .18), -1, 0, dict(k=.62)), (0, f(320 + k * .18), -1, 0, LINE)], v * .96, k)
    put("braceleft", b, w, L(26, 16))
    put("braceright", b.flip(w), w, L(26, 16))
    w, hw = L(330, 410), L(62, 138)
    sl = Glyph().trap(0, -90, hw, w - hw, 780)
    put("slash", sl, w, 8)
    put("backslash", sl.flip(w), w, 8)
    put("bar", Glyph().rect(0, -190, v * .9, 830), v * .9, L(90, 70))
    put("brokenbar", Glyph().rect(0, -190, v * .9, 250).rect(0, 390, v * .9, 830), v * .9, L(90, 70))

    # maths: a 500-ish unit wide set centred on y=350
    w, c, t = L(480, 506), 350, h * .96
    a = w / 2
    msb = L(48, 40)
    bar = lambda y, w=w: Glyph().rect(0, y - t / 2, w, y + t / 2)
    plus = bar(c).rect(a - t / 2, c - a, a + t / 2, c + a)
    put("plus", plus, w, msb)
    put("minus", bar(c), w, msb)
    eg = L(84, 104)
    eq = bar(c + eg).join(bar(c - eg))
    put("equal", eq, w, msb)
    hs = L(76, 142)
    put("notequal", Glyph().join(eq).trap(a - 95 - hs / 2, c - 262, hs, a + 95 - hs / 2, c + 262), w, msb)
    pm = bar(c + 70).rect(a - t / 2, c + 70 - a * .86, a + t / 2, c + 70 + a * .86).rect(0, 0, w, t)
    put("plusminus", pm, w, msb)
    put("divide", bar(c).join(Glyph().rect(a - s / 2, c + L(120, 128), a + s / 2, c + L(120, 128) + s)
                              .rect(a - s / 2, c - L(120, 128) - s, a + s / 2, c - L(120, 128))), w, msb)
    m, hx = L(400, 440), L(76, 164)
    put("multiply", Glyph().trap(0, c - m / 2, hx, m - hx, c + m / 2).trap(m - hx, c - m / 2, hx, 0, c + m / 2), m, L(88, 72))
    lh, lt = L(222, 252), h * 1.08
    less = Glyph().poly((0, c + lt / 2), (w, c + lh), (w, c + lh - lt * 1.08), (w * L(.20, .34), c),
                        (w, c - lh + lt * 1.08), (w, c - lh), (0, c - lt / 2))
    put("less", less, w, msb)
    put("greater", less.flip(w), w, msb)
    le = less.map(lambda x, y: (x, c + 74 + (y - c) * .92)).rect(0, 0, w, t)
    put("lessequal", le, w, msb)
    put("greaterequal", le.flip(w), w, msb)

    def wave(w, y, a, t):
        return Glyph().stroke([
            (t * .46, y - a, .12, 1, dict(cut="h", w=t * .95)), (w * .27, y + a * .82, 1, 0),
            (w * .5, y, .86, -.5, dict(k=.5)), (w * .73, y - a * .82, 1, 0, dict(k=.5)),
            (w - t * .46, y + a, .12, 1, dict(cut="h", w=t * .95))], t, t)
    wa = L(52, 58)
    put("asciitilde", wave(w, c, wa, t), w, msb)
    put("approxequal", wave(w, c + L(94, 110), wa * .8, t * .92).join(wave(w, c - L(94, 110), wa * .8, t * .92)), w, msb)
    put("logicalnot", bar(c + 60).rect(w - t, c - 130, w, c + 60), w, msb)
    cw, cx = L(400, 460), L(70, 150)
    put("asciicircum", Glyph().trap(0, 400, cx, cw / 2 - cx * .5, CAP + 20).trap(cw - cx, 400, cx, cw / 2 - cx * .5, CAP + 20), cw, L(60, 44))
    iw = L(700, 760) if not mono else 560
    ir = iw / 2
    ih = L(150, 172)
    it = v if not mono else v * .8
    inf = Glyph().ring(0, c - ih, ir + it * .42, c + ih, it, h).ring(ir - it * .42, c - ih, iw, c + ih, it, h)
    put("infinity", inf, iw, 40 if not mono else 20)
    hw = L(60, 114)
    w = L(520, 590)
    ln = lambda y: Glyph().rect(0, y - h * .44, w, y + h * .44)
    num = Glyph().trap(w * .15, 0, hw, w * .29, CAP).trap(w * .85 - hw - w * .14, 0, hw, w * .85 - hw + 0, CAP)
    put("numbersign", num.join(ln(CAP * .33)).join(ln(CAP * .67)), w, L(30, 18))
    r = L(196, 214)
    st = Glyph()
    w = 2 * r * .92
    k = L(48, 104)
    st.rect(w / 2 - k / 2, 720 - r * 2, w / 2 + k / 2, 720)
    for sx in (1, -1):
        cx_, cy_ = w / 2, 720 - r
        dx, dy = .866 * r, .5 * r * sx
        nx, ny = -.5 * k / 2 * sx, .866 * k / 2
        st.poly((cx_ - dx + nx, cy_ - dy + ny), (cx_ - dx - nx, cy_ - dy - ny),
                (cx_ + dx - nx, cy_ + dy - ny), (cx_ + dx + nx, cy_ + dy + ny))
    put("asterisk", st, w, L(36, 26))

    # percent
    def pct(n):
        pw, pv, ph = L(236, 284), L(52, 104), L(46, 84)
        if mono:
            pw, pv, ph = L(214, 262), L(48, 88), L(44, 76)
        P = L(332, 346)
        gap = (L(250, 262) if not mono else (L(66, 32)))
        tot = pw * 2 + gap
        g = Glyph().ring(0, CAP - P + o, pw, CAP + o, pv, ph)
        g.ring(tot - pw, -o, tot, P - o, pv, ph)
        hh = L(56, 112) if not mono else L(52, 84)
        i = tot * .5 - L(170, 190)
        g.trap(i, 0, hh, tot - i - hh, CAP)
        if n:
            g.ring(tot + L(30, 22), -o, tot + pw + L(30, 22), P - o, pv, ph)
            tot += pw + L(30, 22)
            if mono:
                g, tot = g.scale(570 / tot, 1), 570
        return g, tot
    put("percent", *pct(0), L(36, 24))
    put("perthousand", *pct(1), L(36, 24))

    # ampersand: upper loop, long diagonal, open lower bowl
    w, H = L(572, 676), CAP
    hw = L(78, 184)
    am = Glyph().ring(w * L(.155, .105), H * L(.515, .500), w * L(.635, .690), H + o, v, h)
    am.trap(w - hw, 0, hw, w * L(.300, .235), H * L(.548, .565), hw * L(.82, .78))
    am.stroke([(w * L(.43, .44), H * L(.540, .535), -.90, -.42), (v / 2, H * L(.235, .25), 0, -1), (w * .41, -o + h / 2, 1, 0),
               (w * L(.86, .855), H * L(.40, .42), .14, 1, dict(cut="h", w=v, k=.5))], v, h)
    put("ampersand", am, w, (L(38, 24), L(12, 6)))

    # at
    w = L(860, 930) if not mono else 556
    tv, th = L(54, 92), L(48, 80)
    if mono:
        tv, th = L(46, 74), L(44, 72)
    y0, y1 = -150, 730
    m, my = w / 2, 290
    iw, x1 = w * L(.44, .45), w * L(.715, .745)
    g = Glyph().stroke([
        (w * .77, y0 + th * .5 + L(46, 42), -.95, -.32), (m, y0 + th / 2, -1, 0, dict(k=.42)), (tv / 2, my, 0, 1),
        (m, y1 - th / 2, 1, 0), (w - tv / 2, my + L(60, 60), 0, -1),
        (lerp(x1, w, .46), L(66, 58) + th * .2, -1, 0), (x1 - tv * .5, L(180, 190), 0, 1),
        (x1 - tv * .5, L(500, 508), 0, 1, LINE)], tv, th)
    g.ring(x1 - iw, L(62, 56), x1, L(510, 518), tv, th)
    put("at", g, w, L(44, 34) if not mono else 22)

    # currency
    w = L(494, 542)
    S = d.g_S(w)
    t2 = v * .82
    dl = Glyph().join(S.map(lambda x, y: (x, 30 + y * .915)))
    dl.rect(w / 2 - t2 / 2, CAP - 60, w / 2 + t2 / 2, CAP + 86).rect(w / 2 - t2 / 2, -86, w / 2 + t2 / 2, 60)
    put("dollar", dl, w, L(40, 28))
    w = L(*SPEC["c"][0])
    cc = Glyph().join(d.g_c(w), 0, 90)
    cc.rect(w * .515 - t2 / 2, 500, w * .515 + t2 / 2, CAP).rect(w * .515 - t2 / 2, -10, w * .515 + t2 / 2, 170)
    put("cent", cc, w, L(50, 38))
    w = L(560, 610)
    g = d.cee(w * .90, CAP, cv * .98, ch * .96, CAP * L(.70, .675), CAP * L(.30, .325)).shift(w * .10)
    ey, et = L(48, 66), ch * L(.85, .66)
    g.rect(0, 350 + ey - et / 2, w * .70, 350 + ey + et / 2).rect(0, 350 - ey - et / 2, w * .66, 350 - ey + et / 2)
    put("Euro", g, w, L(26, 14))
    w = L(476, 546)
    lx = w * L(.20, .15) + cv / 2
    g = Glyph().stroke([
        (w - cv / 2 - 6, CAP * L(.70, .685), -.14, 1, dict(cut="h", w=cv * .97)), (w * .57, CAP + o - ch / 2, -1, 0),
        (lx, CAP * .70, 0, -1), (lx, ch * .5, 0, -1, LINE)], cv, ch)
    g.rect(0, 0, w, ch).rect(0, CAP * .47 - ch * .42, w * .80, CAP * .47 + ch * .42)
    put("sterling", g, w, L(32, 20))
    w = L(556, 632)
    y = d.g_Y(w)
    yt = ch * L(.85, .66)
    y.rect(w * .14, 232 - yt / 2 + L(46, 58), w * .86, 232 + yt / 2 + L(46, 58))
    y.rect(w * .14, 232 - yt / 2 - L(54, 62), w * .86, 232 + yt / 2 - L(54, 62))
    put("yen", y, w, 10)
    w = L(400, 470)
    x = w * .5
    g = Glyph().stroke([(0, DESC + h / 2, 1, 0), (x - L(26, 34), DESC * .3, .12, 1), (x + L(26, 34), 540, .12, 1, LINE),
                        (w, ASC + o - h / 2, 1, 0)], v, h).rect(w * .14, 400 - h / 2, w * .86, 400 + h / 2)
    put("florin", g, w, 24)
    w = L(440, 480)
    g = Glyph().ring(w * .10, 350 - w * .4, w * .90, 350 + w * .4, v * .92, h * .95)
    ck = L(56, 118)
    g.trap(0, 350 - w / 2, ck, w - ck, 350 + w / 2)
    g.trap(w - ck, 350 - w / 2, ck, 0, 350 + w / 2)
    inner = w * .4 - h * .95
    g = Glyph().ring(w * .10, 350 - w * .4, w * .90, 350 + w * .4, v * .92, h * .95)
    e = L(100, 118)
    for (x0, y0, x1_, y1_) in ((0, 350 - w / 2, e, 350 - w / 2 + e), (w - ck, 350 + w / 2 - e, w - e, 350 + w / 2),):
        pass
    g.trap(0, 350 - w / 2, ck, e, 350 - w / 2 + e + 14, ck).trap(w - ck, 350 - w / 2, ck, w - ck - e, 350 - w / 2 + e + 14, ck)
    g.trap(e, 350 + w / 2 - e - 14, ck, 0, 350 + w / 2, ck).trap(w - ck - e, 350 + w / 2 - e - 14, ck, w - ck, 350 + w / 2, ck)
    put("currency", g, w, 40)

    # reference marks
    w = L(360, 420)
    g = Glyph().rect(w / 2 - v / 2, -120, w / 2 + v / 2, CAP).rect(0, 470 - h / 2, w, 470 + h / 2)
    put("dagger", g, w, 30)
    g = Glyph().rect(w / 2 - v / 2, -120, w / 2 + v / 2, CAP).rect(0, 490 - h / 2, w, 490 + h / 2).rect(0, 90 - h / 2, w, 90 + h / 2)
    put("daggerdbl", g, w, 30)
    w = L(520, 580)
    pv = v * L(.88, .66)
    g = Glyph().rect(w - pv, -120, w, CAP).rect(w - pv * 2 - L(90, 84), -120, w - pv - L(90, 84), CAP)
    bx = w - pv - L(90, 84)
    g.add(Path(bx, CAP).l(bx * .66, CAP).hv(0, CAP * .70).vh(bx * .66, CAP * .40).l(bx, CAP * .40).segs)
    g.rect(bx - 4, CAP - h * .9, w - 4, CAP)
    put("paragraph", g, w, L(50, 40))
    # section: one half, turned about its centre. Each half's tail dies inside the other's spine.
    w, sv, st = L(404, 476), L(57, 124), L(51, 100)
    c, half, sl = 300, 412, .27
    gap = (2 * half - st) / 3               # distance between the four horizontal strokes
    tail_x = w * L(.76, .745)
    arm = Glyph().stroke([
        (w - sv / 2 - w * .015, c + half - L(176, 192), -.14, 1, dict(cut="h", w=sv)),
        (w * .5, c + half - st / 2, -1, 0, TERM), (sv / 2 + w * .015, c + gap * L(.98, .97), 0, -1),
        (w * .5, c + gap / 2, 1, -sl, dict(k=.68, bend=True)), (w - sv / 2 - w * .015, c - gap * .10, 0, -1, dict(k=.68, bend=True)),
        (tail_x, c - gap / 2 - sl * (tail_x - w / 2) * 1.05, -.78, -.62, dict(k=.68, s=.82, bend=True))], sv, st)
    g = Glyph().join(arm).join(arm.turn(w, 2 * c))
    put("section", g, w, L(40, 30))

    # circled
    w = 740 if not mono else 580
    rt, rh = L(46, 74), L(42, 66)
    if mono:
        rt, rh = L(42, 62), L(40, 58)
    k = w / 740
    ring_ = lambda: Glyph().ring(0, 350 - w / 2, w, 350 + w / 2, rt, rh, k=.555)
    e = Design(d.t * .8, "sans")
    e.set_stem(.96)
    cw = L(620, 664)
    sc = .50 * k
    put("copyright", ring_().join(e.g_C(cw).scale(sc), w / 2 - cw * sc / 2 - 4, 350 - 350 * sc), w, 30 if not mono else 10)
    cw = L(502, 562)
    put("registered", ring_().join(e.g_R(cw).scale(sc), w / 2 - cw * sc / 2 + 6, 350 - 350 * sc), w, 30 if not mono else 10)
    e = Design(min(1, d.t * .55 + .30), "sans")
    tw, mw = L(500, 562), L(694, 780)
    sc = .44 if not mono else .40
    gp = 34 if not mono else 18
    put("trademark", e.g_T(tw).scale(sc).join(e.g_M(mw).scale(sc), tw * sc + gp).shift(0, CAP * (1 - sc)), (tw + mw) * sc + gp, 28 if not mono else 8)

    # superiors, ordinals, fractions
    sc = .60
    sup = {}
    for n in ("one", "two", "three", "four"):
        sup[n] = _small(d, n, sc, CAP * (1 - sc) + 10)
    for n in DIGITS:
        g, w = _small(d, n, sc, 0)
        for suffix, y in ((".sups", CAP * (1 - sc) + 46), (".numr", CAP * (1 - sc)), (".dnom", 0), (".subs", -118)):
            put(n + suffix, g.shift(0, y), w, L(26, 20))
    for n, m in (("ordfeminine", "a"), ("ordmasculine", "o")):
        g, w = _small(d, m, .64, CAP - XH * .64)
        put(n, g.rect(0, CAP - XH * .64 - 56 - h * .7, w, CAP - XH * .64 - 56), w, L(28, 20))
    hw = L(56, 106)
    fw = 380
    put("fraction", Glyph().trap(0, 0, hw, fw - hw, CAP), fw, -100)
    for n, a_, b_ in (("onehalf", "one", "two"), ("onequarter", "one", "four"), ("threequarters", "three", "four")):
        sc = .56 if not mono else .43
        a, aw = _small(d, a_, sc, CAP * (1 - sc))
        b, bw = _small(d, b_, sc, 0)
        gap = 150 if not mono else 40
        tot = aw + bw + gap
        c0 = aw + gap / 2
        f2 = 380 if not mono else 320
        hf = hw if not mono else hw * .8
        put(n, a.join(b, aw + gap).trap(c0 - f2 / 2, 0, hf, c0 + f2 / 2 - hf, CAP), tot, 30 if not mono else 10)
    r = L(138, 158)
    put("degree", Glyph().ring(0, CAP + 10 - 2 * r, 2 * r, CAP + 10, L(52, 92), L(48, 84)), 2 * r, L(40, 28))
    g = d.g_u(L(404, 482)).rect(0, DESC, v, XH * .5)
    put("mu", g, L(404, 482), L(*SB["n"]))

    # arrows
    w = L(740, 780) if not mono else 540
    t, c, a, hx = h * .98, 350, L(210, 236) if not mono else L(186, 200), L(78, 156)
    if mono:
        hx = L(74, 138)
    ar = Glyph().rect(0, c - t / 2, w - hx * .55, c + t / 2)
    ar.poly((w, c), (w - a, c + a), (w - a - hx, c + a), (w - hx, c), (w - a - hx, c - a), (w - a, c - a))
    asb = 40 if not mono else 30
    put("arrowright", ar, w, asb)
    put("arrowleft", ar.flip(w), w, asb)
    vw = 2 * a
    up = ar.map(lambda x, y: (a + (y - c), 350 - w / 2 + x))
    put("arrowup", up, vw, asb)
    put("arrowdown", up.map(lambda x, y: (x, CAP - y)), vw, asb)
    w = L(500, 540) if not mono else 460
    k = t * .72
    put("arrowupright", Glyph().poly((0, k), (k, 0), (w - 12, w - 12 - k), (w - 12 - k, w - 12))
        .rect(w * .24, w - t, w, w).rect(w - t, w * .24, w, w).shift(0, 90), w, 50)

    # special letters -----------------------------------------------------
    W = lambda n: L(*SPEC[n][3]) if mono else L(*SPEC[n][0])
    sbn, sbo = L(*SB["n"]), L(*SB["o"])
    if mono:
        d.set_stem(.76)
    wo, we = (W("o"), W("e")) if not mono else (L(290, 312), L(290, 312))
    lap = d.v * 1.0
    if mono:
        aw = L(300, 320)
        put("ae", d.g_a(aw, 0, L(62, 66)).join(d.g_e(we), aw - lap), aw + we - lap, 10)
    else:
        aw = W("a")
        put("ae", d.g_a(aw, 0, L(62, 66)).join(d.g_e(we), aw - lap), aw + we - lap, (L(38, 24), sbo))
    put("oe", d.g_o(wo).join(d.g_e(we), wo - lap), wo + we - lap, sbo if not mono else 10)
    Ew = W("E") * (1 if not mono else .66)
    AW = L(470, 540) if not mono else L(300, 326)
    hw = d.L(71, 156) * d.f
    g = Glyph().join(d.g_E(Ew), AW - d.cv)
    g.trap(0, 0, hw, AW - d.cv * L(.35, .5), CAP, hw).rect(AW * L(.36, .38), L(170, 128), AW, L(170, 128) + d.ch * .92)
    put("AE", g, AW - d.cv + Ew, (12, L(*SB["E"])) if not mono else 6)
    OW = L(520, 560) if not mono else L(300, 322)
    g = Glyph().join(d.g_E(Ew), OW - d.cv)
    g.stroke([(OW - d.cv / 2, CAP - d.ch / 2, -1, 0), (OW * .62, CAP - d.ch / 2, -1, 0, LINE), (d.cv / 2, 350, 0, -1),
              (OW * .62, d.ch / 2, 1, 0), (OW - d.cv / 2, d.ch / 2, 1, 0, LINE)], d.cv, d.ch)
    put("OE", g, OW - d.cv + Ew, (L(*SB["O"]), L(*SB["E"])) if not mono else 8)
    d.set_stem(.96 if mono else 1)
    v, h, cv, ch = d.v, d.h, d.cv, d.ch
    for n, b, H, cap in (("oslash", "o", XH, 0), ("Oslash", "O", CAP, 1)):
        w = W(b)
        hw = L(62, 110) if not cap else L(66, 118)
        e = L(28, 26)
        put(n, getattr(d, "g_" + b)(w).trap(w * .08 - hw * .25, -e, hw, w * .92 - hw * .75, H + e), w, sbo if not cap else L(*SB["O"]))
    # sharp s
    w = L(438, 506) if not mono else L(446, 496)
    H = ASC
    g = Glyph().stroke([
        (v / 2, 0, 0, 1), (v / 2, H - L(190, 215), 0, 1, LINE), (w * .49, H + o - h / 2, 1, 0),
        (w * L(.90, .925) - v / 2, H * .755, 0, -1), (w * .56, H * L(.555, .56), -1, 0),
        (w * L(.40, .42), H * L(.555, .56), -1, 0, LINE)], v, h)
    g.stroke([(w * L(.40, .42), H * L(.555, .56), 1, 0), (w * .54, H * L(.555, .56), 1, 0, LINE), (w - v / 2, H * .285, 0, -1),
              (w * .54, h / 2, -1, 0), (w * L(.38, .42), h / 2, -1, 0, dict(line=True, cut="v"))], v, h)
    put("germandbls", g, w, (sbn, sbo))
    w = L(540, 604) if not mono else L(462, 508)
    H = CAP
    g = Glyph().stroke([
        (cv / 2, 0, 0, 1), (cv / 2, H * .62, 0, 1, LINE), (w * .48, H - ch / 2, 1, 0),
        (w * .72, H - ch / 2, 1, 0, LINE), (w * .95, H - ch / 2, 1, 0, LINE)], cv, ch)
    g.trap(w * L(.46, .40), H * .54, L(80, 170), w * .95 - L(90, 180), H - ch * .9, L(90, 180))
    g.stroke([(w * L(.40, .40), H * .53, 1, 0), (w * .55, H * .53, 1, 0, LINE), (w - cv / 2, H * .275, 0, -1),
              (w * .55, ch / 2, -1, 0), (w * L(.38, .41), ch / 2, -1, 0, dict(line=True, cut="v"))], cv, ch)
    put("uni1E9E", g, w, (L(*SB["H"]), L(*SB["O"])))
    w = W("o")
    g = Glyph().ring(0, -o, w, XH * L(.93, .94), v * 1.02, h)
    g.stroke([(w * .30, ASC - h * .3, 1, -.12), (w - v / 2, XH * .44, 0, -1, dict(k=.62))], v, h)
    g.trap(w * .28, ASC - L(168, 172), 0.1, w * .28, ASC - L(168, 172) + .1) if False else None
    ek = L(44, 76)
    g.poly((w * .30, ASC - L(172, 184)), (w * .30 + 6, ASC - L(172, 184) - ek), (w * .86, ASC - L(66, 60) - ek), (w * .86 - 6, ASC - L(66, 60)))
    put("eth", g, w, sbo)
    w = W("p")
    put("thorn", d.g_p(w).rect(0, 0, v, ASC), w, (sbn, sbo))
    by, bh = ASC - L(116, 134), h * L(.9, .74)
    w = W("d")
    ov = L(64, 60) if not mono else 40
    put("dcroat", d.g_d(w).rect(w - L(230, 290), by, w + ov, by + bh), w, (sbo, sbn))
    w = W("h")
    put("hbar", d.g_h(w).rect(-ov, by, L(230, 290), by + bh), w, sbn)
    w = W("l")
    tl = L(124, 150)
    g = d.g_l(w)
    cx_ = v / 2 if not d.slab else w * .515
    sk = L(60, 108)
    put("lslash", g.poly((cx_ - tl, 372 - 62 - sk / 2), (cx_ + tl, 372 + 62 - sk / 2), (cx_ + tl, 372 + 62 + sk / 2), (cx_ - tl, 372 - 62 + sk / 2)),
        w, L(92, 116) if not d.slab else L(40, 30))
    w = W("L")
    g = d.g_L(w)
    cx_ = cv / 2 + 20
    tl = L(130, 136)
    put("Lslash", g.poly((cx_ - tl, 340 - 80 - sk / 2), (cx_ + tl, 340 + 80 - sk / 2), (cx_ + tl, 340 + 80 + sk / 2), (cx_ - tl, 340 - 80 + sk / 2)),
        w, (L(*SB["H"]), L(*SB["E"])))
    for n, b, H, V in (("eng", "n", XH, v), ("Eng", "N", CAP, cv)):
        w = W(b)
        g = getattr(d, "g_" + b)(w)
        g.stroke([(w - V / 2, 60, 0, -1), (w - V / 2, L(-60, -30), 0, -1, LINE), (w * .60, DESC + h / 2, -1, 0),
                  (w * .44, DESC + h / 2, -1, 0, dict(line=True, cut="v"))], V, h)
        put(n, g, w, sbn if b == "n" else L(*SB["H"]))
    w = W("t")
    put("tbar", d.g_t(w).rect(w * .03, 250 - bh / 2 + 10, w * .90, 250 + bh / 2 + 10), w, L(*SB["t"]))
    w = W("T")
    put("Tbar", d.g_T(w).rect(w * .16, 330 - bh / 2, w * .84, 330 + bh / 2), w, L(24, 20))
    w = W("D")
    eg = d.g_D(w).rect(-L(70, 58), 350 - bh / 2, w * .52, 350 + bh / 2)
    for n in ("Eth", "Dcroat"):
        put(n, Glyph().join(eg), w, (L(80, 66), L(*SB["O"])))
    w = W("H")
    put("Hbar", d.g_H(w).rect(-L(60, 50), 540 - bh / 2 + 6, w + L(60, 50), 540 + bh / 2 + 6), w, L(78, 66))
    w = W("P")
    g = Glyph().rect(0, 0, cv, CAP)
    d.lobe(g, w, w * .55, CAP * L(.20, .175), CAP * L(.80, .81))
    put("Thorn", g, w, (L(*SB["H"]), L(*SB["O"])))
    w = W("k")
    put("kgreenlandic", d.kay(w, XH, XH, v, L(88, 188), L(80, 174), XH * L(.555, .655), L(14, 12), .72), w, (sbn, L(12, 6)))
    # ligatures: the crossbar runs through to the next letter
    if not mono:
        fw = L(262, 330) if not d.slab else L(352, 379)
        gf, fsb = d.g_f(fw), L(*SB["t"])
        st = L(*(SB["n"] if not d.slab else (24, 16)))
        parts = {"f": (gf, fw), "i": (d.g_i(W("i")), W("i")), "l": (d.g_l(W("l")), W("l"))}
        if d.slab:                              # narrow slabs, as in the single letters
            parts = {k: (getattr(d, "g_" + k)(L(292, 329)), L(292, 329)) if k != "f" else p for k, p in parts.items()}
        for seq in ("fi", "fl", "ff", "ffi", "ffl"):
            g, x = Glyph(), 0
            for i, c in enumerate(seq):
                pg, pw = parts[c]
                g.join(pg, x)
                nx = x + pw
                if i < len(seq) - 1:
                    gapw = L(*SB["E"]) if seq[i + 1] != "f" else L(4, -4)
                    g.rect(x + pw * .5, XH - h, nx + gapw + (v if not d.slab else pw * .3) * .5, XH)
                    nx += gapw
                x = nx
            put("_".join(seq), g, x, (fsb, L(*SB["n"]) if seq[-1] != "f" and not d.slab else fsb))
    else:
        a = L(300, 330)
        for c in "il":
            g = Glyph().join(d.g_f(a), 0)
            s2 = 520 - v
            g.rect(s2, 0, 520, XH if c == "i" else ASC).rect(a * .5, XH - h, s2 + 5, XH)
            if c == "i":
                d.dot(g, 520 - v / 2)
            put("f_" + c, g, 520, 10)

    # Dutch IJ, Catalan middle-dot L, n-apostrophe, long s
    def beside(a, b, gap, sc=1):
        (ga, wa), (gb, wb) = a, b
        return Glyph().join(ga).join(gb, wa + gap).scale(sc, 1), (wa + gap + wb) * sc
    if mono:
        x = Glyph().rect(0, 0, v, XH)
        d.dot(x, v / 2)
        ij, iw_ = beside((x, v), (d.g_j(L(330, 330)).map(lambda q, y: (q, y)), L(330, 330)), L(20, 6), 1)
        put("ij", ij, iw_, 10)
        put("IJ", *beside((Glyph().rect(0, 0, cv * .9, CAP), cv * .9), (d.g_J(L(350, 370)), L(350, 370)), L(40, 20)), 10)
    else:
        jw = L(*SPEC["j"][0]) if not d.slab else L(271, 328)
        iw_ = W("i") if not d.slab else L(292, 329)
        put("ij", *beside((d.g_i(iw_), iw_), (d.g_j(jw), jw), L(48, 16)), (sbn, sbn))
        Iw = W("I") if not d.slab else L(272, 310)
        put("IJ", *beside((d.g_I(Iw), Iw), (d.g_J(W("J")), W("J")), L(106, 80)), L(*SB["H"]))
    s2 = s * .92
    md = lambda x, y: Glyph().rect(x, y - s2 / 2, x + s2, y + s2 / 2)
    if mono:
        put("ldot", Glyph().join(d.g_l(W("l"))).join(md(W("l") - L(70, 106), 370)), W("l"), 10)
        w = W("L")
        put("Ldot", Glyph().join(d.g_L(w)).join(md(w * L(.55, .60), 390)), w, 10)
        nw = L(390, 420)
        put("napostrophe", d.g_n(nw).shift(L(120, 130)).join(_comma(d, 0, 0).scale(.80), 0, CAP - s * .6), nw + L(120, 130), 10)
    else:
        lw = W("l") if not d.slab else L(292, 329)
        dg = L(44, 28)
        put("ldot", d.g_l(lw).join(md(lw + dg, 330)), lw + dg + s2, (sbn, L(-16, -20)))
        w = W("L")
        put("Ldot", d.g_L(w).join(md(cv + L(130, 90), 360)), w, (L(*SB["H"]), L(*SB["E"])))
        put("napostrophe", d.g_n(W("n")).shift(s + L(30, 14)).join(_comma(d), 0, CAP + 20 - s), W("n") + s + L(30, 14), (L(38, 28), sbn))
    w = L(180, 236) if not mono else 300
    lx = v / 2 if not mono else 110 + v / 2
    g = Glyph().stroke([(lx, 0, 0, 1), (lx, ASC - L(150, 172), 0, 1, LINE), (w * .93, ASC - h / 2, 1, 0, dict(k=.62)),
                        (w, ASC - h / 2, 1, 0, dict(line=True, cut="v"))], v, h)
    put("longs", g, w, (sbn, L(4, 0)))
    w = W("e")
    put("schwa", d.g_e(w).turn(w, XH), w, sbo)
    w = L(600, 640) if not mono else L(490, 526)
    g = Glyph().stroke([(cv / 2, CAP * L(.42, .48), 0, -1), (w / 2, -o + ch / 2, 1, 0), (w - cv / 2, 350, 0, 1),
                        (w * .48, CAP + o - ch / 2, -1, 0), (cv / 2 + 6, CAP * L(.70, .68), -.16, -1, dict(cut="h", w=cv, k=.525))], cv, ch)
    put("Schwa", g.rect(cv / 2, CAP * L(.42, .48) - ch * .9, w - cv / 2, CAP * L(.42, .48)), w, L(*SB["O"]))
    w = W("v")
    put("turnedv", d.g_v(w).turn(w, XH), w, L(12, 6))

    # technical symbols
    w = L(436, 500)
    g = Glyph().ring(0, -o, w, XH * .92, v, h)
    g.stroke([(w * .16, ASC - h * .45, 1, .05), (w - v / 2, XH * .44, 0, -1, dict(k=.6))], v, h)
    put("partialdiff", g, w, sbo)
    w, y0, y1 = L(540, 590), -110, CAP
    hz = L(80, 180)
    g = Glyph().rect(0, y0, w, y0 + ch).rect(0, y1 - ch, w, y1)
    mx, my = w * L(.54, .58), (y0 + y1) / 2
    g.poly((0, y0 + ch * .5), (0, y0 + ch + 6), (mx - hz, my), (0, y1 - ch - 6), (0, y1 - ch * .5), (hz, y1 - ch * .5), (hz, y1 - ch),
           (mx, my), (hz, y0 + ch), (hz, y0 + ch * .5))
    put("summation", g, w, L(30, 20))
    w = L(600, 640) if not mono else 520
    c2 = cv if not mono else cv * .85
    put("product", Glyph().rect(w * .06, -110, w * .06 + c2, CAP).rect(w * .94 - c2, -110, w * .94, CAP).rect(0, CAP - ch, w, CAP), w, 30)
    w = L(560, 620) if not mono else 540
    hz = L(66, 138)
    g = Glyph().trap(w * .36 - hz * .5, -60, hz, w * .62, 800, hz).trap(w * .36 - hz * .5, -60, hz, w * .10, 400, hz)
    g.rect(w * .62, 800 - h, w, 800).rect(0, 400 - h, w * .10 + hz * .8, 400)
    put("radical", g, w, 14)
    w, hz = L(420, 470), L(84, 170)
    g = Glyph().poly((w / 2, -40), (w, 350), (w / 2, 740), (0, 350))
    g.poly((w / 2, -40 + hz * 1.45), (w - hz * .86, 350), (w / 2, 740 - hz * 1.45), (hz * .86, 350), hole=True)
    put("lozenge", g, w, 40)
    w = L(600, 670) if not mono else L(540, 570)
    hz, b_ = L(71, 160) * (1 if not mono else .93), L(76, 156) * (1 if not mono else .93)
    g = d.vee(w, CAP, hz, b_).turn(w, CAP).rect(hz * .4, 0, w - hz * .4, ch)
    for n in ("increment", "Delta"):
        put(n, Glyph().join(g), w, 12)
    w = L(640, 690) if not mono else L(520, 550)
    fo = w * L(.335, .33)
    g = Glyph()
    for sg_ in (0, 1):
        q = Glyph().stroke([(w / 2, CAP + o - ch / 2, -1, 0), (cv / 2 + 4, CAP * .55, 0, -1), (fo, ch * .55, .55, -.80, dict(k=.55))], cv, ch)
        q.rect(0, 0, fo + cv * .42, ch)
        g.join(q if not sg_ else q.flip(w))
    for n in ("Omega", "Ohm"):
        put(n, Glyph().join(g), w, L(44, 34) if not mono else 10)
    w = L(520, 580)
    g = Glyph().rect(0, XH - h, w, XH).rect(w * .16, 0, w * .16 + v * .96, XH - 5)
    g.stroke([(w * .72, XH - h * .5, 0, -1), (w * .72, L(130, 160), 0, -1, LINE), (w, h / 2, 1, 0, dict(k=.6))], v * .96, h)
    put("pi", g, w, 24)
    w = L(330, 420)
    g = Glyph().stroke([(0, -190 + h / 2, 1, 0), (w / 2, -40, 0, 1), (w / 2, 660, 0, 1, LINE), (w, 810 - h / 2, 1, 0)], v, h)
    put("integral", g, w, 20)
    e = Design(min(1, d.t * .8 + .16), "sans")
    Nw, ow = L(550, 600), L(300, 330)
    g = d.g_N(Nw)
    small = e.g_o(L(474, 532)).scale(.62)
    sw = L(474, 532) * .62
    g.join(small, Nw + L(50, 36), CAP - XH * .62 - 6).rect(Nw + L(50, 36), CAP - XH * .62 - 60 - h * .7, Nw + L(50, 36) + sw, CAP - XH * .62 - 60)
    w = Nw + L(50, 36) + sw
    if mono:
        g, w = g.scale(580 / w, 1), 580
    put("numero", g, w, (L(*SB["H"]), L(28, 20)) if not mono else 10)
    pr = Glyph().trap(0, CAP - qh, qw * .72, L(60, 66), CAP + 20, qw)
    prw = L(60, 66) + qw
    put("minute", pr, prw, L(30, 20))
    pg = qw * .72 + L(60, 66)
    put("second", Glyph().join(pr).join(pr, pg), prw + pg, L(30, 20))
    dw = L(248, 268) if not mono else 330
    put("nonbreakinghyphen", dash(dw), dw, L(42, 34))
    put("figuredash", dash(480), 480, 40)
    put("horizontalbar", dash(900 if not mono else 600), 900 if not mono else 600, 30 if not mono else 0)
    for n, w in (("enspace", 500), ("emspace", 1000), ("figurespace", L(560, 612)), ("thinspace", 160), ("hairspace", 80), ("narrownbspace", 160)):
        put(n, Glyph(), w, 0)
    put("modapostrophe", Glyph().join(rq), s, qs)
    put("okina", Glyph().join(lq), s, qs)

    out.update(keyboard.keys(d))

    # case-sensitive forms, contextual colon, and two-cell arrows / relations
    for n, dy in CASE.items():
        g, adv = out[n]
        out[n + ".case"] = (g.shift(0, dy), adv)
    for n in ("arrowleft", "arrowright", "notequal", "lessequal", "greaterequal"):
        g, adv = out[n]
        out[n + ".dlig"] = (Glyph().join(g), adv)
    d.set_stem(1)
    return out


# ------------------------------------------------------------------- accents
def accents(d, wave_t=None):
    """Marks centred on x=0. Top marks sit for x-height; bottom marks at y=0."""
    L, v, h, o = d.L, d.v, d.h, d.o
    y = XH + L(70, 52)
    a = {}
    ah, aw = L(136, 142), L(74, 150)
    a["acute"] = Glyph().trap(-L(58, 100), y, L(62, 118), L(66, 104) - aw, y + ah, aw)
    a["grave"] = a["acute"].flip(0)
    cw, ct = L(140, 196), L(66, 126)
    a["circumflex"] = Glyph().trap(-cw, y, ct, -ct * .62, y + ah, ct * 1.24).trap(cw - ct, y, ct, -ct * .62, y + ah, ct * 1.24)
    a["caron"] = a["circumflex"].map(lambda x, q: (x, 2 * y + ah - q))
    s, dy = v + L(14, -12), L(84, 122)
    gp = L(52, 30)
    a["dieresis"] = Glyph().rect(-gp - s, y + 6, -gp, y + 6 + dy).rect(gp, y + 6, gp + s, y + 6 + dy)
    a["dotaccent"] = Glyph().rect(-s / 2 - 3, y + 6, s / 2 + 3, y + 6 + dy)
    mw = L(134, 170)
    a["macron"] = Glyph().rect(-mw, y + 24, mw, y + 24 + h * .86)
    r = L(92, 120)
    a["ring"] = Glyph().ring(-r, y - 16, r, y - 16 + 2 * r, L(44, 70), L(42, 66))
    bw, bt = L(136, 176), h * .9
    a["breve"] = Glyph().stroke([(-bw + bt / 2, y + ah, .08, -1, dict(cut="h", w=bt)), (0, y + bt / 2 - 6, 1, 0),
                                 (bw - bt / 2, y + ah, .08, 1, dict(cut="h", w=bt))], bt, bt)
    tw, ta, tt = L(154, 200), L(34, 28), L(52, 88)
    m = y + ah / 2
    a["tilde"] = Glyph().stroke([
        (-tw + tt * .45, m - ta - 14, .1, 1, dict(cut="h", w=tt * .9)), (-tw * .45, m + ta, 1, 0), (0, m, .88, -.42, dict(k=.5)),
        (tw * .45, m - ta, 1, 0, dict(k=.5)), (tw - tt * .45, m + ta + 14, .1, 1, dict(cut="h", w=tt * .9))], tt, tt)
    hu = Glyph().trap(-30, y, L(56, 100), L(66, 74) - 30, y + ah, L(66, 118))
    st = L(122, 146)
    a["hungarumlaut"] = Glyph().join(hu, -st * .62).join(hu, st * .38)
    k = L(50, 84)
    a["cedilla"] = Glyph().rect(-k * .42, -L(74, 66), k * .42, 6).stroke([
        (-k * .42, -L(62, 62), 1, 0), (L(18, 22), -L(62, 62), 1, 0, LINE), (L(66, 78), -L(128, 128), 0, -1), (L(6, 0), -L(194, 200), -1, 0),
        (-L(86, 112), -L(186, 190), -1, .08, dict(cut="v"))], k, k * .82)
    a["ogonek"] = Glyph().stroke([
        (L(26, 26), 8, -.62, -.78), (-L(44, 50), -L(112, 104), 0, -1), (L(20, 16), -L(186, 190), 1, 0),
        (L(82, 104), -L(176, 180), 1, .1, dict(cut="v"))], k * 1.02, k * .86)
    a["commaaccent"] = _comma(d).scale(.86).shift(-s * .46, -L(140, 178))
    a["dotbelow"] = Glyph().rect(-s / 2, -L(70, 60) - dy, s / 2, -L(70, 60))
    a["macronbelow"] = Glyph().rect(-mw, -L(80, 66) - h * .86, mw, -L(80, 66))
    a["circumflexbelow"] = a["circumflex"].shift(0, -y - ah - L(62, 50))
    a["dblgrave"] = a["hungarumlaut"].flip(0)
    a["invertedbreve"] = a["breve"].map(lambda x, q: (x, 2 * y + ah - q))
    a["turnedcomma"] = a["commaaccent"].turn(0, y - L(140, 178) + L(66, 100))
    a["caronalt"] = _comma(d).scale(.92).shift(0, ASC - s * .92)
    return a
