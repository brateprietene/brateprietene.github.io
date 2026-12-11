#!/usr/bin/env python3
"""Regenerează assets/dimensiuni.json: lățimea și înălțimea fiecărei imagini din assets/.
Site-ul le pune ca width/height pe imagini, ca pagina să nu „sară” când se încarcă pozele.
Rulează după ce adaugi poze noi:  python3 tools/dimensiuni.py   (cere Pillow)"""
import json, pathlib
from PIL import Image
rad = pathlib.Path(__file__).resolve().parent.parent
d = {}
for f in sorted((rad / 'assets').rglob('*')):
    if f.suffix.lower() in ('.webp', '.jpg', '.jpeg', '.png', '.gif', '.avif'):
        try:
            with Image.open(f) as im: d[f.relative_to(rad).as_posix()] = list(im.size)
        except Exception: pass
(rad / 'assets' / 'dimensiuni.json').write_text(json.dumps(d, separators=(',', ':')))
print(len(d), 'imagini')
