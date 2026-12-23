"""Build every distributable: python scripts/build.py [--fast]

dist/
  desktop/  static OTF + TTF, variable TTF     -> Valence-<version>-Desktop.zip
  web/      WOFF2 (variable + static), CSS, package.json -> Valence-<version>-Web.zip
            plus otf/, which only the npm package carries
--fast compiles only the variable fonts, for the local tester.
"""
import json
import shutil
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sources"))

from fontTools.otlLib.builder import buildStatTable  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402

from valence.build import FAMILIES, VERSION, WEIGHTS, build_sources  # noqa: E402

DIST, WORK = ROOT / "dist", ROOT / "build"
FAST = "--fast" in sys.argv


def fontmake(*args):
    r = subprocess.run([sys.executable, "-m", "fontmake", *map(str, args), "--verbose", "WARNING"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout + r.stderr)


def finish_ttf(font):
    """Unhinted fonts still need gasp + prep so Windows smooths them in both axes."""
    gasp = newTable("gasp")
    gasp.version, gasp.gaspRange = 1, {0xFFFF: 0x000F}
    font["gasp"] = gasp
    prep = newTable("prep")
    prep.program = ttProgram.Program()
    prep.program.fromAssembly(["PUSHW[]", "511", "SCANCTRL[]", "PUSHB[]", "4", "SCANTYPE[]"])
    font["prep"] = prep
    font["head"].flags |= 1 << 3


def finish_variable(path, italic):
    font = TTFont(path)
    finish_ttf(font)
    for g in font["glyf"].glyphs.values():       # contours overlap on purpose
        g.expand(font["glyf"])
        if g.numberOfContours > 0:
            g.flags[0] |= 0x40
    buildStatTable(font, [
        dict(tag="wght", name="Weight", ordering=0, values=[
            dict(value=w, name=n, **(dict(flags=2, linkedValue=700) if w == 400 else {})) for w, n in WEIGHTS.items()]),
        dict(tag="ital", name="Italic", ordering=1, values=[
            dict(value=1, name="Italic") if italic else dict(value=0, name="Roman", flags=2, linkedValue=1)]),
    ], elidedFallbackName=2)
    font.save(path)


def woff2(src, dst):
    f = TTFont(src)
    f.flavor = "woff2"
    dst.parent.mkdir(parents=True, exist_ok=True)
    f.save(dst)


def css():
    var, static = [], []
    for family in FAMILIES.values():
        stem = family.replace(" ", "")
        for italic in (False, True):
            style = "italic" if italic else "normal"
            sfx = "-Italic" if italic else ""
            var.append(f'@font-face {{\n  font-family: "{family}";\n  src: url("./variable/{stem}{sfx}[wght].woff2") format("woff2");\n'
                       f"  font-weight: 300 700;\n  font-style: {style};\n  font-display: swap;\n}}\n".replace("[wght]", "-Variable"))
            for w, n in WEIGHTS.items():
                name = (n + ("Italic" if italic else "")).replace("RegularItalic", "Italic")
                static.append(f'@font-face {{\n  font-family: "{family}";\n  src: url("./static/{stem}-{name}.woff2") format("woff2");\n'
                              f"  font-weight: {w};\n  font-style: {style};\n  font-display: swap;\n}}\n")
    return "\n".join(var), "\n".join(static)


def zip_dir(src, out, prefix):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, f"{prefix}/{p.relative_to(src)}")


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    desk, web, varout = DIST / "desktop", DIST / "web", DIST / "desktop" / "variable"
    varout.mkdir(parents=True)
    sources = build_sources(WORK / "sources")

    def variable(ds):
        out = varout / f"{ds.stem}[wght].ttf"
        fontmake("-m", ds, "-o", "variable", "--output-path", out)
        finish_variable(out, "Italic" in ds.stem)
        woff2(out, web / "variable" / f"{ds.stem}-Variable.woff2")
        return out

    def static(ds):
        tmp = WORK / "static" / ds.stem
        shutil.rmtree(tmp, ignore_errors=True)
        fontmake("-m", ds, "-i", "-o", "ttf", "otf", "--output-dir", tmp)
        for p in sorted(tmp.iterdir()):
            dst = desk / p.suffix[1:] / p.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            f = TTFont(p)
            if p.suffix == ".ttf":
                finish_ttf(f)
            f.save(dst)
            if p.suffix == ".ttf":
                woff2(dst, web / "static" / f"{p.stem}.woff2")

    with ThreadPoolExecutor() as ex:
        list(ex.map(variable, sources))
        if not FAST:
            list(ex.map(static, sources))

    v, s = css()
    (web / "valence.css").write_text(v)
    if FAST:
        return
    (web / "valence-static.css").write_text(s)
    (web / "package.json").write_text(json.dumps({
        "name": "@valenceoss/font", "version": VERSION, "description": "Valence Sans, Semi Mono and Mono web fonts",
        "license": "OFL-1.1", "homepage": "https://github.com/ValenceOSS/Font", "style": "valence.css",
        "repository": {"type": "git", "url": "git+https://github.com/ValenceOSS/Font.git"},
        "exports": {".": "./valence.css", "./*": "./*"},
        "keywords": ["font", "typeface", "webfont", "variable-font", "monospace", "woff2", "valence"],
        "publishConfig": {"access": "public"},
        "files": ["variable", "static", "otf", "*.css", "OFL.txt"], "sideEffects": ["*.css"],
    }, indent=2) + "\n")
    (web / "README.md").write_text((ROOT / "packaging/README.md").read_text().replace("VERSION", VERSION))
    for d in (desk, web):
        shutil.copy(ROOT / "OFL.txt", d)
    zip_dir(desk, DIST / f"Valence-{VERSION}-Desktop.zip", "Valence")
    zip_dir(web, DIST / f"Valence-{VERSION}-Web.zip", "valence-web")
    shutil.copytree(desk / "otf", web / "otf")      # npm only: the web zip stays web fonts
    print(f"Valence {VERSION}: {len(list(desk.rglob('*.?tf')))} desktop fonts, {len(list(web.rglob('*.woff2')))} web fonts")


if __name__ == "__main__":
    main()
