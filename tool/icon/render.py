"""Renders the Der Die Das app icon (canvas option I) to PNGs.

Coordinates are in the 108-unit Android adaptive-icon grid, same as the SVG
on the design canvas. Everything is drawn at 4x and downsampled.

Regenerate (needs Pillow; fonts are from github.com/google/fonts, OFL):
  mkdir -p tool/icon/fonts && cd tool/icon/fonts
  curl -Lo Fraunces.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf"
  curl -Lo Quicksand.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/quicksand/Quicksand%5Bwght%5D.ttf"
  cd ../../.. && python3 tool/icon/export.py .
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS = Path(__file__).parent / 'fonts'
BLUE, GREEN, RED = (0x00, 0x79, 0xCA), (0x1F, 0x9D, 0x55), (0xDF, 0x21, 0x4F)
SS = 4  # supersampling factor


def font(name, size_px, axes):
    f = ImageFont.truetype(str(FONTS / name), size_px)
    names = [a['name'] if isinstance(a['name'], str) else a['name'].decode() for a in f.get_variation_axes()]
    f.set_variation_by_axes([axes.get(n, a['default']) for n, a in zip(names, f.get_variation_axes())])
    return f


def background(px):
    """Light diagonal gradient #FFFFFF -> #E8F3FF."""
    v = Image.linear_gradient('L')  # top -> bottom
    g = ImageChops.add(v, v.transpose(Image.Transpose.TRANSPOSE), scale=2).resize((px, px))
    a, b = Image.new('RGB', (px, px), (0xFF, 0xFF, 0xFF)), Image.new('RGB', (px, px), (0xE8, 0xF3, 0xFF))
    return Image.composite(b, a, g).convert('RGBA')


def foreground(px, scale=1.0):
    """The D with its blended colors, endings and question mark, on transparent."""
    big = px * SS
    u = big / 108  # pixels per grid unit

    def P(x, y):  # grid point -> pixel, scaled about the centre
        return ((54 + (x - 54) * scale) * u, (54 + (y - 54) * scale) * u)

    k = scale * u  # pixels per unit after scaling

    # Liquid fill: pale base + three blurred blobs
    fill = Image.new('RGBA', (big, big), (0xF4, 0xE9, 0xFF, 255))
    blobs = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(blobs)
    for (cx, cy, r), c in (((32, 32, 24), BLUE), ((76, 54, 22), GREEN), ((46, 84, 24), RED)):
        x, y = P(cx, cy)
        d.ellipse([x - r * k, y - r * k, x + r * k, y + r * k], fill=c + (255,))
    blobs = blobs.filter(ImageFilter.GaussianBlur(9 * k))
    fill = Image.alpha_composite(fill, blobs)

    # D mask: stem rectangle + right half-disc
    mask = Image.new('L', (big, big), 0)
    m = ImageDraw.Draw(mask)
    m.rectangle([*P(26, 22), *P(49.5, 86)], fill=255)
    m.pieslice([*P(17, 22), *P(81, 86)], -90, 90, fill=255)
    out = Image.new('RGBA', (big, big), (0, 0, 0, 0))
    out.paste(fill, (0, 0), mask)

    # White text with a soft shadow
    text = Image.new('L', (big, big), 0)
    t = ImageDraw.Draw(text)
    serif = font('Fraunces.ttf', round(15 * k), {'Optical Size': 36, 'Weight': 400, 'Softness': 0, 'Wonky': 0})
    for word, y in (('er', 41), ('as', 58.5), ('ie', 76)):
        t.text(P(39, y), word, font=serif, fill=255, anchor='ls')
    t.text(P(67, 67), '?', font=font('Quicksand.ttf', round(30 * k), {'Weight': 500}), fill=255, anchor='ms')

    shadow = text.filter(ImageFilter.GaussianBlur(0.8 * k))
    shadow = ImageChops.offset(shadow, 0, round(0.6 * k)).point(lambda v: int(v * 0.35))
    out = Image.alpha_composite(out, Image.merge('RGBA', (*(Image.new('L', (big, big), 0),) * 3, shadow)))
    white = Image.new('RGBA', (big, big), (255, 255, 255, 255))
    white.putalpha(text)
    out = Image.alpha_composite(out, white)
    return out.resize((px, px), Image.LANCZOS)


def full_icon(px, scale=1.0):
    return Image.alpha_composite(background(px), foreground(px, scale))


if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    full_icon(1024).save(out / 'preview-1024.png')
