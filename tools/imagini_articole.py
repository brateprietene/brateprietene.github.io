#!/usr/bin/env python3
"""Face variantele .webp (1080 și 640 px) ale imaginilor de articol din assets/articole/<slug>.jpg.
JPG-ul rămâne pentru newsletter (Outlook nu afișează webp) și pentru previzualizarea la distribuire.

    python3 tools/imagini_articole.py                       # variantele care lipsesc
    python3 tools/imagini_articole.py <imagine> <slug>      # adaugă întâi imaginea unui articol, 1080 × 1080
"""
import pathlib, sys
from PIL import Image

D = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'articole'
D.mkdir(exist_ok=True)
if len(sys.argv) == 3:
    im = Image.open(sys.argv[1]).convert('RGB')
    if abs(im.width - im.height) > 2:
        sys.exit(f'imaginea nu e pătrată: {im.size}')
    im.resize((1080, 1080), Image.LANCZOS).save(D / f'{sys.argv[2]}.jpg', quality=84, optimize=True, progressive=True)
for f in sorted(D.glob('*.jpg')):
    for lat, nume in ((1080, f'{f.stem}.webp'), (640, f'{f.stem}-640.webp')):
        t = D / nume
        if not t.exists() or t.stat().st_mtime < f.stat().st_mtime:
            Image.open(f).resize((lat, lat), Image.LANCZOS).save(t, 'WEBP', quality=80, method=6)
            print('+', nume)
