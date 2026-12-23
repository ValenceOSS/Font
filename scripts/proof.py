"""proof.py OUT SIZE TEXT Family:weight...  - stack renders of one text into build/proof/OUT.png (needs hb-view, Pillow)."""
import subprocess
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent
out, size, text, *fonts = sys.argv[1:]
(root / "build/proof").mkdir(parents=True, exist_ok=True)
ims = []
for i, f in enumerate(fonts):
    fam, w = f.split(":")
    png = root / f"build/proof/_{out}{i}.png"
    subprocess.run(["hb-view", f"--font-size={size}", "--margin=14", f"--variations=wght={w}",
                    str(root / f"dist/desktop/variable/Valence{fam}[wght].ttf"), text, "-o", str(png)], check=True)
    ims.append(Image.open(png).convert("RGB"))
sheet = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims)), "white")
y = 0
for im in ims:
    sheet.paste(im, (0, y))
    y += im.height
sheet.save(root / f"build/proof/{out}.png")
