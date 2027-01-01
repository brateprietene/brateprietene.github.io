#!/usr/bin/env python3
"""Căutarea din tot site-ul: scrie content/cautare-ro.json, -en.json și -de.json (articole, resurse, întrebări frecvente, pagini).

Îl pornește tools/pregateste.py, cu site-ul servit local, după ce paginile sunt gata:
    python3 tools/cautare.py
Nu se editează de mână. Cuvintele în plus (cum ar întreba un om) și lista paginilor sunt în tools/cautare.json.
Căutarea rulează în browser (assets/cautare.js); ce scrie vizitatorul nu se trimite nicăieri.
"""
import asyncio, html, json, pathlib, re, sys

from playwright.async_api import async_playwright

import articole
from comun import NUMARA, gata_async, lansare

RAD = pathlib.Path(__file__).resolve().parent.parent
BAZA = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8767'


def curat(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()


async def main():
    extra = json.loads((RAD / 'tools/cautare.json').read_text(encoding='utf-8'))
    linkuri = json.loads((RAD / 'content/linkuri.json').read_text(encoding='utf-8'))
    ro, en = articole.incarca()
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**lansare())
        for l in ('ro', 'en', 'de'):
            rez = [{'tip': 'articol', 'url': f'/articole/{a["slug"]}', 'titlu': a['titlu'], 'categorie': a['categorie'],
                    'rezumat': a['rezumat'], 'text': curat(a['corp'])} for a in (ro if l == 'ro' else en)]
            folosite = set()
            for i, x in enumerate(linkuri['ro']['linkuri']):
                t = linkuri[l]['linkuri'][i]
                cuv = [c for c in extra['cuvinte'] if c['u'] in x['url'] and (c['u'] != 'clinicaltrials.gov' or 'eu' not in x['url'].split('/')[2])]
                if len(cuv) != 1:
                    sys.exit(f'tools/cautare.json: {len(cuv)} potriviri pentru resursa {x["url"]}; trebuie una')
                folosite.add(cuv[0]['u'])
                rez.append({'tip': 'resursa', 'url': t.get('url') or x['url'], 'titlu': t['titlu'], 'cuvinte': cuv[0][l],
                            'categorie': linkuri[l]['grupuri'][x['grup']], 'rezumat': t['descriere']})
            if len(folosite) != len(extra['cuvinte']):
                sys.exit('tools/cautare.json: cuvinte pentru resurse care nu mai există: ' + ', '.join({c['u'] for c in extra['cuvinte']} - folosite))
            ctx = await b.new_context()
            await ctx.add_init_script(NUMARA)
            await ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BAZA) else r.abort())

            async def deschide(p):
                pg = await ctx.new_page()
                await pg.goto(f'{BAZA}/{p}?lang={l}')
                await gata_async(pg)
                return pg

            pg = await deschide('faq')
            intrebari = await pg.evaluate("[...document.querySelectorAll('.faq-list details')].map(d => [d.querySelector('summary').textContent, [...d.children].slice(1).map(x => x.textContent).join(' ')])")
            rez += [{'tip': 'intrebare', 'url': f'/faq#i{i}', 'titlu': curat(q), 'rezumat': curat(r)} for i, (q, r) in enumerate(intrebari, 1)]
            await pg.close()
            for x in extra['pagini']:
                pg = await deschide(x['p'])
                titlu, desc, text = await pg.evaluate("[document.title, document.querySelector('meta[name=description]')?.content || '', document.querySelector('main').textContent]")
                await pg.close()
                rez.append({'tip': 'pagina', 'url': '/' + x['p'], 'titlu': titlu.split(' | ')[0], 'cuvinte': x[l], 'rezumat': curat(desc),
                            **({'text': curat(text)} if x.get('text') else {})})
            await ctx.close()
            f = RAD / f'content/cautare-{l}.json'
            f.write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rez) + '\n]\n', encoding='utf-8')
            print(f'căutare {l}: {len(rez)} texte, {f.stat().st_size // 1024} KB')
        await b.close()


if __name__ == '__main__':
    asyncio.run(main())
