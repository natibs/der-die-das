"""Google Play feature graphic (1024x500) in the app icon's style."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from render import BLUE, GREEN, RED, font, foreground

W, H, SS = 1024, 500, 2
INK, MUTED = (0x11, 0x18, 0x27), (0x4B, 0x55, 0x63)


def inter(px, weight):
    return font('Inter.ttf', px, {'Optical size': 32, 'Weight': weight})


def feature_graphic():
    w, h = W * SS, H * SS
    # Background: the icon's white -> pale blue, plus faint article-colour glows
    bg = Image.new('RGB', (w, h), (0xFF, 0xFF, 0xFF))
    grad = Image.linear_gradient('L').rotate(90).resize((w, h))
    bg = Image.composite(Image.new('RGB', (w, h), (0xE8, 0xF3, 0xFF)), bg, grad)
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    for (cx, cy, r), c in (((0.10, 0.15, 0.22), BLUE), ((0.95, 0.25, 0.20), GREEN), ((0.80, 1.05, 0.22), RED)):
        g.ellipse([(cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w], fill=c + (34,))
    glow = glow.filter(ImageFilter.GaussianBlur(70 * SS))
    img = Image.alpha_composite(bg.convert('RGBA'), glow)

    # The icon's liquid D (with er / as / ie and the question mark)
    d = 520 * SS
    icon = foreground(d, 1.0)
    img.alpha_composite(icon, (40 * SS, (h - d) // 2))

    # Title: Der · Die · Das in the article colours
    t = ImageDraw.Draw(img)
    x, y = 470 * SS, 175 * SS
    title = inter(64 * SS, 800)
    dot = inter(64 * SS, 400)
    for i, (word, c) in enumerate((('Der', BLUE), ('Die', RED), ('Das', GREEN))):
        if i:
            t.text((x, y), ' · ', font=dot, fill=MUTED, anchor='ls')
            x += t.textlength(' · ', font=dot)
        t.text((x, y), word, font=title, fill=c, anchor='ls')
        x += t.textlength(word, font=title)

    body = inter(28 * SS, 400)
    for i, line in enumerate(('Type any German noun.', 'See its article, plural and translation.')):
        t.text((470 * SS, (250 + i * 42) * SS), line, font=body, fill=INK if i == 0 else MUTED, anchor='ls')

    small = inter(20 * SS, 500)
    t.text((470 * SS, 365 * SS), 'Works offline  ·  50+ languages  ·  No ads', font=small, fill=MUTED, anchor='ls')
    return img.convert('RGB').resize((W, H), Image.LANCZOS)


if __name__ == '__main__':
    out = Path(sys.argv[1])
    feature_graphic().save(out, optimize=True)
    print(out, Image.open(out).size)
