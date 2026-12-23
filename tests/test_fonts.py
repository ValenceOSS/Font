"""Checks on the built files in dist/. Run after scripts/build.py."""
import codecs
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
VAR = sorted((ROOT / "dist/desktop/variable").glob("*.ttf"))
ALL = VAR + sorted((ROOT / "dist/desktop").glob("[ot]tf/*.[ot]tf"))
ids = lambda p: p.name

CODEPAGES = ["latin-1", "cp1026", "cp1140", "cp1250", "cp1252", "cp1254", "cp1257", "iso8859-2", "iso8859-3", "iso8859-4",
             "iso8859-9", "iso8859-13", "iso8859-15", "iso8859-16", "mac_latin2"]
# Adobe Latin-1 (Standard) beyond ISO Latin-1
ADOBE = "ŁłŒœŠšŸŽžıƒˆˇ˘˙˚˛˜˝–—‘’‚“”„†‡•…‰‹›⁄€™−ﬁﬂ"
LANGUAGES = """afr sqi asa eus bem bez bos cat ceb cgg ksh cor cos hrv ces dan nld ebu eng epo est fao fil fin fra fur
glg lug deu guz hun isl ido smn ind ina gle ita jav kaj dyo kea kal kln kam kik kin kmr lav lit jbo nds dsb luo ltz luy
jmc mgh kde mlg zlm mlt glv mri mer mfe nde sme nso nob nno nya nyn oci orm pol por ron roh rof run rwk saq sag sbp srd
gla seh ksb sna slk slv xog som hsb nbl sot spa swh ssw swe gsw dav trv teo tso tsn tur tuk vun wln wae cym fry wol xho zul""".split()
GF_CODES = {"sqi": "sq", "est": "et", "lav": "lv", "nob": "nb", "nno": "nn", "orm": "om"}
FEATURES = set("calt case ccmp dlig dnom frac liga locl numr ordn pnum rlig sinf subs sups tnum zero ss01 kern mark".split())
WIDTH_CHANGING = {"liga", "rlig", "pnum", "tnum", "zero", "kern"}


def shape(path, text, features=None, lang=None):
    font = hb.Font(hb.Face(path.read_bytes()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if lang:
        buf.language = lang
    hb.shape(font, buf, features or {})
    order = TTFont(path).getGlyphOrder()
    return [order[i.codepoint] for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def find(name):
    return ROOT / "dist/desktop/variable" / name


SANS, SEMI, MONO = find("ValenceSans[wght].ttf"), find("ValenceSemiMono[wght].ttf"), find("ValenceMono[wght].ttf")


@pytest.mark.parametrize("path", VAR, ids=ids)
def test_codepages(path):
    cmap = TTFont(path).getBestCmap()
    for cp in CODEPAGES:
        chars = {codecs.decode(bytes([b]), cp, "ignore") for b in range(256)}
        missing = [c for c in chars if c and ord(c) >= 32 and not 0x7F <= ord(c) < 0xA0 and ord(c) not in cmap and c != "\uf8ff"]
        assert not missing, (cp, missing)
    assert not [c for c in ADOBE if ord(c) not in cmap]


@pytest.mark.parametrize("path", VAR, ids=ids)
def test_languages(path):
    from gflanguages import LoadLanguages
    from hyperglot.languages import Languages
    from hyperglot.parse import parse_chars
    cmap, hyper, gf = TTFont(path).getBestCmap(), Languages(), LoadLanguages()
    problems = {}
    for code in LANGUAGES:
        orths = [o for o in (hyper[code].get("orthographies", []) if code in hyper else []) if o.get("script") == "Latin"]
        if orths:
            chars = parse_chars(orths[0]["base"])
        else:                                   # macrolanguages Hyperglot files under another code
            lang = gf[f"{GF_CODES.get(code, code)}_Latn"]
            chars = lang.exemplar_chars.base.replace("{", "").replace("}", "").split()
            if code == "trv":                   # Taroko: neither source lists an alphabet; it uses unaccented Latin
                chars = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
        assert chars, code
        missing = [c for c in chars if any(ord(x) not in cmap for x in c)]
        if missing:
            problems[code] = missing
    assert not problems


@pytest.mark.parametrize("path", ALL, ids=ids)
def test_features_present(path):
    f = TTFont(path)
    tags = {r.FeatureTag for t in ("GSUB", "GPOS") for r in f[t].table.FeatureList.FeatureRecord}
    want = FEATURES - WIDTH_CHANGING if "ValenceMono" in path.name else FEATURES
    assert want <= tags, want - tags


def test_feature_behaviour():
    s = lambda t, **k: shape(SANS, t, **k)[0]
    assert s("1920x1080")[4] == "multiply" and s("0x1F")[1] == "x"
    assert s("10:45")[2] == "colon.case" and s("a:b")[1] == "colon"
    assert s("1/2", features={"frac": True}) == ["one.numr", "fraction", "two.dnom"]
    assert s("23/456", features={"frac": True}) == ["two.numr", "three.numr", "fraction", "four.dnom", "five.dnom", "six.dnom"]
    assert s("office")[1] == "f_f_i"
    assert s("l·l") == ["ldot", "l"]
    assert s("ş", lang="ro") == ["uni0219"] and s("ş", lang="tr") == ["uni015F"]
    assert s("i", lang="tr") == ["i.loclTRK"]
    assert s("íj", lang="nl") == ["uni00ED", "jacute"]
    assert s("2a", features={"ordn": True})[1] == "ordfeminine"
    assert s("->", features={"dlig": True}) == ["arrowright.dlig"]
    assert s("(", features={"case": True}) == ["parenleft.case"]
    assert s("0", features={"zero": True}) == ["zeroslash"]
    assert s("0", features={"zero": True, "tnum": True}) == ["zeroslash.alt"]
    assert s("i\u0323\u0301")[0] in ("i", "uni1ECB", "dotlessi")
    for tag, sfx in (("numr", ".numr"), ("dnom", ".dnom"), ("sups", ".sups"), ("subs", ".subs"), ("sinf", ".subs")):
        assert s("7", features={tag: True}) == ["seven" + sfx]


def test_tabular_figures():
    for path, feat in ((SANS, {"tnum": True}), (SEMI, {}), (MONO, {})):
        assert len(set(shape(path, "0123456789", feat)[1])) == 1
    assert len(set(shape(SANS, "0123456789")[1])) > 1
    assert len(set(shape(SEMI, "0123456789", {"pnum": True})[1])) > 1


@pytest.mark.parametrize("path", [p for p in ALL if "ValenceMono" in p.name], ids=ids)
def test_mono_is_fixed_pitch(path):
    f = TTFont(path)
    widths = {f["hmtx"][g][0] for g in f.getBestCmap().values() if not 0x300 <= next(u for u, n in f.getBestCmap().items() if n == g) <= 0x36F}
    assert widths == {600}
    assert f["post"].isFixedPitch
    assert sum(shape(path, "a -> b != 10:45", {"dlig": True})[1]) == 15 * 600


@pytest.mark.parametrize("path", ALL, ids=ids)
def test_metadata(path):
    f = TTFont(path)
    n = lambda i: f["name"].getDebugName(i)
    assert "Open Font License" in n(13) and n(14) == "https://openfontlicense.org" and "Valence Font Project" in n(0)
    assert f["OS/2"].fsType == 0
    assert f["hhea"].ascent == f["OS/2"].sTypoAscender and f["hhea"].descent == f["OS/2"].sTypoDescender
    glyf = f.getGlyphSet()
    from fontTools.pens.boundsPen import BoundsPen
    for g in f.getBestCmap().values():
        b = BoundsPen(glyf)
        glyf[g].draw(b)
        if b.bounds:
            assert b.bounds[3] <= f["OS/2"].usWinAscent and b.bounds[1] >= -f["OS/2"].usWinDescent, g


@pytest.mark.parametrize("path", [p for p in ALL if p.suffix == ".ttf"], ids=ids)
def test_flat_ends_sit_on_the_lines(path):
    """Only round letters may overshoot the baseline, x-height, ascender and descender."""
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(path)
    glyphs, cmap = f.getGlyphSet(), f.getBestCmap()

    def edge(ch, i):
        pen = BoundsPen(glyphs)
        glyphs[cmap[ord(ch)]].draw(pen)
        return round(pen.bounds[i])

    for letters, i, line in (("trfhnmkxvwzil", 1, 0), ("rvwxyz", 3, 512), ("fhklijbd", 3, 736), ("pqyj", 1, -192), ("AEFHIKLMNTVWXYZ", 1, 0), ("AEFHIKLMNTVWXYZ", 3, 700)):
        assert {c: edge(c, i) for c in letters} == dict.fromkeys(letters, line)


@pytest.mark.parametrize("path", VAR, ids=ids)
def test_mac_modifier_keys(path):
    cmap = TTFont(path).getBestCmap()
    assert not [c for c in "⌘⌥⌃" if ord(c) not in cmap]


def test_web_package():
    import json
    import re
    web = ROOT / "dist/web"
    package = json.loads((web / "package.json").read_text())
    assert package["name"] == "@valenceoss/font" and package["license"] == "OFL-1.1"
    assert package["repository"]["url"] == "git+https://github.com/ValenceOSS/Font.git"   # npm matches this, case included
    assert f"@{package['version']}/" in (web / "README.md").read_text()
    used = set()
    for sheet in web.glob("*.css"):
        for url in re.findall(r'url\("(.+?)"\)', sheet.read_text()):
            assert (web / url).is_file(), url
            used.add((web / url).resolve())
    assert used == {p.resolve() for p in web.rglob("*.woff2")}
    assert "otf" in package["files"]
    otf = {p.name: p.read_bytes() for p in (web / "otf").iterdir()}
    assert len(otf) == 30 and otf == {p.name: p.read_bytes() for p in (ROOT / "dist/desktop/otf").iterdir()}


def test_lowercase_spacing_is_even():
    """Gap between the ink of two letters, as shaped, in the built bold and regular."""
    for weight, arm, close, stem in (("Bold", 36, 36, 52), ("Regular", 56, 42, 86)):
        path = ROOT / f"dist/desktop/ttf/ValenceSans-{weight}.ttf"
        font = TTFont(path)
        glyf, hmtx, cmap = font["glyf"], font["hmtx"], font.getBestCmap()
        hbfont = hb.Font(hb.Face(path.read_bytes()))

        def gap(pair):
            buf = hb.Buffer()
            buf.add_str(pair)
            buf.guess_segment_properties()
            hb.shape(hbfont, buf)
            a, b = (cmap[ord(c)] for c in pair)
            return buf.glyph_positions[0].x_advance - glyf[a].xMax + hmtx[b][1]

        for pairs, want, slack in ((("rm", "rn", "rr"), arm, 4),        # arm to stem
                                   (("rt", "ry", "vv", "tt"), close, 6),  # arm to arm
                                   (("er", "ms", "no"), stem, 8)):        # curve to stem
            for pair in pairs:
                assert abs(gap(pair) - want) <= slack, (weight, pair, gap(pair))
