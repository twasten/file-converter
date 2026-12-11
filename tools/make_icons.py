"""Draws the app icons: a sheet of paper with a turning arrow on the converter's red.

Run from the project folder:  python tools/make_icons.py
Writes web/icons/*.png and web/icons/icon.svg.
"""
from pathlib import Path
from PIL import Image, ImageDraw

RED = (229, 71, 47)
WHITE = (255, 255, 255)
INK = (21, 22, 26)
OUT = Path(__file__).resolve().parent.parent / "web" / "icons"
S = 1024  # draw large, then scale down for smooth edges


def draw(maskable: bool) -> Image.Image:
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if maskable:
        d.rectangle([0, 0, S, S], fill=RED)       # full bleed: the OS cuts its own shape
        k = 0.78                                    # keep the drawing inside the safe zone
    else:
        d.rounded_rectangle([0, 0, S, S], radius=S * 0.22, fill=RED)
        k = 1.0
    c = S / 2

    def p(x, y):  # coordinates on a 1024 grid, scaled around the centre
        return (c + (x - 512) * k, c + (y - 512) * k)

    # sheet of paper with a folded corner
    d.polygon([p(300, 200), p(620, 200), p(724, 304), p(724, 824), p(300, 824)], fill=WHITE)
    d.polygon([p(620, 200), p(620, 304), p(724, 304)], fill=(240, 190, 180))
    # two arrows: one in, one out
    w = 46 * k
    d.line([p(380, 470), p(600, 470)], fill=INK, width=int(w))
    d.polygon([p(600, 420), p(660, 470), p(600, 520)], fill=INK)
    d.line([p(644, 620), p(424, 620)], fill=INK, width=int(w))
    d.polygon([p(424, 570), p(364, 620), p(424, 670)], fill=INK)
    return im


def save(im: Image.Image, name: str, size: int, flat: bool = False):
    out = im.resize((size, size), Image.LANCZOS)
    if flat:  # iOS ignores transparency and adds its own rounded corners
        bg = Image.new("RGB", out.size, RED)
        bg.paste(out, mask=out.split()[3])
        out = bg
    out.save(OUT / name)


OUT.mkdir(parents=True, exist_ok=True)
plain, mask = draw(False), draw(True)
save(plain, "icon-192.png", 192)
save(plain, "icon-512.png", 512)
save(mask, "maskable-512.png", 512)
save(mask, "apple-touch-icon.png", 180, flat=True)
(OUT / "icon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">'
    '<rect width="1024" height="1024" rx="225" fill="#e5472f"/>'
    '<path d="M300 200h320l104 104v520H300z" fill="#fff"/>'
    '<path d="M620 200v104h104z" fill="#f0beb4"/>'
    '<path d="M380 470h220M644 620H424" stroke="#15161a" stroke-width="46"/>'
    '<path d="M600 420l60 50-60 50zM424 570l-60 50 60 50z" fill="#15161a"/></svg>',
    encoding="utf-8",
)
print("icons written to", OUT)
