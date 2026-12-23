"""Assemble UFO masters and designspaces from the drawings."""
import math
import os
import shutil
import unicodedata
from pathlib import Path

import ufoLib2
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor

from .geometry import Glyph, lerp
from .glyphs import ASC, CAP, DESC, FIG, MONO_ADVANCE, SB, SPEC, XH, Design
from .symbols import CASE, DIGITS, UNICODES, accents, symbols

VERSION = os.environ.get("VALENCE_VERSION", "0.1.2")
FAMILIES = {"sans": "Valence Sans", "semi": "Valence Semi Mono", "mono": "Valence Mono"}
WEIGHTS = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}
SLANT = 10
COPYRIGHT = "Copyright 2026 The Valence Font Project Authors (https://github.com/ValenceOSS/Font)"
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")

MARKS = {
    0x300: "grave", 0x301: "acute", 0x302: "circumflex", 0x303: "tilde", 0x304: "macron",
    0x306: "breve", 0x307: "dotaccent", 0x308: "dieresis", 0x30A: "ring", 0x30B: "hungarumlaut",
    0x30C: "caron", 0x326: "commaaccent", 0x327: "cedilla", 0x328: "ogonek", 0x30F: "dblgrave", 0x311: "invertedbreve",
    0x323: "dotbelow", 0x331: "macronbelow", 0x32D: "circumflexbelow",
}
BELOW = {"commaaccent", "cedilla", "ogonek", "dotbelow", "macronbelow", "circumflexbelow"}
RANGES = [(0xC0, 0x17F), (0x1CD, 0x1FF), (0x200, 0x233), (0x1E00, 0x1EF9)]
# x of attachment as a fraction of ink width where the centre is wrong
TOP = {"d": .5, "b": .5, "h": .22, "k": .2, "t": .4, "f": .6, "L": .22, "J": .72, "a": .47, "E": .53, "F": .5, "r": .58, "c": .52, "C": .52, "G": .52, "e": .505}
LOW = {"a": .86, "e": .64, "A": .90, "E": .80, "u": .84, "U": .55, "i": .5, "I": .5, "o": .55, "O": .55}


def _spec(name, style, t):
    """(ink width, left bearing, right bearing, stem factor) for a letter or figure."""
    if name in FIG:
        w = lerp(*FIG[name], t)
        if style == "mono":
            w = lerp(w, min(w, lerp(446, 492, t)), 1)
            if name == "one":
                w = lerp(420, 470, t)
            return w, (MONO_ADVANCE - w) / 2, (MONO_ADVANCE - w) / 2, .95
        adv = lerp(560, 612, t) if style == "sans" else lerp(580, 606, t)
        return w, (adv - w) / 2, (adv - w) / 2, 1
    sw, l, r, mw, f = SPEC[name]
    s, m = lerp(*sw, t), lerp(*mw, t)
    sl, sr = lerp(*SB[l], t), lerp(*SB[r], t)
    if style == "sans":
        return s, sl, sr, 1
    bias = {"r": 8, "f": -4, "t": 4, "j": -30, "k": 10, "L": 14, "E": 8, "F": 10, "P": 12, "J": -12, "a": 4}.get(name, 0)
    if style == "mono":
        slack = MONO_ADVANCE - m
        k = max(-18, min(18, (sl - sr) * .22)) + bias * .8
        return m, slack / 2 + k, slack / 2 - k, f
    if name in ("i", "l", "dotlessi", "f", "r", "t", "j", "dotlessj", "I"):
        n = {"j": .82, "dotlessj": .82, "r": .82, "f": .80, "t": .84}.get(name, .68)
        w = m * n
        return w, lerp(30, 20, t) + bias * .4, lerp(30, 18, t), 1
    return lerp(s, m, .5), lerp(sl, (MONO_ADVANCE - m) / 2, .4), lerp(sr, (MONO_ADVANCE - m) / 2, .4), (1 + f) / 2


def _fit(g, left, right):
    """Space a letter from its actual outline: curves often stop short of the nominal width."""
    x0, _, x1, _ = g.bounds()
    return g.shift(left - x0), x1 - x0 + left + right


def _one_metrics(style):
    """(left edge, ink width) of the tabular 1 at Light and Bold."""
    lefts, widths = [], []
    for t in (0, 1):
        w, l, _, f = _spec("one", style, t)
        d = Design(t, style)
        x0, _, x1, _ = d.g_one(w).shift(l).bounds()
        lefts.append(x0)
        widths.append(x1 - x0)
    return tuple(lefts), tuple(widths)


ONE_LEFT, ONE_INK = {}, {}
for _s in ("sans", "semi"):
    ONE_LEFT[_s], ONE_INK[_s] = _one_metrics(_s)


def master_glyphs(style, t):
    """Every glyph of one master: {name: (Glyph, advance)}, plus the cmap."""
    d = Design(t, style)
    out, cmap = {}, {}
    figs = list(FIG)
    for name in list(SPEC) + figs + ["a1"]:
        w, l, r, f = _spec("d" if name == "a1" else name, style, t)
        d.set_stem(f)
        g = getattr(d, "g_" + name)(w)
        k = TOP.get(name, .5)
        g.anchors.setdefault("top", (w * k, XH if name.islower() else CAP))
        if "dot" in g.anchors:
            g.anchors["top"] = (g.anchors.pop("dot")[0], XH)
        if name in ("b", "d", "h", "k", "l", "f", "t"):
            g.anchors["top"] = (g.anchors["top"][0], ASC if name != "t" else XH + 140)
        g.anchors["bottom"] = (w * (.5 if name not in ("r", "f", "k") or style != "sans" else
                                    {"r": .13, "f": .42, "k": .52}[name]), 0)
        g.anchors["ogonek"] = (w * LOW.get(name, .6), 0)
        out[name] = _fit(g, l, r) if style != "mono" and name not in FIG else (g.shift(l), w + l + r)
    d.set_stem(1)
    names = "zero one two three four five six seven eight nine".split()
    for i, n in enumerate(names):
        cmap[0x30 + i] = n
    for n in SPEC:
        if len(n) == 1:
            cmap[ord(n)] = n
    # figures are drawn tabular; derive the proportional set, and make it the Sans default
    if style != "mono":
        for n in names + ["zeroslash"]:
            g, adv = out[n]
            sb = lerp(*((40, 28) if n != "one" else (44, 34)), t)
            old = (adv - lerp(*FIG[n], t)) / 2
            if n == "one":
                w = lerp(*ONE_INK[style], t)
                prop = (g.shift(sb - lerp(*ONE_LEFT[style], t)), w + sb + lerp(74, 58, t))
            else:
                prop = (g.shift(sb - old), adv - 2 * old + 2 * sb)
            out[n], out[n + ".alt"] = (prop, (g, adv)) if style == "sans" else ((g, adv), prop)
    if style == "mono":                      # slashed zero is the default when alignment matters
        out["zero"], out["zeroslash"] = out["zeroslash"], out["zero"]

    for n, (g, adv) in symbols(d).items():
        if style == "mono":
            cells = 2 if n.endswith(".dlig") else 1     # a two-character ligature keeps two columns
            g = g.shift((MONO_ADVANCE * cells - adv) / 2)
            adv = MONO_ADVANCE * cells
        out[n] = (g, adv)
    marks = accents(d)
    d.set_stem(1)
    for n, u in UNICODES.items():
        if n in ("dieresis", "macron", "cedilla", "circumflex", "caron", "breve", "dotaccent",
                 "ring", "ogonek", "tilde", "hungarumlaut", "acute", "grave"):
            g = marks[n]
            x0, _, x1, _ = lerp_bounds(n, t)
            sb = lerp(40, 28, t)
            adv = MONO_ADVANCE if style == "mono" else x1 - x0 + 2 * sb
            out[n] = (Glyph().join(g, adv / 2 - (x0 + x1) / 2 if style == "mono" else sb - x0), adv)
        cmap[u if isinstance(u, int) else ord(u)] = n

    # precomposed letters
    for lo, hi in RANGES:
        for u in range(lo, hi + 1):
            if u in cmap:
                continue
            dec = unicodedata.normalize("NFD", chr(u))
            if len(dec) != 2 or ord(dec[1]) not in MARKS:
                continue
            base, mark = dec[0], MARKS[ord(dec[1])]
            if mark == "cedilla" and base in "GgKkLlNnRr":
                mark = "commaaccent"
            if base == "g" and mark == "commaaccent":
                mark = "turnedcomma"
            if mark == "caron" and base in "dltL":
                mark = "caronalt"
            src = {"i": "dotlessi", "j": "dotlessj"}.get(base) if mark not in BELOW else None
            src = src or cmap.get(ord(base))
            if src is None:
                continue
            g, adv = out[src]
            for k, y in (("top", XH if base.islower() else CAP), ("bottom", 0), ("ogonek", 0)):
                g.anchors.setdefault(k, (adv / 2, y))
            name = f"uni{u:04X}"
            comp = Glyph()
            comp.contours = list(g.contours)
            comp.anchors = {k: p for k, p in g.anchors.items() if k == "top"}
            if mark == "caronalt":
                x = {"d": adv - lerp(48, 34, t), "l": g.anchors["top"][0] + lerp(62, 98, t), "t": g.anchors["top"][0] + lerp(66, 118, t), "L": g.anchors["top"][0] + lerp(120, 130, t)}[base]
                dy = {"L": CAP - ASC, "t": 26}.get(base, 0)
                if style == "mono" and base in "dl":
                    f = lerp(.90, .80, t)
                    comp.contours = Glyph().join(g).scale(f, 1).contours
                    x = lerp(505, 462, t) if base == "d" else lerp(400, 398, t)
                extra = {"d": 118, "l": 128, "t": 40, "L": 0}[base] if style != "mono" else 0
                if style == "mono":
                    x = min(x, 600 - lerp(74, 128, t))
                comp.join(marks[mark].scale(1 if style != "mono" else lerp(.95, .86, t), 1), x, dy)
                adv += extra
            else:
                a = g.anchors["top"] if mark not in BELOW else g.anchors["ogonek" if mark == "ogonek" else "bottom"]
                comp.join(marks[mark], a[0], a[1] - (XH if mark not in BELOW else 0) - (14 if a[1] >= CAP and mark not in BELOW else 0))
            out[name] = (comp, adv)
            cmap[u] = name

    for u, n in MARKS.items():
        g = Glyph()
        g.contours = list(marks[n].contours)
        g.anchors = {"_bottom": (0, 0)} if n in BELOW and n != "ogonek" else ({"_ogonek": (0, 0)} if n == "ogonek" else {"_top": (0, XH), "top": (0, XH + 200)})
        out[f"uni{u:04X}"] = (g, 0)
        cmap[u] = f"uni{u:04X}"
    v = lerp(50, 90, t)
    out[".notdef"] = (Glyph().rect(60, 0, 540, CAP).poly((60 + v, v), (60 + v, CAP - v), (540 - v, CAP - v), (540 - v, v), hole=True), 600)
    return out, cmap


def lerp_bounds(name, t):
    """Bounds that interpolate linearly so spacing accents stay compatible."""
    return accents(Design(t))[name].bounds()


# ---------------------------------------------------------------------- kerning
LEFT_CLASSES = {  # glyphs whose *right* side matches the leader
    "A": "A", "D": "DO", "E": "E", "F": "F", "K": "K", "L": "L", "P": "P", "R": "R", "S": "S", "T": "T",
    "U": "U", "V": "V", "W": "W", "Y": "Y", "Z": "Z", "a": "a", "o": "obpe", "c": "c", "f": "f", "k": "k",
    "n": "hmn", "r": "r", "s": "s", "t": "t", "v": "v", "w": "w", "x": "x", "y": "y", "z": "z", "J": "J", "X": "X", "C": "C", "G": "G",
}
RIGHT_CLASSES = {  # glyphs whose *left* side matches the leader
    "A": "A", "O": "OCGQ", "S": "S", "T": "T", "V": "V", "W": "W", "X": "X", "Y": "Y", "Z": "Z", "J": "J",
    "a": "a", "o": "ocdeq", "g": "g", "s": "s", "t": "t", "v": "v", "w": "w", "x": "x", "y": "y", "z": "z", "n": "nmr", "u": "u", "f": "f",
}
PUNCT_L = {"period": ["period", "comma", "ellipsis"], "hyphen": ["hyphen", "endash", "emdash"], "quoteright": ["quoteright", "quotedblright"], "quoteleft": ["quoteleft", "quotedblleft"], "quotesingle": ["quotesingle", "quotedbl"], "slash": ["slash"]}


def _profile(glyph, adv, right):
    """Distance from the advance edge to the ink at 25-unit steps of height."""
    ys = list(range(-180, 740, 20))
    prof = [None] * len(ys)
    for poly in glyph.flatten():
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if y0 == y1:
                continue
            for i, y in enumerate(ys):
                if min(y0, y1) <= y + 10.01 <= max(y0, y1):
                    x = x0 + (x1 - x0) * (y + 10.01 - y0) / (y1 - y0)
                    e = adv - x if right else x
                    prof[i] = e if prof[i] is None else min(prof[i], e)
    return prof


def _gap(a, b):
    """Optical gap between two profiles: mean of capped distances, and the minimum."""
    cap, ds, lo = 200, [], 999
    for i, (p, q) in enumerate(zip(a, b)):
        near = [r[j] for r in (a,) for j in (i - 1, i, i + 1) if 0 <= j < len(r) and r[j] is not None]
        near2 = [r[j] for r in (b,) for j in (i - 1, i, i + 1) if 0 <= j < len(r) and r[j] is not None]
        if near and near2:
            lo = min(lo, min(near) + min(near2))
        if 0 <= -180 + 20 * i <= 510:
            ds.append(min(cap, (cap if p is None else p) + (cap if q is None else q)))
    return sum(ds) / len(ds), lo


def kerning(glyphs, t):
    L = {k: [c for c in v] for k, v in LEFT_CLASSES.items()} | {k: v for k, v in PUNCT_L.items()}
    R = {k: [c for c in v] for k, v in RIGHT_CLASSES.items()} | {k: v for k, v in PUNCT_L.items()}
    lp = {k: _profile(*glyphs[k], True) for k in L}
    rp = {k: _profile(*glyphs[k], False) for k in R}
    ref = _gap(_profile(*glyphs["n"], True), _profile(*glyphs["o"], False))[0]
    kern = {}
    punct = set(PUNCT_L)
    for a in L:
        for b in R:
            if a in punct and b in punct:
                continue
            if not (a.isupper() or b.isupper() or a in "rfkvwxyct" or b in "vwxyt" or a in punct or b in punct):
                continue
            mean, lo = _gap(lp[a], rp[b])
            k = (ref + lerp(10, 6, t) - mean) * .80
            k = min(k, 0)
            k = max(k, lerp(-105, -100, t))
            # Never let ink get closer than this. Lowercase pairs that would nearly touch, like
            # rt and vv, are pushed apart too, but less in the light where they have air inside.
            lower = a.islower() and b.islower()
            floor = lerp(62, 36, t) if lower else lerp(28, 12, t)
            if lo + k < floor:
                k = min(0, floor - lo)
                if lower:
                    k = max(k, lerp(44, 36, t) - lo)
            kern[a, b] = round(k)
    return kern, L, R


def _groups(classes, glyphs, cmap, prefix):
    rev = {}
    for u, n in cmap.items():
        dec = unicodedata.normalize("NFD", chr(u))
        if len(dec) == 2 and n.startswith("uni") and dec[1] != "\u030c" or len(dec) == 2 and dec[0] not in "dltL":
            rev.setdefault(dec[0], []).append(n)
    out = {}
    for k, members in classes.items():
        ms = []
        for m in members:
            ms.append(m)
            ms += rev.get(m, []) if len(m) == 1 else []
        out[f"public.{prefix}.{k}"] = ms
    return out


def features(style, alts, glyphs):
    """OpenType layout. Mono leaves out anything that would change a column width."""
    mono, sans = style == "mono", style == "sans"
    tops = " ".join(f"uni{u:04X}" for u, n in MARKS.items() if n not in BELOW)
    row = lambda ns, sfx="": "[" + " ".join(n + sfx for n in ns) + "]"
    figs = DIGITS + ["zeroslash"]
    fea = [f"""
languagesystem DFLT dflt;
languagesystem latn dflt;
languagesystem latn TRK;
languagesystem latn AZE;
languagesystem latn CRT;
languagesystem latn ROM;
languagesystem latn MOL;
languagesystem latn NLD;
languagesystem latn CAT;
@topmarks = [{tops}];
@fig = {row(DIGITS)};
@nonzero = {row(DIGITS[1:])};
@numr = {row(DIGITS, ".numr")};
@dnom = {row(DIGITS, ".dnom")};
@sups = {row(DIGITS, ".sups")};
@subs = {row(DIGITS, ".subs")};

feature ccmp {{
  sub [i i.loclTRK]' @topmarks by dotlessi;
  sub j' @topmarks by dotlessj;
}} ccmp;

feature locl {{
  script latn;
  language TRK; sub i by i.loclTRK;
  language AZE; sub i by i.loclTRK;
  language CRT; sub i by i.loclTRK;
  language ROM; lookup ro {{ sub [uni015E uni015F uni0162 uni0163] by [uni0218 uni0219 uni021A uni021B]; }} ro;
  language MOL; lookup ro;
  language NLD; sub uni00ED j' by jacute; sub uni00CD J' by Jacute;
}} locl;

feature frac {{
  lookup fslash {{ sub slash by fraction; }} fslash;
  lookup fnumr {{ sub @fig by @numr; }} fnumr;
  lookup fdnom {{ sub [fraction @dnom] @numr' by @dnom; }} fdnom;
}} frac;
feature numr {{ sub @fig by @numr; }} numr;
feature dnom {{ sub @fig by @dnom; }} dnom;
feature sups {{ sub @fig by @sups; }} sups;
feature subs {{ sub @fig by @subs; }} subs;
feature sinf {{ sub @fig by @subs; }} sinf;
feature ordn {{
  sub @fig [a A]' by ordfeminine;
  sub @fig [o O]' by ordmasculine;
}} ordn;
feature case {{ sub {row(CASE)} by {row(CASE, ".case")}; }} case;
"""]
    if not mono:
        tab, prop = (figs, [n + ".alt" for n in figs])
        if sans:
            tab, prop = prop, tab
        fea.append(f"feature tnum {{ sub {row(prop)} by {row(tab)}; }} tnum;\n"
                   f"feature pnum {{ sub {row(tab)} by {row(prop)}; }} pnum;\n"
                   "feature zero { sub [zero zero.alt] by [zeroslash zeroslash.alt]; } zero;\n"
                   "feature rlig {\n  sub l' periodcentered' l by ldot;\n  sub L' periodcentered' L by Ldot;\n} rlig;\n"
                   "feature liga {\n  sub f f i by f_f_i; sub f f l by f_f_l; sub f f by f_f; sub f i by f_i; sub f l by f_l;\n} liga;\n")
    # 1920x1080 gets a real multiplication sign; 0x1F stays hexadecimal
    times = "" if mono else "  sub @fig zero x' @fig by multiply;\n  sub @nonzero x' @fig by multiply;\n"
    fea.append("feature calt {\n" + times + "  sub @fig colon' @fig by colon.case;\n} calt;\n")
    fea.append("feature dlig {\n  sub hyphen greater by arrowright.dlig;\n  sub less hyphen by arrowleft.dlig;\n"
               "  sub exclam equal by notequal.dlig;\n  sub less equal by lessequal.dlig;\n"
               "  sub greater equal by greaterequal.dlig;\n} dlig;\n")
    fea.append('feature ss01 { featureNames { name "Single-storey a"; };\n'
               + "".join(f"  sub {a} by {b};\n" for a, b in alts.items()) + "} ss01;\n")
    if mono:
        fea.append('feature ss02 { featureNames { name "Plain zero"; }; sub zero by zeroslash; } ss02;\n')
    return "".join(fea)


def _write(font, name, g, adv, slant, compat_round):
    k = math.tan(math.radians(slant))
    gl = font.newGlyph(name)
    gl.width = round(adv)
    f = lambda p: (round(p[0] + (p[1] - XH / 2) * k), round(p[1]))
    pen = gl.getPen()
    for segs, _ in g.contours:
        pts = [f(p) for s in segs for p in s[1:]]
        for s in segs:
            q = [f(p) for p in s[1:]]
            {"m": pen.moveTo, "l": pen.lineTo, "c": pen.curveTo}[s[0]](*q)
        pen.closePath()
    for n, p in g.anchors.items():
        x, y = f(p)
        gl.appendAnchor({"name": n, "x": x, "y": y})


def make_master(style, t, italic, pairs=None):
    glyphs, cmap = master_glyphs(style, t)
    font = ufoLib2.Font()
    i = font.info
    wght = round(300 + 400 * t)
    i.familyName, i.styleName = FAMILIES[style], (WEIGHTS[wght] + (" Italic" if italic else "")).replace("Regular Italic", "Italic")
    i.unitsPerEm, i.xHeight, i.capHeight, i.ascender, i.descender = 1000, XH, CAP, ASC, DESC
    i.versionMajor, minor, patch = (int(p) for p in VERSION.split("-")[0].split("."))
    i.versionMinor = minor * 100 + patch
    i.copyright, i.openTypeNameLicense, i.openTypeNameLicenseURL = COPYRIGHT, LICENSE, "https://openfontlicense.org"
    i.openTypeNameDesigner = i.openTypeNameManufacturer = "The Valence Font Project Authors"
    i.openTypeNameManufacturerURL = i.openTypeNameDesignerURL = "https://github.com/ValenceOSS/Font"
    i.openTypeOS2VendorID, i.openTypeOS2Type = "VLNC", []
    i.openTypeOS2Selection = [7]             # USE_TYPO_METRICS
    i.openTypeHheaAscender = i.openTypeOS2TypoAscender = 960
    i.openTypeHheaDescender = i.openTypeOS2TypoDescender = -240
    i.openTypeHheaLineGap = i.openTypeOS2TypoLineGap = 0
    i.openTypeOS2WinAscent, i.openTypeOS2WinDescent = 1000, 300
    i.openTypeOS2WeightClass = wght
    i.postscriptUnderlinePosition, i.postscriptUnderlineThickness = -110, 60
    i.italicAngle = -SLANT if italic else 0
    if style == "mono":
        i.postscriptIsFixedPitch = True
        i.openTypeOS2Panose = [2, 11, 0, 9, 0, 0, 0, 0, 0, 0]

    # a's single-storey twin gets an accented set too
    alts = {"a": "a.ss01"}
    a1, adv = glyphs.pop("a1")
    glyphs["a.ss01"] = (a1, adv)
    marks = accents(Design(t, style))
    for u in (0xE0, 0xE1, 0xE2, 0xE3, 0xE4, 0xE5, 0x101, 0x103, 0x105):
        dec = unicodedata.normalize("NFD", chr(u))
        m = MARKS[ord(dec[1])]
        g = Glyph()
        g.contours = list(a1.contours)
        p = a1.anchors["ogonek"] if m in BELOW else a1.anchors["top"]
        g.join(marks[m], p[0], 0)
        glyphs[f"uni{u:04X}.ss01"] = (g, adv)
        alts[f"uni{u:04X}"] = f"uni{u:04X}.ss01"

    for n, base in (("jacute", "dotlessj"), ("Jacute", "J")):
        src, adv = glyphs[base]
        x, y = src.anchors["top"]
        glyphs[n] = (Glyph().join(src).join(marks["acute"], x, y - XH), adv)
    glyphs["i.loclTRK"] = glyphs["i"]

    order = [".notdef", "space"] + sorted(n for n in glyphs if n not in (".notdef", "space"))
    rev = {}
    for u, n in cmap.items():
        rev.setdefault(n, []).append(u)
    for n in order:
        g, adv = glyphs[n]
        _write(font, n, g, adv, SLANT if italic else 0, None)
        font[n].unicodes = sorted(rev.get(n, []))
    font.lib["public.glyphOrder"] = order
    font.lib["public.openTypeCategories"] = {
        n: "mark" if n in {f"uni{u:04X}" for u in MARKS} else "base" for n in order if glyphs[n][0].anchors}
    font.features.text = features(style, alts, glyphs)
    if style != "mono":
        kern, L, R = kerning(glyphs, t)
        font.groups.update(_groups(L, glyphs, cmap, "kern1"))
        font.groups.update(_groups(R, glyphs, cmap, "kern2"))
        return font, kern
    return font, {}


def build_sources(out="build/sources"):
    out = Path(out)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    paths = []
    for style, family in FAMILIES.items():
        for italic in (False, True):
            base = family.replace(" ", "") + ("-Italic" if italic else "")
            made = [make_master(style, t, italic) for t in (0, .25, 1)]
            masters = [m for m, _ in made]
            if style != "mono":
                ks = [k for _, k in made]
                scale = 1 if style == "sans" else .5
                for m, k in zip(masters, ks):
                    m.kerning.update({(f"public.kern1.{a}", f"public.kern2.{b}"): round(v * scale if v < 0 else v) for (a, b), v in k.items()
                                      if max(abs(q[a, b]) for q in ks) >= 8})
            ds = DesignSpaceDocument()
            ax = AxisDescriptor(tag="wght", name="Weight", minimum=300, default=400, maximum=700)
            ds.addAxis(ax)
            for m, w in zip(masters, (300, 400, 700)):
                fn = f"{base}-{w}.ufo"
                m.save(out / fn, overwrite=True)
                ds.addSource(SourceDescriptor(path=str(out / fn), filename=fn, name=fn, location={"Weight": w},
                                              familyName=family, styleName=m.info.styleName))
            for w, n in WEIGHTS.items():
                sn = (n + (" Italic" if italic else "")).replace("Regular Italic", "Italic")
                rib = {"Regular": "regular", "Italic": "italic", "Bold": "bold", "Bold Italic": "bold italic"}.get(sn)
                ds.addInstance(InstanceDescriptor(
                    name=f"{family} {sn}", familyName=family, styleName=sn, location={"Weight": w},
                    postScriptFontName=f"{family.replace(' ', '')}-{sn.replace(' ', '')}",
                    filename=f"instances/{family.replace(' ', '')}-{sn.replace(' ', '')}.ufo",
                    styleMapFamilyName=family if rib else f"{family} {n}",
                    styleMapStyleName=rib or ("italic" if italic else "regular")))
            p = out / f"{base}.designspace"
            ds.write(p)
            paths.append(p)
    return paths


if __name__ == "__main__":
    for p in build_sources():
        print(p)
