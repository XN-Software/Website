"""Draws the link preview images in assets/social, one per page.

Each is 1200 by 630, on paper, with the lockup from the brand kit as it is,
Newsreader for the words and XN One for the small parts, following DESIGN.md.

    python3 -m pip install pillow cairosvg fonttools brotli
    python3 tools/make-social-images.py
"""

import io
import os
import tempfile

import cairosvg
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "social")

W, H = 1200, 630
S = 2  # drawn at twice the size, then scaled down, for clean edges
M = 80  # the margin on every side

PAPER = "#F4F1EA"
INK = "#1E1D1A"
INK_2 = "#5E5A52"
INK_3 = "#6C675D"
RULE = "#D9D3C6"
CLAY = "#A4502F"

TAGLINE = "Free to use, open to read, yours to keep."

_tmp = tempfile.mkdtemp()


def _woff2(name):
    src = os.path.join(ROOT, "assets", "fonts", "newsreader", name + ".woff2")
    dst = os.path.join(_tmp, name + ".ttf")
    if not os.path.exists(dst):
        font = TTFont(src)
        font.flavor = None
        font.save(dst)
    return dst


def serif(size, italic=False, weight=400):
    path = _woff2("newsreader-italic" if italic else "newsreader")
    font = ImageFont.truetype(path, size * S)
    font.set_variation_by_axes([weight, min(72, size)])
    return font


def xn(size, weight="Regular"):
    path = os.path.join(ROOT, "assets", "fonts", "xn-one", f"XNOne-{weight}.ttf")
    return ImageFont.truetype(path, size * S)


def lockup(height):
    with open(os.path.join(ROOT, "assets", "brand", "xn-software-lockup-black.svg")) as f:
        svg = f.read().replace("#000000", INK)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_height=height * S)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def run(draw, x, y, parts):
    """Draws pieces of text side by side on one baseline: (text, font, colour)."""
    for text, font, colour in parts:
        draw.text((x * S, y * S), text, font=font, fill=colour, anchor="ls")
        x += draw.textlength(text, font=font) / S
    return x


def label(draw, y, words, accent_first=False):
    """A label like the site's: XN One, with Newsreader's middle dot between words."""
    font, dot = xn(22), serif(22)
    parts = []
    for i, word in enumerate(words):
        if i:
            parts.append(("  ·  ", dot, INK_3))
        parts.append((word, font, CLAY if accent_first and i == 0 else INK_3))
    run(draw, M, y, parts)


def card(name, draw_body):
    img = Image.new("RGBA", (W * S, H * S), PAPER)
    mark = lockup(40)
    img.alpha_composite(mark, (M * S, M * S))
    draw = ImageDraw.Draw(img)
    draw_body(draw)
    # A hairline, then the line, as in the site's footer.
    draw.rectangle([M * S, 500 * S, (W - M) * S, 500 * S + S - 1], fill=RULE)
    run(draw, M, 556, [(TAGLINE, xn(24), INK_2)])
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(os.path.join(OUT, name), optimize=True)
    print("wrote", os.path.relpath(os.path.join(OUT, name), ROOT))


def home(draw):
    label(draw, 232, ["Free", "Open source", "Local first"])
    big, big_i = serif(76), serif(76, italic=True)
    run(draw, M - 3, 322, [("Software to help you", big, INK)])
    run(draw, M - 3, 404, [("build beyond", big_i, CLAY), (".", big, INK)])


def brand(draw):
    label(draw, 232, ["Brand kit", "Logo, colour, type"], accent_first=True)
    run(draw, M - 3, 322, [("The XN Software", serif(76), INK)])
    run(draw, M - 3, 404, [("brand kit", serif(76, italic=True), INK)])


def font(draw):
    label(draw, 232, ["Typeface", "3 weights", "SIL Open Font License"], accent_first=True)
    run(draw, M - 4, 352, [("XN One", xn(104), INK)])
    run(draw, M, 422, [("A free rounded sans, drawn from the XN logo.", serif(32), INK_2)])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    card("xn-software.png", home)
    card("brand-kit.png", brand)
    card("xn-one.png", font)
