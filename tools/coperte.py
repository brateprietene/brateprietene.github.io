#!/usr/bin/env python3
"""Coperțile simple ale cardurilor de pe prima pagină: o singură idee, cu literă mare, citeață și pe telefon.
Textul vine din câmpul „coperta” al articolului: {"mare": "4 din 10", "text": "..."}; numai fapte aflate deja în articol.
Pagina articolului păstrează imaginea postării. Articolele fără „coperta” folosesc imaginea postării și pe card.

    python3 tools/server.py 8767 &
    python3 tools/coperte.py          # scrie assets/articole/<slug>-card.webp
    python3 tools/coperte.py --en     # scrie copertele articolelor în engleză (articole-en.json): <slug>-card-en.webp și <slug>-en.jpg
"""
import html, io, json, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

R = pathlib.Path(__file__).resolve().parent.parent
CULORI = [('#fbf6ee', '#15456f', '#a8572f'), ('#15456f', '#ffffff', '#f0c9a4'), ('#e6efe9', '#1f5a49', '#15456f')]  # fundal, text, cifră

EN = '--en' in sys.argv
arts = json.loads((R / 'content/articole.json').read_text(encoding='utf-8'))
if EN:
    trad = json.loads((R / 'content/articole-en.json').read_text(encoding='utf-8'))
    arts = [{'slug': a['slug'], 'coperta': trad[a['slug']]['coperta']} for a in arts if a['slug'] in trad]
else:
    arts = [a for a in arts if a.get('coperta')]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    p = b.new_page(viewport={'width': 640, 'height': 640}, device_scale_factor=1.6875 if EN else 1)
    p.goto('http://localhost:8767/disclaimer')
    for i, a in enumerate(reversed(arts)):
        fundal, text, cifra = CULORI[i % 3]
        c = a['coperta']
        p.evaluate("""([m, t, f, x, z]) => {
          document.body.innerHTML = `<div style="position:fixed;inset:0;z-index:9;box-sizing:border-box;padding:56px;background:${f};display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
            <div id="m" style="font:600 150px/1.05 Lora;color:${z};white-space:nowrap">${m}</div>
            <div style="width:84px;height:5px;border-radius:3px;background:${z};opacity:.55;margin:30px 0 28px"></div>
            <div style="font:600 43px/1.28 'Source Sans 3';color:${x};text-wrap:balance">${t}</div></div>`;
          const e = document.getElementById('m'); let n = 150;
          while (e.offsetWidth > 528) e.style.fontSize = (n -= 2) + 'px';
        }""", [html.escape(c['mare']), html.escape(c['text']), fundal, text, cifra])
        p.evaluate('document.fonts.ready')
        p.wait_for_timeout(250)
        im = Image.open(io.BytesIO(p.screenshot())).convert('RGB')
        if EN:
            im.save(R / f'assets/articole/{a["slug"]}-en.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
            im.resize((640, 640), Image.LANCZOS).save(R / f'assets/articole/{a["slug"]}-card-en.webp', 'WEBP', quality=82, method=6)
            print(a['slug'], im.size)
            continue
        im.save(R / f'assets/articole/{a["slug"]}-card.webp', 'WEBP', quality=82, method=6)
        print(a['slug'])
    b.close()
