import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw
from render import background, foreground, full_icon

repo = Path(sys.argv[1])
res = repo / 'android/app/src/main/res'
FG_SCALE = 0.82  # keeps the D's square stem corners inside the 66dp safe circle

for dpi, f in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
    d = res / f'mipmap-{dpi}'
    d.mkdir(parents=True, exist_ok=True)
    foreground(round(48 * f)).save(d / 'ic_launcher.png', optimize=True)       # Android 7 and older, no backdrop
    foreground(round(108 * f), FG_SCALE).save(d / 'ic_launcher_foreground.png', optimize=True)

# No white backdrop: the adaptive icon's background layer is transparent.
(res / 'drawable-nodpi' / 'ic_launcher_background.png').unlink(missing_ok=True)

any26 = res / 'mipmap-anydpi-v26'
any26.mkdir(exist_ok=True)
(any26 / 'ic_launcher.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/transparent" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
</adaptive-icon>
''')

store = repo / 'store'
store.mkdir(exist_ok=True)
full_icon(512).convert('RGB').save(store / 'play-store-icon-512.png', optimize=True)

# Preview: what a Pixel launcher shows (72dp viewport, circle mask)
px = 432
icon = foreground(px, FG_SCALE)
crop = icon.crop((72, 72, 360, 360))
mask = Image.new('L', crop.size, 0)
ImageDraw.Draw(mask).ellipse([0, 0, *crop.size], fill=255)
crop.putalpha(ImageChops.multiply(crop.getchannel('A'), mask))
prev = Image.new('RGBA', crop.size, (32, 33, 36, 255))
prev.alpha_composite(crop)
prev.save(Path(sys.argv[2]) if len(sys.argv) > 2 else repo / 'build' / 'pixel-preview.png')
