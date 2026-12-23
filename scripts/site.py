"""Assemble the tester into build/site from dist/web. Add --serve to open it locally."""
import functools
import http.server
import json
import shutil
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
out = ROOT / "build" / "site"
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(ROOT / "site", out)
shutil.copytree(ROOT / "dist/web/variable", out / "fonts/variable")
shutil.copy(ROOT / "dist/web/valence.css", out / "fonts")
cmap = TTFont(ROOT / "dist/desktop/variable/ValenceSans[wght].ttf").getBestCmap()
(out / "glyphs.json").write_text(json.dumps([u for u in sorted(cmap) if unicodedata.category(chr(u))[0] not in "ZCM"]))

if "--serve" in sys.argv:
    class Handler(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def log_message(self, *a):
            pass

    print("Tester: http://localhost:4173", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", 4173), functools.partial(Handler, directory=out)).serve_forever()
