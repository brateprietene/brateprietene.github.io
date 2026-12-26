#!/usr/bin/env python3
"""Generează versiunile statice în engleză, germană și chineză ale paginilor traduse: /en/, /de/ și /zh/<pagină>.

Rulează la fiecare publicare (.github/workflows/pages.yml), cu site-ul servit local:
    python3 tools/server.py 8767 &
    python3 tools/limbi.py            # scrie en/ și de/ (ignorate de git)

Pentru fiecare pagină: pornește de la HTML-ul static în română și înlocuiește doar textele marcate cu
data-i18n / data-i18n-attr cu traducerile din assets/i18n-en.js, i18n-de.js și i18n-zh.js (luate din pagina randată în limba respectivă),
plus titlul, descrierea, limba documentului, adresa canonică și conținutul precompletat al poveștii și al
paginii despre ACC. Scripturile din pagină rămân aceleași, deci CSP-ul paginii în română rămâne valabil.
Articolele în engleză (content/articole-en.json) vin gata scrise din tools/articole.py; aici se traduc meniul, subsolul și butoanele.
Pentru paginile netraduse (politici, articolele în germană) scrie redirecționări către versiunea în română cu ?lang=.
"""
import glob, os, re, sys, asyncio
from playwright.async_api import async_playwright

import articole
from comun import NUMARA, gata_async, lansare

RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAZA = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith('http') else 'http://localhost:8767'
SITE = 'https://brateprietene.ro'
LIMBI = ('en', 'de', 'zh')
STATICE = ['', 'povestea-lui-alex', 'despre-noi', 'transparenta', 'cere-sprijin', 'acc', 'resurse', 'faq',
           'redirectioneaza-3-5', 'sponsorizare-firme', 'feedback']
PRERENDER = {'povestea-lui-alex': ['#proiect'], 'acc': ['#acc-titlu', '#acc-rezumat', '#acc-actualizat', '#acc-text']}


def _date_statice():
    """Secțiunile scrise în HTML de tools/date_statice.py (în română) se iau și ele din pagina randată în limba l,
    ca HTML-ul static din /en/ și /de/ să nu rămână cu cifrele și textele în română."""
    import ast
    src = open(os.path.join(RAD, 'tools', 'date_statice.py'), encoding='utf-8').read()
    for nod in ast.parse(src).body:
        if isinstance(nod, ast.Assign) and any(getattr(t, 'id', '') == 'PAGINI' for t in nod.targets):
            for fis, _url, ids, _sec in ast.literal_eval(nod.value):
                p = '' if fis == 'index.html' else fis[:-5]
                PRERENDER.setdefault(p, []).extend('#' + i for i in ids)


_date_statice()

JS = r"""
([raw, l, p, statice, sel, articol]) => {
  const live = document;
  const doc = new DOMParser().parseFromString(raw, 'text/html');
  // 1. textele traduse, luate din pagina randată în limba l
  const txt = {}, atr = {};
  live.querySelectorAll('[data-i18n]').forEach((el) => { const k = el.getAttribute('data-i18n'); if (!(k in txt)) txt[k] = el.innerHTML; });
  live.querySelectorAll('[data-i18n-attr]').forEach((el) => {
    el.getAttribute('data-i18n-attr').split(',').forEach((x) => {
      const [a, k] = x.split(':').map((s) => s.trim());
      if (a && k && !(k in atr)) atr[k] = el.getAttribute(a);
    });
  });
  doc.querySelectorAll('[data-i18n]').forEach((el) => { const k = el.getAttribute('data-i18n'); if (k in txt) el.innerHTML = txt[k]; });
  doc.querySelectorAll('[data-i18n-attr]').forEach((el) => {
    el.getAttribute('data-i18n-attr').split(',').forEach((x) => {
      const [a, k] = x.split(':').map((s) => s.trim());
      if (a && k && k in atr) { if (atr[k] === null) el.removeAttribute(a); else el.setAttribute(a, atr[k]); }
    });
  });
  // 2. conținutul precompletat (poveste, ACC), în limba l
  (sel || []).forEach((s) => {
    if (!live.querySelector(s) || !doc.querySelector(s)) return;
    const h = live.querySelector(s).innerHTML.replace(/ class="([^"]*)"/g, (m, c) => {
      const r = c.split(/\s+/).filter((x) => x && x !== 'reveal' && x !== 'in');
      return r.length ? ` class="${r.join(' ')}"` : '';
    });
    doc.querySelector(s).innerHTML = h;
  });
  if (l !== 'en') doc.querySelectorAll('.fara-de').forEach((el) => el.remove()); // articolele (română și engleză) nu apar în germană și chineză
  // cardurile cu articole de pe prima pagină, ca în assets/carusel.js: titlul și coperta în engleză; fără traducere, cardul lipsește
  if (l === 'en') doc.querySelectorAll('.art-track').forEach((ul) => {
    ul.setAttribute('lang', 'en');
    ul.querySelectorAll('li').forEach((li) => {
      if (!li.dataset.en) { li.remove(); return; }
      li.querySelector('.art-card-title').textContent = li.dataset.en;
      const im = li.querySelector('img'); if (im) im.setAttribute('src', im.getAttribute('src').replace(/-(card|640)\.webp$/, '-card-en.webp'));
    });
  });
  const an = live.querySelector('#anaf-status'), ad = doc.querySelector('#anaf-status');
  if (an && ad && !an.hidden) ad.textContent = an.textContent; // verificarea ANAF din subsol
  // 3. titlu, descriere, limbă, adresă canonică
  const nota = document.querySelector('.nota-limba'); // „traducere automată”, sub meniu (chineză)
  if (nota) doc.querySelector('main').before(doc.importNode(nota, true));
  const htmlLang = { zh: 'zh-CN' }[l] || l;
  doc.documentElement.lang = htmlLang;
  const ogl = doc.querySelector('meta[property="og:locale"]'); if (ogl) ogl.setAttribute('content', { en: 'en_US', de: 'de_DE', zh: 'zh_CN' }[l]);
  if (!articol) {  // articolele au deja titlul, descrierea, adresa și datele structurate în engleză
  doc.title = live.title;
  const d = doc.querySelector('meta[name="description"]'), dl = live.querySelector('meta[name="description"]');
  if (d && dl) d.setAttribute('content', dl.getAttribute('content'));
  // previzualizarea la distribuire (Open Graph, Twitter) în limba paginii
  const setm = (q, v) => { const m = doc.querySelector(q); if (m && v) m.setAttribute('content', v); };
  const dv = dl ? dl.getAttribute('content') : '';
  setm('meta[property="og:title"]', live.title); setm('meta[name="twitter:title"]', live.title);
  setm('meta[property="og:description"]', dv); setm('meta[name="twitter:description"]', dv);
  const can = doc.querySelector('link[rel="canonical"]'); if (can) can.setAttribute('href', 'https://brateprietene.ro/' + l + '/' + p);
  const og = doc.querySelector('meta[property="og:url"]'); if (og) og.setAttribute('content', 'https://brateprietene.ro/' + l + '/' + p);
  // datele structurate (JSON-LD) în limba paginii: titlu, descriere, adresă, limbă
  const h1 = (live.querySelector('main h1') || {}).textContent, url = 'https://brateprietene.ro/' + l + '/' + p;
  const BOALA = { en: ['Adenoid cystic carcinoma', 'Salivary glands'], de: ['Adenoid-zystisches Karzinom', 'Speicheldrüsen'], zh: ['腺样囊性癌', '唾液腺'] }[l];
  doc.querySelectorAll('script[type="application/ld+json"]').forEach((sc) => {
    const o = JSON.parse(sc.textContent);
    if (dv) o.description = dv;
    if (o['@type'] !== 'NGO') {
      if ('name' in o && h1) o.name = h1.trim();
      if ('headline' in o) o.headline = live.title.split(' | ')[0];
      if ('url' in o) o.url = url;
      if ('mainEntityOfPage' in o) o.mainEntityOfPage = url;
      o.inLanguage = htmlLang;
      [].concat(o.about || []).forEach((x) => {
        if (x['@type'] !== 'MedicalCondition') return;
        x.name = BOALA[0]; x.alternateName = 'ACC';
        if (x.associatedAnatomy) x.associatedAnatomy.name = BOALA[1];
      });
    } else o.knowsAbout = { en: ['cancer', 'adenoid cystic carcinoma', 'clinical trials', 'support for cancer patients'], de: ['Krebs', 'adenoid-zystisches Karzinom', 'klinische Studien', 'Unterstützung für Krebspatienten'], zh: ['癌症', '腺样囊性癌', '临床试验', '癌症患者支持'] }[l];
    sc.textContent = JSON.stringify(o);
  });
  }
  // 4. adrese relative → absolute; paginile traduse → /l/<pagină>, restul → /<pagină>?lang=l
  const pag = (path) => path.replace(/^\//, '').replace(/(index)?\.html$/, '').replace(/\/$/, '');
  const fix = (v) => {
    if (!v || /^(#|\/|[a-z]+:)/i.test(v)) return v;
    const u = new URL(v, 'https://brateprietene.ro/' + p);
    const q = pag(u.pathname);
    const ext = /\.[a-z0-9]{2,5}$/i.test(u.pathname) && !/\.html$/i.test(u.pathname);
    if (ext) return u.pathname + u.search + u.hash;                      // fișiere: imagini, scripturi, PDF
    if (statice.includes(q)) { u.searchParams.delete('lang'); return `/${l}/${q}` + (q === 'articole' ? '/' : '') + u.search + u.hash; }
    u.searchParams.set('lang', l);
    return u.pathname + u.search + u.hash;
  };
  doc.querySelectorAll('[href]').forEach((el) => { if (el.tagName !== 'LINK' || el.rel !== 'alternate') el.setAttribute('href', fix(el.getAttribute('href'))); });
  doc.querySelectorAll('[src]').forEach((el) => el.setAttribute('src', fix(el.getAttribute('src'))));
  doc.querySelectorAll('[srcset]').forEach((el) => el.setAttribute('srcset', el.getAttribute('srcset').split(',').map((s) => { const [a, ...b] = s.trim().split(/\s+/); return [fix(a), ...b].join(' '); }).join(', ')));
  // 5. textele limbii, înaintea lui i18n.js: pagina e gata tradusă de la început
  const i18 = doc.querySelector('script[src^="/assets/i18n.js"]');
  if (!i18) throw new Error('lipsește assets/i18n.js');
  const ds = doc.createElement('script'); ds.setAttribute('src', i18.getAttribute('src').replace('i18n.js', `i18n-${l}.js`));
  i18.before(ds, '\n');
  return '<!DOCTYPE html>\n' + doc.documentElement.outerHTML + '\n';
}
"""

STUB = '''<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Brațe Prietene</title>
<link rel="canonical" href="{site}{tinta}">
<meta http-equiv="refresh" content="0; url={tinta}">
</head>
<body>
<p><a href="{tinta}">{tinta}</a></p>
</body>
</html>
'''


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(**lansare())
        rand = asyncio.Semaphore(5)  # câte pagini deodată
        for l in LIMBI:
            ctx = await b.new_context()
            await ctx.add_init_script(f"try{{localStorage.setItem('lang','{l}')}}catch(e){{}}")
            await ctx.route('**/sibforms.com/**', lambda r: r.abort())
            await ctx.route('**/formular230.ro/**', lambda r: r.abort())
            await ctx.add_init_script(NUMARA)

            art = articole.pagini_en() if l == 'en' else {}
            traduse = STATICE + ['articole' + ('' if n == 'index' else '/' + n) for n in art]

            async def pagina(p, raw=None, l=l, ctx=ctx, traduse=traduse):
                async with rand:
                    articol = raw is not None
                    fis = 'index.html' if p == '' else p + ('index.html' if p.endswith('/') else '.html')
                    raw = raw or open(os.path.join(RAD, fis), encoding='utf-8').read()
                    pg = await ctx.new_page()
                    # articolele: fără ?lang=, care ar duce la /en/articole/ (limba vine din localStorage)
                    await pg.goto(f"{BAZA}/{p}" + ('' if articol else f'?lang={l}'))
                    await gata_async(pg)
                    html = await pg.evaluate(JS, [raw, l, p, traduse, PRERENDER.get(p), articol])
                    await pg.close()
                    tinta = os.path.join(RAD, l, fis)
                    os.makedirs(os.path.dirname(tinta), exist_ok=True)
                    open(tinta, 'w', encoding='utf-8').write(html)
            await asyncio.gather(*(pagina(p) for p in STATICE),
                                 *(pagina('articole/' + ('' if n == 'index' else n), raw) for n, raw in art.items()))
            await ctx.close()
            # redirecționări pentru paginile fără versiune statică tradusă
            netraduse = [f for f in glob.glob(os.path.join(RAD, '*.html'))
                         if os.path.basename(f)[:-5] not in STATICE and os.path.basename(f) not in ('index.html', '404.html')
                         and not os.path.basename(f).startswith('google')]
            for f in netraduse:
                nume = os.path.basename(f)[:-5]
                open(os.path.join(RAD, l, nume + '.html'), 'w', encoding='utf-8').write(
                    STUB.format(l=l, site=SITE, tinta=f'/{nume}?lang={l}'))
            os.makedirs(os.path.join(RAD, l, 'articole'), exist_ok=True)
            for f in glob.glob(os.path.join(RAD, 'articole', '*.html')):
                nume = os.path.basename(f)[:-5]
                if nume in art:
                    continue
                tinta = '/articole/' + ('' if nume == 'index' else nume) + f'?lang={l}'
                open(os.path.join(RAD, l, 'articole', nume + '.html'), 'w', encoding='utf-8').write(
                    STUB.format(l=l, site=SITE, tinta=tinta))
        await b.close()
    print(f'{len(STATICE) * len(LIMBI)} pagini traduse în en/, de/ și zh/, {len(articole.pagini_en())} pagini cu articole în en/, plus redirecționări pentru paginile netraduse')


if __name__ == '__main__':
    asyncio.run(main())
