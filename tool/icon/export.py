import sys
from pathlib import Path
from PIL import Image, ImageDraw
from render import background, foreground, full_icon

repo = Path(sys.argv[1])
res = repo / 'android/app/src/main/res'
FG_SCALE = 0.82  # keeps the D's square stem corners inside the 66dp safe circle

for dpi, f in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
    d = res / f'mipmap-{dpi}'
    d.mkdir(parents=True, exist_ok=True)
    full_icon(round(48 * f)).convert('RGB').save(d / 'ic_launcher.png', optimize=True)       # Android 7 and older
    foreground(round(108 * f), FG_SCALE).save(d / 'ic_launcher_foreground.png', optimize=True)

nodpi = res / 'drawable-nodpi'
nodpi.mkdir(exist_ok=True)
background(432).convert('RGB').save(nodpi / 'ic_launcher_background.png', optimize=True)

any26 = res / 'mipmap-anydpi-v26'
any26.mkdir(exist_ok=True)
(any26 / 'ic_launcher.xml').write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@mipmap/ic_launcher_foreground" />
</adaptive-icon>
''')

store = repo / 'store'
store.mkdir(exist_ok=True)
full_icon(512).convert('RGB').save(store / 'play-store-icon-512.png', optimize=True)

# Preview: what a Pixel launcher shows (72dp viewport, circle mask)
px = 432
icon = Image.alpha_composite(background(px), foreground(px, FG_SCALE))
crop = icon.crop((72, 72, 360, 360))
mask = Image.new('L', crop.size, 0)
ImageDraw.Draw(mask).ellipse([0, 0, *crop.size], fill=255)
prev = Image.new('RGBA', crop.size, (32, 33, 36, 255))
prev.paste(crop, (0, 0), mask)
prev.save('/tmp/pixel-preview.png')
