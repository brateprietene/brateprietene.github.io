"""Scrie direct în HTML (în română) cifrele de transparență și lista de resurse, care altfel apar doar
după ce rulează JavaScript. Așa le văd și motoarele de căutare, instrumentele de analiză și vizitatorii
fără JavaScript; în browser, JavaScript le înlocuiește cu varianta în limba aleasă.

Rulează după orice modificare a content/transparenta.json sau content/linkuri.json, cu site-ul servit local:
    python3 tools/server.py 8767 &
    python3 tools/date_statice.py
"""
import asyncio, re, sys
from playwright.async_api import async_playwright

from comun import NUMARA, gata_async, lansare

BAZA = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8767'
PAGINI = [
    ('index.html', '/', ['proiect-curent', 'trs-total', 'trs-updated', 'trs-bar', 'trs-tab', 'trs-note', 'sponsori-lista'], ['transparenta', 'acum', 'sponsori']),
    ('transparenta.html', '/transparenta', ['tr-updated', 'tr-total', 'tr-k-out', 'tr-k-out-note', 'tr-k-fee', 'tr-k-av', 'tr-k-split', 'tr-w-bar', 'tr-w-list', 'tr-w-note', 'tr-per-in', 'tr-per-out', 'tr-per-fee', 'tr-per-av', 'trp-in', 'trp-out', 'trp-bal', 'trp-sp', 'trp-sp-out', 'trp-sp-bal', 'trp-note', 'trp-per', 'tr-bar', 'tr-src', 'tr-table', 'tr-rates', 'tr-bridge', 'rc-table', 'rc-bal', 'rc-bal-title', 'rc-log', 'rc-log-n'], ['transparenta']),
    ('resurse.html', '/resurse', ['linkuri-lista'], ['linkuri']),
    ('despre-noi.html', '/despre-noi', ['proiecte-toate'], ['proiecte-sectiune']),
]

def inlocuieste(s, id_, inner, stil):
    m = re.search(r'<([a-z0-9]+)([^>]*\sid="%s"[^>]*)>' % re.escape(id_), s)
    if not m:
        raise SystemExit(f'lipsește id="{id_}"')
    tag, attrs = m.group(1), m.group(2)
    attrs = re.sub(r'\sstyle="[^"]*"', '', attrs)
    if stil:
        attrs += f' style="{stil}"'
    # închiderea potrivită, ținând cont de etichetele de același tip aflate înăuntru
    adanc, i = 1, m.end()
    deschidere = re.compile(r'<%s[\s>]|</%s>' % (tag, tag))
    while adanc:
        n = deschidere.search(s, i)
        if not n:
            raise SystemExit(f'id="{id_}": lipsește </{tag}>')
        adanc += -1 if n.group(0).startswith('</') else 1
        i = n.end()
    z = n.start()
    return s[:m.start()] + f'<{tag}{attrs}>' + inner + s[z:]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**lansare())
        for fis, url, ids, sectiuni in PAGINI:
            pg = await b.new_page()
            await pg.add_init_script(NUMARA)
            await pg.add_init_script("try{localStorage.setItem('lang','ro')}catch(e){}")
            await pg.goto(BAZA + url + '?lang=ro')
            await gata_async(pg)
            s = open(fis, encoding='utf-8').read()
            for id_ in ids:
                el = pg.locator(f'#{id_}')
                inner = await el.inner_html()
                stil = await el.get_attribute('style') or ''
                s = inlocuieste(s, id_, inner, stil)
            for sec in sectiuni:  # cu date scrise în HTML, secțiunea nu mai trebuie ascunsă sau „în așteptare”
                s = re.sub(r'(<section[^>]*\sid="%s"[^>]*?)\s+hidden' % sec, r'\1', s, count=1)
                s = re.sub(r'(<section class="[^"]*?)\s+pending("[^>]*\sid="%s")' % sec, r'\1\2', s, count=1)
            open(fis, 'w', encoding='utf-8').write(s)
            print(fis, 'ok')
            await pg.close()
        await b.close()

asyncio.run(main())
