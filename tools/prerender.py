"""Scrie direct în HTML textul în română al paginilor care se încarcă din JSON.

Rulează după orice modificare a poveștii (content/proiecte.json) sau a paginii
despre ACC (content/acc.json), cu site-ul servit local:
    python3 tools/server.py 8767 &   # server care știe și adresele fără .html
    python3 tools/prerender.py
Așa, motoarele de căutare și vizitatorii fără JavaScript văd textul întreg.
"""
import json, asyncio, re, sys
from playwright.async_api import async_playwright

from comun import NUMARA, gata_async, lansare

BAZA = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8767'
PAGINI = [
    # (fișierul de actualizat, adresa de randat, selectorul conținutului)
    ('povestea-lui-alex.html', '/povestea-lui-alex.html?lang=ro', '#proiect'),
    ('acc.html', '/acc.html?lang=ro', '#acc-text'),
]

def curata(html):
    # fără clasele de animație (altfel conținutul ar rămâne invizibil fără JavaScript)
    def cls(m):
        rest = [c for c in m.group(1).split() if c not in ('reveal', 'in')]
        return f' class="{" ".join(rest)}"' if rest else ''
    return re.sub(r' class="([^"]*)"', cls, html)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**lansare())
        for fis, url, sel in PAGINI:
            pg = await b.new_page()
            await pg.add_init_script(NUMARA)
            await pg.add_init_script("try{localStorage.setItem('lang','ro')}catch(e){}")
            await pg.goto(BAZA + url)
            await gata_async(pg)
            html = curata(await pg.locator(sel).inner_html())
            s = open(fis, encoding='utf-8').read()
            if '<!-- prerender:start -->' in s:
                a = s.index('<!-- prerender:start -->') + len('<!-- prerender:start -->')
                z = s.index('<!-- prerender:end -->')
            else:
                tag = re.search(r'<[^>]+id="%s"[^>]*>' % sel[1:], s)
                a = tag.end(); z = s.index('      </div>\n    </article>', a)
                html += '\n'
            s = s[:a] + html + s[z:]
            if fis == 'acc.html':
                # data ultimei actualizări (text și datetime) și dateModified din datele structurate, din content/acc.json
                # sursele din pagină, trecute și în datele structurate (citation)
                m = re.search(r'(ld\+json">)(.*?)(</script>)', s, re.S)
                ld = json.loads(m.group(2))
                i = s.index('id="surse"')
                ld['citation'] = [{'@type': 'CreativeWork', 'name': re.sub('<[^>]+>', '', t), 'url': u.replace('&amp;', '&')}
                                  for u, t in re.findall(r'<a href="(http[^"]+)"[^>]*>(.*?)</a>', s[i:s.index('</ul>', i)])]
                s = s[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + s[m.end(2):]
                act = await pg.locator('#acc-actualizat').get_attribute('datetime')
                txt = (await pg.locator('#acc-actualizat').inner_text()).strip()
                if act:
                    s = re.sub(r'(id="acc-actualizat"[^>]*datetime=")[0-9-]+("[^>]*>)[^<]*', lambda m: m.group(1) + act + m.group(2) + txt, s, count=1)
                    s = re.sub(r'"dateModified": "[0-9-]+"', f'"dateModified": "{act}"', s, count=1)
            open(fis, 'w', encoding='utf-8').write(s)
            print(fis, len(html), 'caractere')
            await pg.close()
        await b.close()

asyncio.run(main())
