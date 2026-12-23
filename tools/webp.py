"""Rebuild the .webp files the game downloads from the .png originals. Needs Pillow."""
from pathlib import Path
import re
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / "index.html").read_text()
names = [n for k in ("BGK", "CIK") for n in re.findall(r"'(\w+)'", re.search(k + r"=\[(.*?)\]", html)[1])]
before = after = 0
for path in [ROOT / "sprites.png", *(ROOT / "castle" / f"{n}.png" for n in names)]:
    out = path.with_suffix(".webp")
    # The atlas alpha drives hit detection, so it must stay exact.
    options = {"lossless": True, "exact": True} if path.stem == "sprites" else {"quality": 88, "alpha_quality": 100}
    Image.open(path).convert("RGBA").save(out, method=6, **options)
    before += path.stat().st_size
    after += out.stat().st_size
print(f"{len(names) + 1} images: {before / 1e6:.2f} MB -> {after / 1e6:.2f} MB")
