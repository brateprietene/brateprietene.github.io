#!/usr/bin/env python3
"""Regenerează assets/dimensiuni.json: lățimea și înălțimea fiecărei imagini din assets/.
Site-ul le pune ca width/height pe imagini, ca pagina să nu „sară” când se încarcă pozele.

Pentru pozele proiectelor (assets/proiecte/, inclusiv cele noi) mai lățime de 600 px
creează și variante mai mici, <nume>-480.webp și <nume>-960.webp, pe care site-ul le oferă prin srcset:
telefonul descarcă varianta mică, ecranele mari pe cea potrivită. Originalul rămâne neschimbat
și se deschide la clic pe poză. Variantele existente nu se refac.
Rulează după ce adaugi poze noi:  python3 tools/dimensiuni.py   (cere Pillow)
Rulează și automat, după fiecare modificare de conținut (workflow-ul „Cifre statice și verificări”)."""
import json, pathlib, re, sys
from PIL import Image

rad = pathlib.Path(__file__).resolve().parent.parent
VARIANTA = re.compile(r'-(480|960)\.webp$')
LATIMI = (480, 960)
REFA = '--refa' in sys.argv  # după ce înlocuiești o poză cu alta, sub același nume
EXT = ('.webp', '.jpg', '.jpeg', '.png', '.gif', '.avif')

noi = 0
for f in sorted((rad / 'assets' / 'proiecte').rglob('*')):
    if f.suffix.lower() not in EXT or VARIANTA.search(f.name) or f.suffix.lower() == '.gif':
        continue
    try:
        with Image.open(f) as im:
            w, h = im.size
            for lw in LATIMI:
                if w <= lw * 1.1:
                    continue
                dest = f.with_name(f'{f.stem}-{lw}.webp')
                if dest.exists() and not REFA:
                    with Image.open(dest) as v:
                        if v.size == (lw, round(h * lw / w)):
                            continue
                mic = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').resize((lw, round(h * lw / w)), Image.LANCZOS)
                mic.save(dest, 'WEBP', quality=78, method=6)
                noi += 1
    except Exception as e:
        print('nu pot procesa', f, e)

d = {}
for f in sorted((rad / 'assets').rglob('*')):
    if f.suffix.lower() in EXT:
        try:
            with Image.open(f) as im: d[f.relative_to(rad).as_posix()] = list(im.size)
        except Exception: pass
(rad / 'assets' / 'dimensiuni.json').write_text(json.dumps(d, separators=(',', ':')))
print(len(d), 'imagini,', noi, 'variante noi')
