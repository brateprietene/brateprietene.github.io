#!/usr/bin/env python3
"""Teste în browser (Playwright, Chromium), pe site-ul servit local. Rulează în paralel.

    python3 tools/test_e2e.py                       toate (pornește singur serverul local, dacă lipsește)
    python3 tools/test_e2e.py --doar acc,resurse    numai testele cu aceste nume (vezi --lista)
    python3 tools/test_e2e.py --lista               numele testelor
    python3 tools/test_e2e.py http://localhost:8790 pe altă adresă
    --lucratori 4                                   câte browsere deodată

Un test nou: o funcție cu @test, care primește browserul și își deschide singură pagina (pagina_noua).
Testele nu depind unul de altul. După p.goto(...) se scrie gata(p), nu „networkidle” și nu așteptări fixe.
Nu trimite nimic în afara calculatorului: requesturile către alte domenii sunt blocate.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import traceback
import urllib.request
from concurrent.futures import ProcessPoolExecutor, as_completed
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

from comun import NUMARA, RAD, gata, lansare

ARG = sys.argv[1:]
BAZA = next((a for a in ARG if a.startswith('http')), 'http://localhost:8767').rstrip('/')
GAZDA = urlparse(BAZA).netloc
DURATE = os.path.join(RAD, '.git', 'durate-teste.json')  # cele mai lungi teste pornesc primele
TESTE = {}
rezultate = []


def test(*variante):
    """@test sau @test(('ro',), ('en',)): câte o rulare separată pentru fiecare variantă."""
    def adauga(f, var=((),)):
        for v in var:
            TESTE[f.__name__ + (f"[{','.join(map(str, v))}]" if v else '')] = (f, v)
        return f
    if len(variante) == 1 and callable(variante[0]):
        return adauga(variante[0])
    return lambda f: adauga(f, variante)


def ok(nume, cond, detaliu=''):
    rezultate.append((nume, bool(cond), detaliu))


def pagina_noua(browser, **kw):
    ctx = browser.new_context(**kw)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=BAZA)
    ctx.add_init_script(NUMARA)
    externe = []

    def ruta(route):
        if urlparse(route.request.url).netloc not in (GAZDA, ''):
            externe.append(route.request.url)
            return route.abort()
        return route.continue_()

    ctx.route('**/*', ruta)
    p = ctx.new_page()
    erori = []
    p.on('pageerror', lambda ex: erori.append(str(ex)))
    p.on('console', lambda m: erori.append('CSP: ' + m.text) if 'Content Security Policy' in m.text else None)
    return ctx, p, erori, externe


date_test = {'firma': 'Firma Test SRL', 'sediu': 'Str. Ștefan cel Mare 1, Târgu Mureș, Mureș', 'regcom': 'J12/1234/2020',
             'cui': 'RO18547290', 'iban': 'RO49AAAA1B31007593840000', 'banca': 'Banca Test',
             'reprezentant': 'Ion Test', 'calitate': 'Administrator', 'suma': '100',
             'contact': 'Ion Test', 'email': 'test@example.com'}


@test
def limba(b):
    """Limba: titlul și <html lang> se schimbă; în română rămâne titlul static (SEO)"""
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); gata(p)
    titlu_ro = p.title()
    ok('RO: titlul paginii principale păstrează cuvintele-cheie', '|' in titlu_ro or '–' in titlu_ro, titlu_ro)
    for limba in ('en', 'de'):
        p.goto(f'{BAZA}/?lang={limba}'); gata(p)
        ok(f'{limba.upper()}: <html lang> = {limba}', p.evaluate('document.documentElement.lang') == limba)
        ok(f'{limba.upper()}: titlul e tradus', p.title() != titlu_ro, p.title())
    for pag in ('acc', 'cere-sprijin', 'confidentialitate', 'disclaimer', 'feedback', 'transparenta'):
        p.goto(f'{BAZA}/{pag}?lang=en'); gata(p)
        t = p.title()
        ok(f'EN /{pag}: titlul e în engleză', 'Association' in t and 'Asociația' not in t, t)
    ok('fără erori JS (limbă)', not erori, '; '.join(erori))
    ctx.close()


@test
def copiere(b):
    """Butonul „Copiază” (adresa de email, pe pagina Cere sprijin)"""
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/cere-sprijin?lang=ro'); gata(p)
    btn = p.locator('button.copy[data-copy="contact@brateprietene.ro"]').first
    btn.scroll_into_view_if_needed(); btn.click()
    ok('copiază adresa în clipboard', p.evaluate('navigator.clipboard.readText()') == 'contact@brateprietene.ro')
    p.wait_for_timeout(120)
    ok('copierea e anunțată cititoarelor de ecran', p.locator('#copy-status[role=status]').inner_text().strip() != '')
    ok('fără erori JS (copiere)', not erori, '; '.join(erori))
    ctx.close()


@test
def contract_pdf(b):
    """Contractul se generează local, fără request extern"""
    ctx, p, erori, externe = pagina_noua(b, accept_downloads=True)
    p.goto(BAZA + '/sponsorizare-firme?lang=ro'); gata(p)
    radio = p.locator('input[name="co-varianta"]').first
    if radio.count():
        radio.check(force=True)
    for k, v in date_test.items():
        el = p.locator(f'[name="{k}"]')
        if el.count():
            el.first.fill(v)
    with p.expect_download(timeout=30000) as dl:
        p.click('#gen-contract')
    nume = dl.value.suggested_filename
    ok('contractul PDF se generează în browser', nume.lower().endswith('.pdf'), nume)
    # conținutul PDF: datele introduse, versiunea modelului, amprenta și diacriticele (dacă pypdf e instalat)
    try:
        import pypdf, re as _re
        cale_pdf = dl.value.path()
        cit = pypdf.PdfReader(cale_pdf)
        text_pdf = ' '.join(pg.extract_text() or '' for pg in cit.pages)
        model = _re.search(r"MODEL = '([^']+)'", open(os.path.join(RAD, 'assets', 'contract.js')).read()).group(1)
        subiect = (cit.metadata or {}).get('/Subject', '') or ''
        ok('PDF: conține firma, CUI-ul, IBAN-ul și suma introduse',
           all(x in text_pdf.replace(' ', '') for x in ('FirmaTestSRL', '18547290', 'RO49AAAA1B31007593840000')), text_pdf[:200])
        ok(f'PDF: versiunea modelului ({model}) și amprenta SHA-256 în metadate și în subsol',
           model in subiect and 'SHA-256' in subiect and f'Model contract {model}' in text_pdf, subiect[:120])
        ok('PDF: diacriticele din datele introduse se păstrează (Ștefan, Târgu Mureș)', 'Ștefan' in text_pdf and 'Târgu' in text_pdf and 'Mureș' in text_pdf, text_pdf[:160])
        flat = ' '.join(text_pdf.split())
        ok('PDF: textul modelului are diacritice (Părți contractante, ASOCIAȚIA BRAȚE PRIETENE, Forța majoră)',
           all(x in flat for x in ('Părți contractante', 'ASOCIAȚIA BRAȚE PRIETENE', 'Forța majoră', 'președinte')), flat[:200])
        ok(f'PDF: are cel puțin 2 pagini, numerotate', len(cit.pages) >= 2 and f'Pagina 1 din {len(cit.pages)}' in text_pdf, str(len(cit.pages)))
    except ImportError:
        print('(pypdf lipsește: conținutul PDF nu e verificat)')
    ok('nicio cerere externă la generarea contractului', not externe, '; '.join(externe[:3]))
    ok('fără erori JS (contract)', not erori, '; '.join(erori))
    ctx.close()


@test
def tabele_360(b):
    """Tabele la 360 px: pagina nu depășește lățimea ecranului, tabelele derulabile au focus"""
    for pag in ('povestea-lui-alex', 'acc', 'transparenta', 'confidentialitate'):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 360, 'height': 780})
        p.goto(f'{BAZA}/{pag}?lang=ro'); gata(p)
        lat = p.evaluate('document.documentElement.scrollWidth')
        ok(f'360 px /{pag}: fără depășire orizontală', lat <= 361, f'{lat}px')
        fara_focus = p.evaluate("[...document.querySelectorAll('.table-wrap')].filter(w => w.scrollWidth > w.clientWidth && w.tabIndex < 0).length")
        ok(f'360 px /{pag}: tabelele derulabile se pot accesa cu tastatura', fara_focus == 0, str(fara_focus))
        if pag == 'confidentialitate':
            maxw = p.evaluate("Math.max(0, ...[...document.querySelectorAll('.prose table')].map(t => t.scrollWidth))")
            ok('360 px /confidentialitate: tabelele încap rezonabil (< 900px)', maxw < 900, f'{maxw}px')
        ok(f'fără erori JS (/{pag})', not erori, '; '.join(erori))
        ctx.close()


@test
def text_marit_android(b):
    """Browserul din Instagram/Facebook pe Android mărește literele de 1,5–2 ori: titlul și numele asociației nu se rup, nimic nu iese din ecran"""
    for m in (1.5, 2):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 360, 'height': 780})
        # imităm telefonul: proba din ui.js vede literele mărite, apoi le mărim pe toate
        p.add_init_script("""(() => { const g = window.getComputedStyle; window.getComputedStyle = function (e, x) {
            const c = g.call(window, e, x); return e.style && e.style.fontSize === '100px' ? { fontSize: (100 * %s) + 'px' } : c; }; })()""" % m)
        p.goto(f'{BAZA}/redirectioneaza-3-5?lang=ro'); gata(p)
        r = p.evaluate("""m => { const l = [...document.body.querySelectorAll('*')].filter(e => !e.closest('svg'));
            const f = l.map(e => parseFloat(getComputedStyle(e).fontSize));
            l.forEach((e, i) => e.style.setProperty('font-size', f[i] * m + 'px', 'important'));
            const randuri = (e, cuvant) => { const w = document.createTreeWalker(e, 4); let t; while ((t = w.nextNode())) { const k = t.data.indexOf(cuvant);
                if (k >= 0) { const d = document.createRange(); d.setStart(t, k); d.setEnd(t, k + cuvant.length); return new Set([...d.getClientRects()].map(x => Math.round(x.top))).size; } } return 0; };
            return { titlu: randuri(document.querySelector('h1'), 'Redirecționează'), nume: randuri(document.querySelector('.brand span'), 'Asociația'),
                     nume2: randuri(document.querySelector('.brand span'), 'Prietene'), lat: document.documentElement.scrollWidth }; }""", m)
        ok(f'litere mărite de {m} ori: cuvintele nu se rup și pagina încape', r == {'titlu': 1, 'nume': 1, 'nume2': 1, 'lat': r['lat']} and r['lat'] <= 361, str(r))
        ok(f'litere mărite de {m} ori: fără erori JS', not erori, '; '.join(erori))
        ctx.close()
    ctx, p, _, _ = pagina_noua(b, viewport={'width': 360, 'height': 780})
    p.goto(f'{BAZA}/redirectioneaza-3-5?lang=ro'); gata(p)
    ok('literele obișnuite nu schimbă mărimea paginii', not p.evaluate('document.documentElement.style.zoom'))
    ctx.close()


@test(('ro',), ('en',))
def toate_paginile(b, limba):
    """Toate paginile (RO și EN): fără erori JS și fără resurse blocate de CSP; analiza nu se încarcă implicit"""
    rad = pathlib.Path(RAD)
    pag = [f.stem for f in sorted(rad.glob('*.html')) if f.stem not in ('google40f2770ab8196059', 'donatii', 'newsletter')]
    pag += ['articole/' + f.stem for f in sorted((rad / 'articole').glob('*.html')) if f.stem != 'index'] + ['articole/']
    ctx, p, erori, externe = pagina_noua(b)
    for x in pag:
        p.goto(f'{BAZA}/{"" if x == "index" else x}?lang={limba}'); gata(p)
    ok(f'{limba.upper()}, {len(pag)} pagini: fără erori JS și fără blocări CSP', not erori, '; '.join(erori[:5]))
    externe = [u for u in externe if not u.startswith(('https://formular230.ro/', 'https://d568a95a.sibforms.com/'))]  # widgetul 230 și formularul de newsletter Brevo, încărcate intenționat
    ok(f'{limba.upper()}: nicio cerere externă la încărcarea paginilor (analiza e inactivă)', not externe, '; '.join(externe[:3]))


@test
def hreflang(b):
    """hreflang și canonical per limbă"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/acc?lang=en'); gata(p)
    can = p.evaluate("document.querySelector('link[rel=canonical]').href")
    ok('EN /acc?lang=en: canonical spre versiunea statică /en/acc', can.endswith('/en/acc'), can)
    p.goto(BAZA + '/acc?lang=ro'); gata(p)
    can = p.evaluate("document.querySelector('link[rel=canonical]').href")
    ok('RO /acc: canonical fără parametru', can == 'https://brateprietene.ro/acc', can)
    hl = p.evaluate("[...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => l.hreflang).join(',')")
    ok('RO /acc: hreflang ro,en,de,x-default', hl == 'ro,en,de,x-default', hl)


def alege_limba(p, l):
    """Schimbă limba din antet, ca un vizitator: din lista selectorului (telefon, tabletă) sau de pe coduri (ecran lat)"""
    if p.locator('.lang-btn').is_visible(): p.click('.lang-btn')
    p.click(f'.lang-lista button[data-lang="{l}"]')


@test
def articole_limbi(b):
    """Articolele în engleză (/en/articole/): text, titlu, date structurate, căutare, schimbarea limbii; /proiect fără ?p= are H1 și titlu tradus"""
    ctx, p, erori, externe = pagina_noua(b)
    ro_ = re.compile('[ăâîșțĂÂÎȘȚ]')
    p.goto(BAZA + '/articole/cancerul-in-romania?lang=en'); p.wait_for_url('**/en/articole/cancerul-in-romania'); gata(p)
    d = p.evaluate("document.querySelector('meta[name=description]').content")
    ok('EN articol: ?lang=en duce la versiunea engleză, cu descrierea ei', d.startswith('About 100,000 new diagnoses') and p.title().startswith('Cancer in Romania'), d[:60])
    cap = p.evaluate("""() => ({lang: document.documentElement.lang, can: document.querySelector('link[rel=canonical]').href,
        hl: [...document.querySelectorAll('link[hreflang]')].map((l) => l.hreflang + ' ' + l.getAttribute('href')).join(','), og: document.querySelector('meta[property="og:image"]').content,
        ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => JSON.parse(s.textContent))})""")
    ok('EN articol: limba, adresa canonică, hreflang, imaginea și datele structurate', cap['lang'] == 'en' and cap['can'] == 'https://brateprietene.ro/en/articole/cancerul-in-romania'
       and 'ro https://brateprietene.ro/articole/cancerul-in-romania' in cap['hl'] and cap['og'].endswith('-en.jpg')
       and cap['ld'][0]['inLanguage'] == 'en' and cap['ld'][0]['headline'].startswith('Cancer in Romania'), str(cap)[:300])
    en_ = json.load(open(os.path.join(RAD, 'content/articole-en.json'), encoding='utf-8'))
    rele = []
    for s in en_:
        p.goto(f'{BAZA}/en/articole/{s}'); gata(p)
        t = p.evaluate("(() => { const c = document.querySelector('main').cloneNode(true); c.querySelectorAll('.art-sources li').forEach((e) => e.remove()); return c.textContent; })()")
        t = re.sub('Brațe Prietene|Restart la Viață', '', t)
        if ro_.search(t) or p.locator('.art-foto img').evaluate('(i) => i.naturalWidth') < 640 or p.locator('main a[href^="/articole/"], main a[href*="lang=en"]').count():
            rele.append(s)
    ok(f'EN: {len(en_)} articole fără text rămas în română, cu coperta englezească și linkuri spre engleză', not rele, ', '.join(rele))
    p.goto(BAZA + '/en/articole/'); gata(p)
    ok('EN lista: toate articolele traduse', p.locator('.at-item').count() == len(en_) and not ro_.search(p.locator('main').text_content().replace('Brațe', '').replace('Viață', '')))
    p.fill('#at-q', 'smoking'); p.wait_for_timeout(300)
    ok('EN lista: căutarea merge în engleză', 'Quitting smoking' in p.locator('.at-item:visible .at-title').first.inner_text())
    p.goto(BAZA + '/en/articole/cancerul-in-lume'); gata(p)
    p.evaluate("window.I18N.seteaza('ro')"); p.wait_for_url(BAZA + '/articole/cancerul-in-lume'); gata(p)
    ok('EN articol → RO: aceeași pagină, în română', p.locator('h1').inner_text().startswith('Cancerul în lume') and not p.locator('.art-lang').is_visible())
    p.evaluate("window.I18N.seteaza('en')"); p.wait_for_url('**/en/articole/cancerul-in-lume'); gata(p)
    ok('RO articol → EN: aceeași pagină, în engleză', p.locator('h1').inner_text().startswith('Cancer worldwide'))
    p.goto(BAZA + '/articole/cancerul-in-lume'); gata(p)
    ok('articol în română, cu meniul în engleză: link spre versiunea engleză', p.locator('a.art-lang').is_visible() and p.locator('a.art-lang').get_attribute('href') == '/en/articole/cancerul-in-lume')
    p.goto(BAZA + '/?lang=en'); gata(p)
    ok('/?lang=en: cardurile articolelor, în engleză', p.locator('#art-track li:not([hidden])').count() > 0 and not ro_.search(p.locator('#art-track').inner_text())
       and p.locator('#art-track img').first.get_attribute('src').endswith('-card-en.webp'))
    # germana: meniul în germană, articolul în engleză, cu notă; în Google contează doar adresa din /en/
    p.goto(BAZA + '/articole/cancerul-in-lume?lang=de'); p.wait_for_url('**/de/articole/cancerul-in-lume'); gata(p)
    d = p.evaluate("""() => ({l: document.documentElement.lang, m: document.querySelector('main').lang, n: document.querySelector('.art-lang [data-i18n]').lang, h: document.querySelector('h1').textContent,
        nota: document.querySelector('.art-lang').textContent, can: document.querySelector('link[rel=canonical]').href, meniu: document.querySelector('.main-nav [data-i18n="nav.articles"]').textContent})""")
    ok('DE articol: meniu în germană, text în engleză marcat ca atare, notă, adresa canonică în /en/', d['l'] == 'de' and d['m'] == 'en' and d['n'] == 'de' and d['h'].startswith('Cancer worldwide')
       and 'nur auf Rumänisch und Englisch' in d['nota'] and p.locator('.art-de a').get_attribute('href') == '/articole/cancerul-in-lume' and d['can'] == 'https://brateprietene.ro/en/articole/cancerul-in-lume' and d['meniu'] == 'Artikel', str(d))
    ok('DE articol: linkurile spre alte articole rămân în /de/', p.locator('.art-more a:not([href^="/de/articole/"])').count() == 0 and p.locator('.art-more a').count() == 3)
    p.goto(BAZA + '/de/articole/'); gata(p); p.fill('#at-q', 'smoking'); p.wait_for_timeout(300)
    ok('DE lista: nota și căutarea în engleză', p.locator('.art-lang').is_visible() and 'Quitting smoking' in p.locator('.at-item:visible .at-title').first.inner_text())
    p.goto(BAZA + '/de/articole/cancerul-in-lume'); gata(p)
    alege_limba(p, 'ro'); p.wait_for_url(BAZA + '/articole/cancerul-in-lume'); gata(p)
    ok('DE articol → RO: aceeași pagină, în română, fără notă', p.locator('h1').inner_text().startswith('Cancerul în lume') and not p.locator('.art-lang').is_visible())
    ok('articole EN și DE: fără erori JS', not erori, '; '.join(erori))
    p.goto(BAZA + '/proiect?lang=de'); gata(p)
    ok('DE /proiect fără proiect: H1 și titlu în germană', p.locator('#proiect h1').inner_text() == 'Projekt nicht gefunden'
       and p.title().startswith('Projekt nicht gefunden'), p.title())


@test
def card_acasa(b):
    """Cardul de pe prima pagină e deja în HTML: JavaScript nu îl redesenează când e identic (altfel poza apare de două ori)"""
    ctx2, p2, _, _ = pagina_noua(b)
    p2.add_init_script("document.addEventListener('DOMContentLoaded', () => { window.__poza = document.querySelector('#proiect-curent .feat-img'); })")
    for u in ['/?lang=ro', '/?lang=en', '/?lang=de'] + [f'/{l}/' for l in ('en', 'de') if os.path.exists(f'{l}/index.html')]:
        p2.goto(BAZA + u); gata(p2)
        ok(f'{u}: poza de pe prima pagină nu e redesenată', p2.evaluate("!!window.__poza && window.__poza === document.querySelector('#proiect-curent .feat-img')"))
    p2.goto(BAZA + '/?lang=en'); gata(p2)
    ok('/?lang=en: cardul de pe prima pagină e tradus complet (text, link, descrierea pozei)', p2.evaluate("""() => {
        const c = document.querySelector('#proiect-curent'), l = c.querySelector('.feat-img-link');
        return !/[ăâîșț]/i.test(c.querySelector('h2').textContent + l.getAttribute('aria-label')) && l.getAttribute('href') === c.querySelector('.cta-actions a').getAttribute('href');
    }"""))
    ctx2.close()


@test
def erori_formular(b):
    """Sponsorizare: erorile apar lângă câmpuri, în limba paginii, legate de câmp; dispar când câmpul e corectat"""
    ctx2, p2, _, _ = pagina_noua(b)
    for limba, gol in (('ro', 'Completați acest câmp.'), ('en', 'Please fill in this field.'), ('de', 'Bitte füllen Sie dieses Feld aus.')):
        p2.goto(f'{BAZA}/sponsorizare-firme?lang={limba}'); gata(p2)
        p2.check('input[name="co-varianta"][value="transfer"]')
        p2.fill('input[name="cui"]', 'RO12345678'); p2.fill('input[name="email"]', 'nume@')
        p2.click('#gen-contract')
        r = p2.evaluate("""() => ['firma', 'cui', 'email', 'suma'].map((n) => { const i = document.querySelector(`[name=${n}]`);
            return [i.getAttribute('aria-invalid'), (document.getElementById(i.getAttribute('aria-describedby')) || {}).textContent || '']; })""")
        ok(f'{limba.upper()} /sponsorizare-firme: erori lângă câmp, în limba paginii', all(x[0] == 'true' and x[1] for x in r) and r[0][1] == gol and r[1][1] != gol and r[2][1] != gol, str(r))
        ok(f'{limba.upper()} /sponsorizare-firme: cursorul merge la primul câmp greșit', p2.evaluate('document.activeElement.name') == 'firma')
        p2.fill('input[name="firma"]', 'Test SRL')
        ok(f'{limba.upper()} /sponsorizare-firme: eroarea dispare după corectare', p2.locator('#err-firma').count() == 0)


@test
def sari_la_continut(b):
    """„Sari la conținut” e primul la Tab și duce la conținut"""
    ctx2, p2, er2, _ = pagina_noua(b)
    for u in ('/?lang=ro', '/transparenta?lang=ro', '/articole/?lang=ro', '/articole/cancerul-in-lume?lang=ro'):
        p2.goto(BAZA + u); gata(p2); p2.keyboard.press('Tab')
        intai = p2.evaluate("document.activeElement.className"); p2.keyboard.press('Enter')
        ok(f'{u}: „Sari la conținut” funcționează', intai == 'skip' and p2.evaluate('document.activeElement.id') == 'continut')


@test
def resurse(b):
    """Resurse: cinci grupuri, în fiecare limbă"""
    ctx2, p2, er2, _ = pagina_noua(b)
    for limba in ('ro', 'en', 'de'):
        p2.goto(f'{BAZA}/resurse?lang={limba}'); gata(p2)
        ok(f'{limba.upper()} /resurse: cinci grupuri, 22 de resurse', p2.locator('#linkuri-lista h2').count() == 5 and p2.locator('#linkuri-lista li').count() == 22)


@test(('ro',), ('en',), ('de',))
def cautare(b, l):
    """Căutarea din tot site-ul: se deschide din prima pagină și din meniu, găsește ce trebuie, nu trimite ce scrie omul"""
    ctx, p, erori, externe = pagina_noua(b, viewport={'width': 390, 'height': 800})
    cereri = []
    p.on('request', lambda r: cereri.append(r.url))
    p.goto(f'{BAZA}/?lang={l}'); gata(p)
    ok(f'{l}: căutarea nu descarcă nimic înainte de deschidere', not [u for u in cereri if 'cautare' in u])
    p.click('.hero-cauta'); p.wait_for_selector('.ct-dialog[open]'); gata(p)
    ok(f'{l}: cursorul e în câmp, iar fereastra încape pe telefon', p.evaluate("document.activeElement.id === 'ct-q' && document.querySelector('.ct-dialog').scrollWidth <= innerWidth"))

    def cauta(q):
        p.fill('#ct-q', q); p.wait_for_timeout(300); gata(p)
        return p.evaluate("[...document.querySelectorAll('.ct-rez a')].map(a => a.href)")
    for q, parte in {'ro': (('pensie de boala', 'cnpp.ro'), ('nu am asigurare', 'Ghidul-asiguratului'), ('screning', '/articole/screening'), ('vreau sa mor', 'deprehub.ro'),
                            ('cancer de sân', 'cancer_de_san.pdf'), ('unde merg banii', '/transparenta'), ('acc', '/acc')),
                     'en': (('no insurance', 'cancer_de_san.pdf'), ('second opinion', '/en/articole/a-doua-opinie'), ('side effects', 'adr.anm.ro'), ('depressed', 'deprehub.ro')),
                     'de': (('Nebenwirkungen', 'adr.anm.ro'), ('Rauchen', '/de/articole/renuntarea-la-fumat'), ('Brustkrebs', 'cancer_de_san.pdf'), ('deprimiert', 'deprehub.ro'))}[l]:
        r = cauta(q)
        ok(f'{l}: „{q}” găsește {parte}', any(parte in u for u in r), str(r[:4]))
    r = cauta('xyzqq')
    ok(f'{l}: fără rezultate, apare mesajul și linkul spre sprijin', len(r) == 1 and 'cere-sprijin' in r[0] and p.inner_text('.ct-status') != '')
    ok(f'{l}: ce scrie omul nu apare în nicio cerere și nici în adresă', not [u for u in cereri + [p.url] if 'xyzqq' in u or 'insurance' in u] and not externe, str(externe))
    p.keyboard.press('Escape')
    ok(f'{l}: Escape închide și redă cursorul butonului', p.evaluate("!document.querySelector('.ct-dialog').open && document.activeElement.classList.contains('hero-cauta')"))
    pagina = '/acc' if l == 'ro' else f'/{l}/acc'
    p.goto(BAZA + pagina); gata(p); p.click('.search-toggle'); p.wait_for_selector('.ct-dialog[open]'); gata(p)
    ok(f'{l}: lupa din meniu merge și pe {pagina}', cauta('ACC') != [])
    p.goto(f'{BAZA}/faq?lang={l}#i3'); gata(p)
    ok(f'{l}: /faq#i3 deschide a treia întrebare', p.evaluate("[...document.querySelectorAll('.faq-list details')].findIndex(d => d.open)") == 2)
    ok(f'{l}: căutare fără erori', not erori, str(erori))


@test
def spatiere_320(b):
    """320 px, cu spațierea textului mărită de cititor (WCAG 1.4.12): nimic nu iese din ecran"""
    ctx2, p2, _, _ = pagina_noua(b, viewport={'width': 320, 'height': 800}, bypass_csp=True)
    rele = []
    for limba in ('ro', 'en', 'de'):
        for u in ('/', '/confidentialitate', '/povestea-lui-alex', '/redirectioneaza-3-5', '/articole/'):
            p2.goto(f'{BAZA}{u}?lang={limba}'); gata(p2)
            p2.add_style_tag(content='*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}')
            diagnostic = p2.evaluate("""() => {
                const round = n => Math.round(n * 10) / 10;
                const selectors = ['html','body','header','main','.home-art','.home-art > .wrap','.art-carousel','#art-track','footer'];
                const containere = selectors.map(sel => {
                    const e = document.querySelector(sel);
                    if (!e) return sel + ': absent';
                    const r = e.getBoundingClientRect(), c = getComputedStyle(e);
                    return sel + ': left=' + round(r.left) + ' right=' + round(r.right) +
                      ' width=' + round(r.width) + ' client=' + e.clientWidth + ' scroll=' + e.scrollWidth +
                      ' overflowX=' + c.overflowX + ' min=' + c.minWidth + ' max=' + c.maxWidth;
                });
                const html = document.documentElement, body = document.body;
                const horsCarrousel = [...document.querySelectorAll('body *')].map(e => {
                    const r = e.getBoundingClientRect(), c = getComputedStyle(e);
                    return {e, right:round(r.right), left:round(r.left), width:round(r.width), position:c.position};
                }).filter(x => x.width && (x.right > innerWidth + 1 || x.left < -1) &&
                    x.position !== 'fixed' && !x.e.closest('.art-carousel'))
                  .sort((a,b) => Math.max(b.right-innerWidth,-b.left) - Math.max(a.right-innerWidth,-a.left))
                  .slice(0,8)
                  .map(x => x.e.tagName.toLowerCase() + (x.e.id ? '#' + x.e.id : '') +
                    (typeof x.e.className === 'string' && x.e.className ? '.' + x.e.className.trim().replace(/\\s+/g,'.') : '') +
                    ' left=' + x.left + ' right=' + x.right + ' width=' + x.width +
                    ' text=' + (x.e.innerText || '').trim().slice(0,60));
                const meniu = Math.max(0, ...[...document.querySelectorAll('header .menu-toggle')].map(e => Math.round(e.getBoundingClientRect().right)));
                return {meniu, viewport:innerWidth, docClient:html.clientWidth, docScroll:html.scrollWidth,
                    bodyClient:body.clientWidth, bodyScroll:body.scrollWidth, containere, horsCarrousel};
            }""")
            if max(diagnostic['docScroll'], diagnostic['bodyScroll'], diagnostic['meniu']) > 320:
                rele.append(f'{limba} {u}: document={diagnostic["docScroll"]} body={diagnostic["bodyScroll"]} meniu={diagnostic["meniu"]}; ' +
                    'containere: ' + ' | '.join(diagnostic['containere']) +
                    '; în afara caruselului: ' + ' | '.join(diagnostic['horsCarrousel']))
    ok('320 px, cu spațiere mărită: nimic nu iese din ecran', not rele, '; '.join(rele))


@test
def proiecte_in_html(b):
    """„Despre noi”: cardul proiectului e în HTML (se citește și fără JavaScript) și se traduce"""
    ctx2, p2, _, _ = pagina_noua(b, java_script_enabled=False)
    p2.goto(BAZA + '/despre-noi')
    ok('Despre noi, fără JavaScript: cardul proiectului se vede', p2.locator('#proiecte-toate .project-card h3').first.is_visible())
    ctx3, p3, _, _ = pagina_noua(b)
    p3.goto(BAZA + '/despre-noi?lang=en'); gata(p3)
    ok('Despre noi, EN: cardul proiectului e tradus', 'Alex' in p3.locator('#proiecte-toate h3').first.inner_text() and p3.locator('#proiecte-toate [lang="ro"]').count() == 0)


@test
def text_minim(b):
    """Pe telefon, textul din Transparență are cel puțin 14 px și pagina nu iese din ecran"""
    ctx2, p2, er2, _ = pagina_noua(b)
    p2.set_viewport_size({'width': 320, 'height': 700}); p2.goto(BAZA + '/transparenta?lang=ro'); gata(p2)
    ok('/transparenta la 320 px: text de minimum 14 px, fără depășire', p2.evaluate("""() => document.documentElement.scrollWidth <= 320 &&
        [...document.querySelectorAll('main *')].every((e) => !e.offsetParent || ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || parseFloat(getComputedStyle(e).fontSize) >= 14)"""))
    ctx2.close()


@test
def traduceri(b):
    """Traducerile: se descarcă doar limba afișată; schimbarea limbii pe loc funcționează (politicile nu au versiuni statice)"""
    for u, vrute in (('/?lang=ro', set()), ('/?lang=en', {'en'}), ('/articole/?lang=de', {'de'}), ('/en/', {'en'})):
        if u == '/en/' and not os.path.exists('en/index.html'):
            continue
        ctx2, p2, er2, _ = pagina_noua(b); luate = []
        p2.on('request', lambda r, l=luate: l.append(r.url.split('i18n-')[1][:2]) if 'i18n-' in r.url else None)
        p2.goto(BAZA + u); gata(p2)
        ok(f'{u}: se descarcă doar traducerea necesară', set(luate) == vrute and len(luate) == len(vrute) and not er2, f'{luate} {er2}')
        ctx2.close()
    ctx2, p2, er2, _ = pagina_noua(b)
    p2.goto(BAZA + '/disclaimer?lang=ro'); gata(p2)
    p2.evaluate("window.I18N.seteaza('en')"); gata(p2); p2.wait_for_timeout(300)
    ok('schimbarea limbii pe loc: meniul devine englez', p2.locator('#main-nav .nav-grup-btn').inner_text().strip() == 'For patients' and not er2, str(er2))
    p2.evaluate("window.I18N.seteaza('ro')"); p2.wait_for_timeout(200)
    ok('schimbarea limbii pe loc: revine la română', p2.locator('#main-nav .nav-grup-btn').text_content().strip() == 'Pentru pacienți')


@test
def acc(b):
    """Pagina ACC: glosarul și sursele se deschid; linkul „Surse” de sus le deschide; avertismentul rămâne la vedere"""
    ctx2, p2, er2, _ = pagina_noua(b)
    for u in ('/acc?lang=ro', '/acc?lang=en', '/acc?lang=de'):
        p2.goto(BAZA + u); gata(p2)
        inchise = p2.evaluate("['glosar', 'surse'].every((i) => { const d = document.getElementById(i); return d && d.tagName === 'DETAILS' && !d.open; })")
        p2.click('.page-meta a[href="#surse"]'); p2.wait_for_timeout(200)
        ok(f'{u}: glosar și surse pliate, „Surse” se deschide din link', inchise and p2.evaluate("document.getElementById('surse').open") and p2.locator('#surse li').count() == 27)
        ok(f'{u}: fiecare link din cuprins duce la o secțiune din pagină', p2.evaluate("(() => { const l = [...document.querySelectorAll('.acc-cuprins a')]; return l.length === 11 && l.every((a) => document.getElementById(a.getAttribute('href').slice(1))); })()"))
        ok(f'{u}: avertismentul „nerevizuit de un medic” e vizibil', p2.evaluate("[...document.querySelectorAll('#acc-text em')].some((e) => e.offsetParent && !e.closest('details'))"))


@test
def abonare_articol(b):
    """La finalul articolului: abonarea la newsletter deschide fereastra"""
    ctx2, p2, er2, _ = pagina_noua(b)
    p2.goto(BAZA + '/articole/cancerul-in-lume?lang=ro'); gata(p2)
    p2.click('.art-nl [data-newsletter]'); p2.wait_for_timeout(300)
    ok('articol: butonul de abonare deschide formularul', p2.locator('dialog[open] .nl-frame').count() == 1)
    ctx2.close()


@test
def pagini_en_de(b):
    """Versiunile statice /en/ și /de/ (generate de tools/limbi.py), dacă există"""
    ctx, p, erori, externe = pagina_noua(b)
    if os.path.exists(os.path.join(RAD, 'en', 'acc.html')):
        erori_l = []
        for u, limba_a, h1 in (('/en/acc', 'en', 'What is adenoid cystic carcinoma'), ('/de/transparenta', 'de', 'Transparenz'), ('/en/', 'en', 'No one should')):
            p.goto(BAZA + u); gata(p)
            if p.evaluate('document.documentElement.lang') != limba_a or h1 not in p.locator('h1').first.inner_text():
                erori_l.append(u)
        ok('paginile /en/ și /de/: limba și titlul H1 corecte', not erori_l, ', '.join(erori_l))
        p.goto(BAZA + '/en/acc'); gata(p)
        alege_limba(p, 'ro'); gata(p)
        ok('comutarea limbii pe /en/acc duce la /acc în română', p.url.rstrip('/').endswith('/acc') and p.evaluate('document.documentElement.lang') == 'ro', p.url)
        p.evaluate("localStorage.setItem('lang','ro')")


@test
def transparenta(b):
    """Transparență: puntea total → sold, Stripe împărțit, datele separate, nota de pe prima pagină"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/transparenta?lang=ro'); gata(p)
    ok('Transparență: detaliile sunt pliate la început, cifrele de sus sunt vizibile',
       p.locator('.trd details[open]').count() == 0 and p.locator('.trk li:visible').count() == 4 and p.locator('#rc-log').is_hidden())
    _k = [p.locator(x).inner_text() for x in ('#tr-total', '#tr-k-out', '#tr-k-fee', '#tr-k-av')]
    ok('Transparență: patru cifre, în lei, cu echivalentul în dolari', all(re.fullmatch(r'[\d.]+ lei\s+≈\s[\d.]+\s\$', x) for x in _k) and len(set(_k)) == 4, str(_k))
    _w = p.locator('#tr-w-list').inner_text()
    ok('Transparență: bara „Unde sunt banii” are trei părți cu procente', p.locator('#tr-w-bar span').count() == 3 and _w.count('%') == 3, _w)
    ok('Transparență: banii altor beneficiari, separat de totalul pentru Alex',
       p.locator('#trp-sp').inner_text() not in p.locator('.trp-p.alex').inner_text() and 'Nu intră în totalul' in p.locator('.trp-p.alti').inner_text())
    ok('Transparență: fiecare cifră de sus are perioada', all('2026' in x or '202' in x for x in p.locator('.trk em').all_inner_texts()) and p.locator('.trk em').count() == 4)
    ok('Transparență: destinația banilor rămași se vede fără clic', p.locator('#bani-ramasi').is_visible() and 'o anunțăm aici' in p.locator('.trk-left').inner_text())
    p.goto(BAZA + '/transparenta?lang=ro#metodologie'); gata(p)
    ok('Transparență: un link către o secțiune pliată o deschide', p.locator('#metodologie[open]').count() == 1)
    p.goto(BAZA + '/transparenta?lang=ro'); gata(p)
    p.evaluate("document.querySelectorAll('.trd details').forEach(d => d.open = true)")
    punte = p.locator('#tr-bridge').inner_text()
    ok('Transparență: puntea de la totalul pentru Alex la sold, cu calculul la ban',
       'Total strâns pentru Alex' in punte and 'Comisioane bancare și Stripe' in punte and 'Calculul la ban' in punte, punte[:200])
    ok('Transparență: sponsorizările speciale apar separat de totalul pentru Alex', 'Separat de acest total' in punte, punte[-200:])
    bal = p.locator('#rc-bal').inner_text()
    ok('Transparență: soldul Stripe împărțit în disponibil și în curs de decontare',
       'disponibil pentru virare' in bal and 'în curs de decontare' in bal, bal[-200:])
    upd = p.locator('#tr-updated').inner_text()
    ok('Transparență: data soldurilor separată de data corectării și a verificării',
       upd.startswith('Situația conturilor la') and 'verificat la' in upd and ('corectat la' in upd) == ('corectat' in json.load(urllib.request.urlopen(BAZA + '/content/transparenta.json'))), upd)
    p.goto(BAZA + '/transparenta?lang=en'); gata(p)
    p.evaluate("document.querySelectorAll('.trd details').forEach(d => d.open = true)")
    ok('Transparency EN: puntea în engleză', 'Total raised for Alex' in p.locator('#tr-bridge').inner_text())
    p.goto(BAZA + '/?lang=ro'); gata(p)
    nota = p.locator('#trs-note').inner_text()
    ok('Prima pagină: nota despre banii disponibili', 'strâns minus plătit' in nota, nota)
    p.evaluate("localStorage.setItem('lang','ro')")


@test
def subsol_poveste(b):
    """Footerul fără mențiunea despre instrumentele AI; povestea fără numele și vârstele copiilor (decizia lui Alex, 21.12.2026)"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/povestea-lui-alex?lang=ro'); gata(p)
    corp = p.locator('body').text_content()  # și textul din secțiunile pliate
    ok('footer fără „verificat de Gemini și ChatGPT”', 'Gemini' not in corp and 'ChatGPT' not in corp)
    ok('povestea fără numele copiilor și fără detaliul despre moștenirea variantei ATR',
       'Andrei' not in corp and 'Bogdan' not in corp and 'germinal' not in corp)


@test
def text_static_en_de(b):
    """Faza 3: nota cu bani, povestea fără „înseamnă că tratamentul funcționează”, HTML static EN/DE fără română"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); gata(p)
    ok('prima pagină: diferența în lei, cu bani (616,67 lei)', '616,67 lei' in p.locator('#trs-note').inner_text(), p.locator('#trs-note').inner_text())
    p.goto(BAZA + '/povestea-lui-alex?lang=ro'); gata(p)
    corp = p.locator('body').text_content()  # și textul din secțiunile pliate
    ok('povestea: speranță, fără afirmația că tratamentul funcționează',
       'înseamnă că tratamentul funcționează' not in corp and 'îmi dă speranță' in corp)
    import re as _re2, os as _os2
    rad = RAD
    for _l in ('en', 'de'):
        for _pg in ('index', 'transparenta', 'resurse'):
            _f = _os2.path.join(rad, _l, _pg + '.html')
            if not _os2.path.exists(_f):
                continue
            _s = open(_f, encoding='utf-8').read()
            _s = _re2.sub(r'<script.*?</script>|<style.*?</style>|<ul class="art-list art-track"[^>]*lang="ro">.*?</ul>', '', _s, flags=_re2.S)
            _m = _s[_s.find('<main'):_s.find('</main>')]
            _t = _re2.sub(r'<[^>]+>', ' ', _m)
            for _x in ('Brațe Prietene', 'Mâță', 'Asociația', 'Tarniței', 'România', 'Registrul entităților', 'Restart la Viață', 'Chiricuță'):
                _t = _t.replace(_x, '')
            _og = ' '.join(_re2.findall(r'<meta property="og:(?:title|description)" content="([^"]*)"', open(_f, encoding='utf-8').read()))
            for _x in ('Brațe Prietene', 'Mâță'):
                _og = _og.replace(_x, '')
            ok(f'/{_l}/{_pg}: Open Graph în limba paginii', not _re2.search('[ăâîșțĂÂÎȘȚ]', _og), _og[:120])
            ok(f'HTML static /{_l}/{_pg} (fără JavaScript): fără text în română', not _re2.search('[ăâîșțĂÂÎȘȚ]', _t),
               (_re2.search('.{0,60}[ăâîșțĂÂÎȘȚ].{0,60}', _t) or [''])[0])


@test
def audit_final(b):
    """Auditul final: politica, puntea, ACC fără „lastReviewed”, nota EN cu echivalent, contact pentru presă"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/confidentialitate?lang=ro'); gata(p)
    pol = p.locator('main').text_content()
    ok('politica: trimiterea unui mesaj nu e considerată consimțământ explicit',
       'nu considerăm trimiterea lui drept consimțământ explicit' in pol and 'consimțământul explicit pe care ni-l dați trimițându-le' not in pol)
    p.goto(BAZA + '/transparenta?lang=ro'); gata(p)
    p.evaluate("document.querySelectorAll('.trd details').forEach(d => d.open = true)")
    _pt = p.locator('#tr-bridge').inner_text()
    ok('puntea: doar banii asociației, fără Zelle',
       '537.269,09 − 226.700,00' in _pt and 'Zelle' not in _pt, _pt[-300:])
    for _l, _g in (('ro', 'soția lui Alex'), ('en', 'the wife of Alex'), ('de', 'die Ehefrau von Alex')):
        p.goto(BAZA + ('/transparenta?lang=ro' if _l == 'ro' else f'/{_l}/transparenta')); gata(p)
        ok(f'transparența {_l}: nota de guvernanță', _g in p.locator('#guvernanta + ul').inner_text())
    p.goto(BAZA + '/acc?lang=ro'); gata(p)
    _ld = p.locator('script[type="application/ld+json"]').first.text_content()
    ok('ACC: date structurate fără „lastReviewed” (pagina nu e revizuită medical)', 'lastReviewed' not in _ld and 'dateModified' in _ld)
    for _l in ('en', 'de'):
        p.goto(BAZA + f'/{_l}/acc'); gata(p)
        _d = json.loads(p.locator('script[type="application/ld+json"]').first.text_content())
        ok(f'/{_l}/acc: date structurate în limba paginii', _d['inLanguage'] == _l and _d['url'].endswith(f'/{_l}/acc') and 'Ce este' not in _d['name'] and 'glande' not in json.dumps(_d).lower(), str(_d)[:200])
    p.goto(BAZA + '/de/'); gata(p)
    ok('DE: articolele apar în engleză, cu nota că există doar în română și engleză și linkuri spre /de/articole/',
       p.locator('#art-track li:not([hidden])').count() > 0 and p.locator('#art-track li a:not([href^="/de/articole/"])').count() == 0
       and not re.search('[ăâîșț]', p.locator('#art-track').inner_text()) and 'nur auf Rumänisch und Englisch' in p.locator('.home-art .art-lang').inner_text()
       and p.locator('footer [data-i18n="nav.articles"]').is_visible())
    p.goto(BAZA + '/en/'); gata(p)
    _tb = p.locator('.trs-table').inner_text()
    ok('EN: articolele apar în engleză, cu linkuri spre /en/articole/; newsletterul spune că e în română',
       p.locator('.home-art:visible').count() == 1 and p.locator('#art-track li').count() > 0
       and p.locator('#art-track li a:not([href^="/en/articole/"])').count() == 0 and not re.search('[ăâîșț]', p.locator('#art-track').inner_text())
       and p.locator('footer [data-i18n="nav.articles"]').is_visible() and 'in Romanian' in p.locator('[data-i18n="nl.text"]').inner_text())
    ok('EN: sumarul pe proiecte (Alex, alți beneficiari, total)', all(x in _tb for x in ('Alex', 'Others', '$106,400', '$8,312', '$44,896', '$61,383')) and '$114,712' in p.locator('#trs-total').inner_text(), _tb)
    ok('EN: nota cu lei și echivalentul în dolari', '616.67 lei (≈ $' in p.locator('#trs-note').inner_text(), p.locator('#trs-note').inner_text())
    p.goto(BAZA + '/despre-noi?lang=ro'); gata(p)
    ok('Despre noi: contact pentru presă', 'Pentru presă' in p.locator('main').inner_text())
    p.evaluate("localStorage.setItem('lang','ro')")


@test
def adresa_newsletter(b):
    """Adresa scurtă /newsletter deschide formularul de abonare, în română"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/newsletter'); p.wait_for_url('**/?lang=ro#newsletter')
    p.wait_for_selector('dialog[open] .nl-frame')
    ok('/newsletter deschide formularul de abonare, în română',
       p.locator('#nl-dialog-title').inner_text() == 'Abonează-te la newsletter' and p.evaluate('document.documentElement.lang') == 'ro')
    p.wait_for_timeout(900)
    ok('/newsletter: tastatura și cititorul de ecran ajung în fereastră', p.evaluate("!!document.activeElement.closest('dialog[open]')"))
    p.goto(BAZA + '/?lang=ro'); gata(p)


@test
def multumim(b):
    """Pagina de mulțumire după donație: invitația la newsletter deschide formularul"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/multumim?lang=ro'); gata(p)
    p.locator('.thanks-card [data-newsletter]').click(); p.wait_for_selector('dialog[open] .nl-frame')
    ok('Mulțumim: butonul de newsletter deschide formularul', p.locator('dialog[open]').count() == 1)
    p.goto(BAZA + '/?lang=ro'); gata(p)


@test
def invitatie(b):
    """Invitația la newsletter: la prima vizită, o singură dată, fără Brevo înainte de clic, niciodată pe paginile sensibile"""
    ci, pi, _, ext = pagina_noua(b, locale='ro-RO', viewport={'width': 360, 'height': 740})
    pi.clock.install(); pi.goto(BAZA + '/cere-sprijin'); pi.wait_for_load_state(); pi.clock.run_for(9000)
    ok('invitația la newsletter nu apare pe Cere sprijin', pi.locator('.nl-invite').count() == 0)
    for u in ('/en/', '/de/', '/articole/?lang=en'):
        pi.goto(BAZA + u); pi.wait_for_load_state(); pi.clock.run_for(4500)
        ok(f'invitația la newsletter nu apare în altă limbă ({u})', pi.locator('.nl-invite').count() == 0)
    pi.goto(BAZA + '/?lang=ro'); pi.wait_for_load_state(); pi.clock.run_for(3000); pi.wait_for_selector('.nl-invite', timeout=5000)
    ok('invitația apare la prima vizită, fără să încarce Brevo', not any('sibforms' in u for u in ext) and 'Prima dată' in pi.locator('.nl-invite').inner_text())
    pi.locator('.nl-invite-open').click(); pi.wait_for_selector('dialog[open] .nl-frame')
    ok('clic pe invitație deschide formularul și o ascunde', pi.locator('.nl-invite').count() == 0)
    pi.goto(BAZA + '/transparenta'); pi.wait_for_load_state(); pi.clock.run_for(9500)
    ok('invitația nu mai apare a doua oară', pi.locator('.nl-invite').count() == 0)
    ci.close()


@test
def cere_sprijin(b):
    """Cere sprijin: rezumat, întrebări și canal sigur pentru documente, în toate limbile"""
    ctx, p, erori, externe = pagina_noua(b)
    # Deocamdată asociația nu primește documente medicale (decizia lui Alex, 21.12.2026)
    for limba, cuvant in (('ro', 'nu primim documente medicale'), ('en', 'do not accept medical documents'), ('de', 'nehmen wir derzeit nicht entgegen')):
        p.goto(f'{BAZA}/cere-sprijin?lang={limba}'); gata(p)
        txt = p.inner_text('main')
        ok(f'{limba.upper()} /cere-sprijin: rezumat + 5 întrebări + fără documente medicale',
           p.locator('.help-short li').count() == 4 and p.locator('.help-faq details').count() == 5 and cuvant in txt)
        ok(f'{limba.upper()} /cere-sprijin: buton de email cu subiect și adresa care se copiază',
           (p.locator('.help-cta a.btn').get_attribute('href') or '').startswith('mailto:contact@brateprietene.ro?subject=') and p.locator('.help-cta .copy').get_attribute('data-copy') == 'contact@brateprietene.ro')
        ok(f'{limba.upper()} /cere-sprijin: emailul precompletat nu are litere pe care unele aplicații le strică (Yahoo Mail pe Android)',
           p.evaluate("[...document.querySelectorAll('main a[href^=mailto]')].every((a) => /^[\\x20-\\x7e\\r\\n]*$/.test(decodeURIComponent(a.href)))"))
        p.click('.help-cta .copy'); p.wait_for_timeout(150)
        ok(f'{limba.upper()} /cere-sprijin: butonul de copiere răspunde', p.locator('#copy-status').inner_text().strip() != '', p.locator('.help-cta .copy').inner_text())


@test
def markdown(b):
    """Markdown curățat (assets/marked-sigur.js): fără script, on…=, javascript:, iframe"""
    ctx, p, erori, externe = pagina_noua(b)
    p.goto(BAZA + '/acc'); gata(p)
    rez = p.evaluate("""() => marked.parse('<img src=x onerror=alert(1)> [a](javascript:alert(1)) <script>alert(1)</script><iframe src=//e.com></iframe> <figure class=acc-fig><img src=/a.webp alt=b></figure>')""")
    ok('markdown curățat: fără script, on…=, javascript:, iframe; figurile rămân',
       all(x not in rez.lower() for x in ('<script', 'onerror', 'javascript:', '<iframe')) and 'class="acc-fig"' in rez and 'alt="b"' in rez, rez)

    ctx.close()


@test
def lista_articole(b):
    """Lista de articole: fiecare articol care are imagine în assets/articole o arată (fără imagine e permis, vezi ARTICOLE.md)"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 844})
    p.goto(BAZA + '/articole/?lang=ro'); gata(p)
    fara = p.evaluate("""async () => {
        const rele = [];
        for (const li of document.querySelectorAll('.at-item')) {
            const img = li.querySelector('.at-foto');
            const r = img && img.src.includes('/' + li.dataset.slug + '-640.webp') && await fetch(img.src);
            if (!r || !r.ok) rele.push(li.dataset.slug);
        }
        return rele;
    }""")
    fara = [x for x in fara if (pathlib.Path(RAD) / 'assets/articole' / f'{x}.jpg').exists()]
    ok('lista de articole: fiecare articol are poza lui', p.locator('.at-item').count() > 0 and not fara, ', '.join(fara))
    ok('lista de articole: prima poză se afișează', p.evaluate("(() => { const i = document.querySelector('.at-foto'); return !!i && i.complete && i.naturalWidth > 0; })()"))
    ok('fără erori JS (lista de articole)', not erori, '; '.join(erori))
    ctx.close()


@test(('ro',), ('en',))
def accesibilitate(b, limba):
    """Accesibilitate (axe-core, WCAG 2.2 A/AA): nicio problemă gravă sau critică pe paginile principale, RO și EN"""
    axe = open(os.path.join(RAD, 'tools', 'vendor', 'axe.min.js')).read()
    # reduced_motion: altfel axe poate măsura contrastul la mijlocul animației de apariție
    ctx = b.new_context(bypass_csp=True, reduced_motion='reduce')
    ctx.add_init_script(NUMARA)  # doar ca să putem injecta axe; CSP-ul e testat separat la punctul 6
    pa = ctx.new_page()
    pa.route('**/sibforms.com/**', lambda r: r.abort())
    probleme = []
    for pag in ('', 'povestea-lui-alex', 'despre-noi', 'transparenta', 'cere-sprijin', 'acc', 'resurse', 'articole/',
                'faq', 'redirectioneaza-3-5', 'sponsorizare-firme', 'feedback', 'confidentialitate', 'disclaimer'):
        pa.goto(f'{BAZA}/{pag}?lang={limba}'); gata(pa)
        pa.add_script_tag(content=axe)
        rez = pa.evaluate("""async () => (await axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}))
            .violations.filter(v => v.impact === 'serious' || v.impact === 'critical')
            .map(v => v.id + ' (' + v.nodes.length + '): ' + v.nodes[0].target.join(' '))""")
        probleme += [f'/{pag}?lang={limba} {r}' for r in rez]
    ok(f'{limba.upper()}: accesibilitate (axe, WCAG 2.2 AA), nicio problemă gravă pe 14 pagini', not probleme, '; '.join(probleme[:4]))
    ctx.close()


@test
def pauza_donatii(b):
    """Din 1 ianuarie 2027: campania pentru Alex s-a încheiat, donațiile directe sunt în pauză; rămân 3,5% și sponsorizarea"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800})
    p.goto(BAZA + '/?lang=ro'); gata(p)
    html = p.content()
    ok('prima pagină: fără Stripe, IBAN, date bancare sau „Donează”; Zelle nu mai apare',
       'stripe.com' not in html and not re.search(r'RO\d{2} ?BTRL', html) and p.locator('details.bank-details, .ibans, .donate-bara, [data-cur]').count() == 0
       and 'Donează' not in p.locator('body').inner_text() and 'zelle' not in html.lower())
    ok('„Cum poți ajuta”: 3,5% și firme, apoi newsletterul',
       p.locator('#sustine .way').count() == 2 and p.locator('#sustine .way a[href$="redirectioneaza-3-5"]').is_visible()
       and p.locator('#sustine .way a[href$="sponsorizare-firme"]').is_visible() and p.locator('#sustine .how-nl a[data-newsletter]').is_visible()
       and not p.locator('#sustine .how-abroad').is_visible())
    ok('#acum: mesajul de încheiere, cu link la Transparență',
       'Campania pentru Alex s-a încheiat' in p.locator('#acum h2').inner_text() and p.locator('#acum .feat-text a[href$="transparenta"]').count() == 1)
    btn = p.locator('header .nav-donate')
    ok('butonul din antet: „Implică-te”, spre „Cum poți ajuta”', btn.inner_text().strip() == 'Implică-te' and btn.get_attribute('href').endswith('#sustine'))
    p.goto(BAZA + '/donatii'); p.wait_for_url('**/#acum'); gata(p)
    ok('adresa veche /donatii: mesajul și cele două opțiuni, nu 404', p.locator('#acum h2').is_visible() and p.locator('#sustine .way').count() == 2, p.url)
    for l, cuv in (('en', 'Romanian income tax'), ('de', 'rumänische Einkommensteuer')):
        p.goto(f'{BAZA}/{l}/'); gata(p)
        ok(f'{l.upper()}: o frază pentru cei din străinătate', cuv in p.locator('#sustine .how-abroad').inner_text() and p.locator('#sustine .how-abroad').is_visible())
    p.goto(BAZA + '/povestea-lui-alex?lang=ro'); gata(p)
    ok('povestea: caseta nu mai cheamă la donații, nici butonul plutitor',
       p.locator('.cta-box').count() == 1 and 'Donează' not in p.locator('body').inner_text() and p.locator('.float-donate').count() == 0)
    ok('fără erori JS (pauza donațiilor)', not erori, '; '.join(erori))
    ctx.close()


@test
def contract_177(b):
    """Contractul prin Formularul 177: clauzele lui, fără cele de transfer; contractul de transfer rămâne neschimbat"""
    import pypdf
    ctx, p, erori, externe = pagina_noua(b, accept_downloads=True)
    p.goto(BAZA + '/sponsorizare-firme?lang=ro'); gata(p)
    texte = {}
    for varianta in ('f177', 'transfer'):
        p.check(f'input[name="co-varianta"][value="{varianta}"]')
        for k, v in date_test.items():
            el = p.locator(f'[name="{k}"]')
            if el.count() and el.first.is_visible():
                el.first.fill(v)
        if varianta == 'f177':
            ok('177: data plății și pasul cu transferul sunt ascunse', not p.is_visible('[name="data_plata"]') and not p.is_visible('[data-i18n="cf.s4AT"]') and p.is_visible('[data-i18n="cf.s4BT"]'))
            p.click('#gen-contract')
            ok('177: fără anul fiscal, contractul nu se generează', p.get_attribute('[name="an_fiscal"]', 'aria-invalid') == 'true')
            p.fill('[name="an_fiscal"]', '2026')
        else:
            ok('transfer: anul fiscal și pașii 177 sunt ascunși', not p.is_visible('[name="an_fiscal"]') and not p.is_visible('[data-i18n="cf.s4BT"]') and p.is_visible('[data-i18n="cf.s4AT"]'))
        with p.expect_download(timeout=30000) as dl:
            p.click('#gen-contract')
        texte[varianta] = ' '.join(' '.join(pg.extract_text() or '' for pg in pypdf.PdfReader(dl.value.path()).pages).split())
    a, t = texte['f177'], texte['transfer']
    ok('177: PDF-ul are anul fiscal, Formularul 177, plata condiționată la 4.1 și modelul lui', all(x in a for x in ('anul fiscal 2026', 'Formularului 177', 'depinde de depunerea Formularului 177', 'F177')), a[:200])
    ok('177: PDF-ul nu cere plata din contul firmei', 'ordin de plată' not in a and 'se obligă să vireze' not in a and '4.8.' not in a)
    ok('transfer: PDF-ul nu are clauze 177', '177' not in t and '4.8.' not in t and 'ordin de plată' in t and 'se obligă să vireze' in t)
    ok('fără erori JS și fără cereri externe (contract 177)', not erori and not externe, '; '.join(erori + externe))
    ctx.close()


@test
def contract_gresit(b):
    """Contract: IBAN-ul și CUI-ul greșite (cifre de control) nu generează contractul"""
    ctx, p, erori, externe = pagina_noua(b, accept_downloads=True)
    p.goto(BAZA + '/sponsorizare-firme?lang=ro'); gata(p)
    radio = p.locator('input[name="co-varianta"]').first
    if radio.count():
        radio.check(force=True)
    for k, v in date_test.items():
        el = p.locator(f'[name="{k}"]')
        if el.count():
            el.first.fill(v)
    descarcari = []
    p.on('download', lambda d: descarcari.append(d))
    for camp, gresit, corect in (('iban', 'RO48AAAA1B31007593840000', date_test['iban']), ('cui', 'RO18547291', date_test['cui'])):
        p.fill(f'[name="{camp}"]', gresit)
        p.click('#gen-contract'); p.wait_for_timeout(400)
        msg = p.eval_on_selector(f'[name="{camp}"]', 'el => el.validationMessage')
        ok(f'contract: {camp.upper()} cu cifra de control greșită e respins', not descarcari and 'control' in msg, msg)
        p.fill(f'[name="{camp}"]', corect)
    ok('fără erori JS (validare contract)', not erori, '; '.join(erori))
    ctx.close()


@test
def navigare(b):
    """Navigare: Formularul 230 și Cere sprijin din prima pagină; limba aleasă se păstrează"""
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); gata(p)
    p.click('a[data-track="click_230"]'); gata(p)
    ok('prima pagină → Formularul 230', '/redirectioneaza-3-5' in p.url and p.locator('h1').count() == 1, p.url)
    p.goto(BAZA + '/?lang=ro'); gata(p)
    p.locator('a[data-i18n="helpcta.button"]').first.click(); gata(p)
    ok('prima pagină → Cere sprijin', '/cere-sprijin' in p.url, p.url)
    p.goto(BAZA + '/'); gata(p)
    alege_limba(p, 'en'); gata(p)
    p.locator('header a[href*="transparenta"]').first.click(); gata(p)
    ok('limba aleasă (EN) se păstrează la navigare', p.evaluate('document.documentElement.lang') == 'en', p.url)
    alege_limba(p, 'ro'); gata(p)
    ok('fără erori JS (navigare)', not erori, '; '.join(erori))
    ctx.close()


@test
def limbi_in_antet(b):
    """Selectorul de limbă: pe telefon și tabletă buton cu codul limbii și listă, pe ecran lat RO, EN, DE; fără steaguri; tastatură, Escape, pagina curentă"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 740})
    rele = []
    for l in ('ro', 'en', 'de'):
        for w in (320, 340, 341, 360, 374, 375, 390, 399, 400, 412, 430, 480, 481, 560, 561, 700, 701, 768, 1220):
            p.set_viewport_size({'width': w, 'height': 740}); p.goto(f'{BAZA}/?lang={l}'); gata(p)
            p.click('.lang-btn')
            r = p.evaluate("""() => { const e = (s) => document.querySelector('header ' + s), c = (s) => e(s).getBoundingClientRect(), W = e('.wrap'), cs = getComputedStyle(W), m = c('.lang-lista');
                const rand = ['.brand', '.nav-donate', '.lang-btn', '.menu-toggle'].map(c).filter((x) => x.width), margine = W.getBoundingClientRect().right - parseFloat(cs.paddingRight);
                const nume = document.createRange(); nume.selectNodeContents(e('.brand span'));
                const gresit = [];
                rand.forEach((x, i) => { if (i && (x.left < rand[i - 1].right + 3 || Math.abs((x.top + x.bottom) - (rand[1].top + rand[1].bottom)) > 4)) gresit.push('rândul ' + i); if (i && (x.width < 44 || x.height < 43.5)) gresit.push('sub 44 px ' + i); });
                if (rand.at(-1).right > margine + 1) gresit.push('iese din antet');
                if (nume.getBoundingClientRect().right > rand[1].left) gresit.push('numele sub buton');
                if ((innerWidth <= 760) !== (rand.length === 3)) gresit.push('Donează în antet');
                if (c('.brand img').height < 42) gresit.push('logo mic');
                if (m.left < 0 || m.right > innerWidth || m.bottom > innerHeight) gresit.push('lista iese din ecran');
                if ([...document.querySelectorAll('.lang-lista button')].some((b) => b.getBoundingClientRect().height < 44)) gresit.push('opțiune sub 44 px');
                if ([...document.querySelectorAll('header .flag, .lang-glob')].length) gresit.push('steag sau glob');
                if (document.documentElement.scrollWidth > innerWidth) gresit.push('derulare laterală');
                return gresit; }""")
            if r: rele.append(f'{l} {w}: {r}')
    ok('selectorul de limbă: un singur rând, 44 px, fără suprapuneri, de la 320 la 1220 px (RO/EN/DE)', not rele, '; '.join(rele))
    p.set_viewport_size({'width': 390, 'height': 740}); p.goto(BAZA + '/?lang=ro'); gata(p)
    ok('selectorul închis: codul limbii și nume pentru cititoarele de ecran', p.locator('.lang-btn').inner_text().strip() == 'RO'
       and p.get_attribute('.lang-btn', 'aria-label') == 'Limba: RO, Română' and not p.locator('.lang-lista').is_visible())
    p.focus('.lang-btn'); p.keyboard.press('Enter')
    ok('selectorul deschis: limbile în denumirea lor, cea activă bifată', p.locator('.lang-lista button:visible').all_inner_texts() == ['RO · Română', 'EN · English', 'DE · Deutsch']
       and p.locator('.lang-lista [aria-current]').inner_text() == 'RO · Română' and p.locator('.lang-bifa').evaluate_all("(b) => b.filter((x) => getComputedStyle(x).visibility === 'visible').length") == 1
       and p.get_attribute('.lang-btn', 'aria-expanded') == 'true')
    p.keyboard.press('ArrowDown'); p.keyboard.press('ArrowDown'); pe = p.evaluate('document.activeElement.dataset.lang')
    p.keyboard.press('Escape'); inchis = not p.locator('.lang-lista').is_visible() and p.evaluate("document.activeElement.className") == 'lang-btn'
    p.click('.lang-btn')
    # Click pe spațiul liber din colțul principal, nu pe o coordonată fixă care poate nimeri un link/card.
    p.locator('main').click(position={'x': 1, 'y': 1})
    ok('selectorul: săgeți, Escape (focusul revine pe buton), închidere la apăsare în afară', pe == 'en' and inchis and not p.locator('.lang-lista').is_visible())
    p.goto(BAZA + '/disclaimer?lang=ro'); gata(p); alege_limba(p, 'de'); p.wait_for_selector('html[lang="de"]', state='attached')
    ok('după alegere: aceeași pagină, lista închisă, codul nou', '/disclaimer' in p.url and p.locator('.lang-btn').inner_text().strip() == 'DE' and not p.locator('.lang-lista').is_visible(), p.url)
    p.goto(BAZA + '/en/transparenta'); gata(p); alege_limba(p, 'de'); p.wait_for_url('**/de/transparenta')
    ok('EN → DE: rămâne pe aceeași pagină', p.url.endswith('/de/transparenta'), p.url)
    p.set_viewport_size({'width': 1280, 'height': 740}); p.goto(BAZA + '/?lang=ro'); gata(p)
    d = p.evaluate("""() => ({ b: [...document.querySelectorAll('.lang-lista button')].map((x) => x.textContent), a: getComputedStyle(document.querySelector('.lang-lista [aria-current]')).backgroundColor,
        l: [...document.querySelectorAll('.lang-lista button')].map((x) => Math.round(x.getBoundingClientRect().width)), don: document.querySelector('header .nav-donate').offsetWidth > 0, m: document.querySelector('.nav-donate-meniu').offsetWidth })""")
    ok('ecran lat: RO, EN, DE direct în antet, limba activă pe albastru, „Implică-te” la locul lui', not p.locator('.lang-btn').is_visible() and d['b'] == ['RO · Română', 'EN · English', 'DE · Deutsch']
       and d['a'] == 'rgb(21, 69, 111)' and max(d['l']) < 60 and d['don'] and d['m'] == 0 and not erori, str(d) + str(erori))
    ctx.close()


@test
def implica_te_pe_telefon(b):
    """Pe telefon: „Implică-te” e în meniu pe orice pagină, nu în antet; fără bandă fixă jos"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 740})
    rele = []
    for u in ('/', '/de/', '/articole/cancerul-in-lume', '/en/articole/cancerul-in-lume', '/de/articole/', '/acc', '/de/transparenta'):
        p.goto(BAZA + u); gata(p)
        if p.locator('.donate-bara, .mobile-donate').count(): rele.append(u + ': banda de jos există încă')
        if p.locator('header .nav-donate').is_visible(): rele.append(u + ': butonul e în antet')
        p.click('.menu-toggle')
        m = p.locator('.nav-donate-meniu')
        if not m.is_visible() or not m.get_attribute('href').endswith('#sustine') or m.bounding_box()['height'] < 44: rele.append(u + ': lipsește din meniu')
        if not p.locator('.main-nav a[data-i18n="nav.newsletter"]').is_visible(): rele.append(u + ': lipsește Newsletter din meniu')
    ok('telefon: „Implică-te” și „Newsletter” în meniu peste tot, fără bandă jos', not rele and not erori, '; '.join(rele + erori))
    p.goto(BAZA + '/de/articole/cancerul-in-lume'); gata(p)
    p.click('.menu-toggle'); p.click('.nav-donate-meniu'); p.wait_for_url('**/de/#sustine'); gata(p)
    ok('articol în germană → „Mitmachen”: opțiunile, în germană', p.locator('#sustine').is_visible() and p.evaluate('document.documentElement.lang') == 'de', p.url)
    ctx.close()


@test
def tabele_intregi(b):
    """360 px: tabelele se văd întregi, în toate limbile"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 360, 'height': 740})
    taiate = []
    for pref in ('', 'en/', 'de/'):
        for pag in ('transparenta', 'povestea-lui-alex', 'acc'):
            p.goto(f'{BAZA}/{pref}{pag}'); gata(p); p.wait_for_timeout(500)
            p.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            taiate += [f'{pref}{pag}: {x}' for x in p.evaluate("[...document.querySelectorAll('.table-wrap')].filter(w => w.offsetParent && w.scrollWidth > w.clientWidth + 1).map(w => w.scrollWidth + '/' + w.clientWidth)")]
    ctx.close()
    ok('360 px: niciun tabel nu e tăiat și nu cere derulare laterală (RO/EN/DE)', not taiate, '; '.join(taiate[:5]))


@test(('ro',), ('en',), ('de',))
def meniu_pacienti(b, l):
    """„Pentru pacienți”: toate cele trei pagini se văd în listă, pe calculator și pe telefon"""
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800})
    p.goto(f'{BAZA}/?lang={l}'); gata(p)
    ok(f'{l}: lista e închisă la început', not p.locator('#nav-pacienti').is_visible())
    p.click('.nav-grup-btn')
    ok(f'{l}: un clic arată cele trei pagini, fiecare cu descriere', p.locator('#nav-pacienti a:visible').count() == 3 and all(x.inner_text() for x in p.locator('#nav-pacienti span').all()))
    p.keyboard.press('Escape')
    ok(f'{l}: Escape închide lista', not p.locator('#nav-pacienti').is_visible())
    p.click('.nav-grup-btn'); p.click('#nav-pacienti a[href$="resurse"]'); gata(p)
    ok(f'{l}: ajunge la Resurse în două clicuri, iar pagina e marcată în meniu', 'resurse' in p.url and p.locator('.nav-grup.activ a[aria-current=page]').get_attribute('data-i18n-link') == 'resurse')
    p.set_viewport_size({'width': 390, 'height': 800}); p.click('.menu-toggle')
    ok(f'{l}: pe telefon, cele trei pagini apar direct în meniu', p.locator('#nav-pacienti a:visible').count() == 3)
    ok(f'{l}: meniu fără erori', not erori, str(erori))


@test
def structura(b):
    """Structura din dec. 2026 (Newsletter în meniu din 1 ian. 2027): meniu cu 5 intrări, drumul pacientului, subsol, pagina 404"""
    for limba, asteptat in (('ro', ['Pentru pacienți', 'Despre noi', 'Transparență', 'Articole', 'Newsletter']),
                            ('en', ['For patients', 'About us', 'Transparency', 'Articles', 'Newsletter']),
                            ('de', ['Für Patienten', 'Über uns', 'Transparenz', 'Artikel', 'Newsletter'])):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800})
        p.goto(f'{BAZA}/?lang={limba}'); gata(p)
        m = [x.inner_text() for x in p.locator('.main-nav > a, .nav-grup-btn').all() if x.is_visible()]
        ok(f'{limba.upper()}: meniul are intrările stabilite', m == asteptat, str(m))
        ok(f'{limba.upper()}: butonul pentru pacienți e sus pe prima pagină și duce la Cere sprijin',
           p.locator('.hero a.btn[href$="cere-sprijin"]').is_visible())
        for pag in ('acc', 'resurse'):
            p.goto(f'{BAZA}/{pag}?lang={limba}'); gata(p)
            ok(f'{limba.upper()}: /{pag} se încheie cu drumul către Cere sprijin',
               p.locator('#ai-nevoie-de-sprijin a.btn[href$="cere-sprijin"]').is_visible() and p.locator('.subnav a').count() == 3)
        legale = p.locator('footer .foot-legal a')
        ok(f'{limba.upper()}: subsolul are confidențialitate, termeni, feedback, FAQ și newsletter',
           legale.count() == 3 and p.locator('footer a[data-i18n="faq.title"]').is_visible() and p.locator('footer [data-newsletter]').is_visible())
        ctx.close()
    for cale, cheie in (('/adresa-care-nu-exista', 'Pagina nu există'), ('/articole/adresa-veche', 'Pagina nu există'),
                        ('/en/adresa-care-nu-exista', 'Page not found'), ('/de/adresa-care-nu-exista', 'Seite nicht gefunden')):
        ctx, p, erori, _ = pagina_noua(b, locale='ro-RO')
        r = p.goto(BAZA + cale); gata(p)
        linkuri = p.evaluate("[...document.querySelectorAll('main a')].filter(a => a.offsetParent).map(a => a.href)")
        coduri = [p.request.get(u.split('#')[0]).status for u in linkuri]
        ok(f'404 la {cale}: mesajul potrivit, stilurile încărcate, linkuri bune',
           r.status == 404 and p.locator('main h1').inner_text() == cheie and not erori and coduri and set(coduri) == {200}
           and p.evaluate("getComputedStyle(document.querySelector('.nf-list')).display") == 'grid', f'{r.status} {coduri} {erori}')
        ctx.close()


@test
def poveste(b):
    """Finisarea din dec. 2026: povestea pe capitole, costurile separate, un singur nume pentru banii rămași"""
    for limba, short, tag in (('ro', 'Pe scurt', ['Cheltuieli inițiale', 'Cheltuieli recurente']), ('en', 'In short', ['Initial costs', 'Recurring costs']),
                              ('de', 'Kurz gesagt', ['Anfangskosten', 'Wiederkehrende Kosten'])):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 844})
        p.goto(f'{BAZA}/povestea-lui-alex?lang={limba}'); gata(p)
        cap = p.locator('.tl-cap')
        ok(f'{limba.upper()} povestea: rezumat, 4 capitole (ultimul deschis), 20 de etape',
           p.locator('.pe-scurt h2').inner_text() == short and cap.count() == 4 and p.locator('.tl-cap[open]').count() == 1
           and cap.nth(3).get_attribute('open') is not None and p.locator('.tl-item').count() == 20)
        ok(f'{limba.upper()} povestea: costurile în două grupe, inițiale și recurente', p.locator('.cost-g h3').all_inner_texts() == tag, str(p.locator('.cost-g h3').all_inner_texts()))
        ok(f'{limba.upper()} povestea: câte 4 costuri și un total în grupă, frecvența la fiecare cost recurent, fără tabel, cu cele două note în aceeași secțiune',
           [p.locator('.cost-g').nth(k).locator('li').count() for k in (0, 1)] == [5, 5] and p.locator('.cost-tot').count() == 2 and p.locator('.cost-g').nth(1).locator('small').count() == 4 and p.locator('.prose table').count() == 0 and p.locator('.prose > .cost-grupe + ul > li').count() == 2)
        ok(f'{limba.upper()} povestea: depozitul e separat de totalul cheltuielilor', '11' in p.locator('.cost-tot').first.inner_text() and '100' not in p.locator('.cost-tot').first.inner_text() and '100' in p.locator('.cost-dep').inner_text())
        cap.nth(0).locator('> summary').click(); cap.nth(0).locator('.tl-item').nth(3).locator('summary').click()
        ok(f'{limba.upper()} povestea: un capitol și o etapă se deschid', cap.nth(0).locator('.tl-more').first.is_hidden() and cap.nth(0).locator('.tl-item').nth(3).locator('.tl-more').is_visible())
        t = p.locator('#proiect').text_content()
        ok(f'{limba.upper()} povestea: fără ziua primei doze și fără cine a recomandat tratamentul (decizia lui Alex, 25.12.2026)',
           not any(x in t for x in ('6 noiembrie', 'November 6', '6. November', 'medicul de la Boston', 'doctor in Boston', 'Arzt in Boston')) and not erori, str(erori))
        p.goto(f'{BAZA}/transparenta?lang={limba}'); gata(p)
        av = p.locator('.trk .av > span').inner_text()
        ok(f'{limba.upper()} transparența: același nume pentru banii rămași, cu împărțirea bancă și Stripe',
           av in p.locator('#tr-w-list').inner_text() and 'Stripe' in p.locator('#tr-k-split').inner_text() and '{' not in p.locator('main').inner_text(), av)
        ctx.close()


@test
def fara_admin(b):
    """Panoul de administrare a fost scos (cerut de Alex, 25.12.2026)"""
    ctx, p, erori, _ = pagina_noua(b)
    ok('/admin/ nu mai există', p.request.get(BAZA + '/admin/index.html').status == 404 and p.request.get(BAZA + '/admin/config.yml').status == 404)
    ctx.close()


@test
def reparatii(b):
    """Reparațiile tehnice din 25.12.2026: formular230.ro doar la clic, focus vizibil, fonturi mici pentru ă, ș, ț"""
    for limba in ('ro', 'en', 'de'):
        ctx, p, erori, ext = pagina_noua(b, viewport={'width': 390, 'height': 844})
        p.goto(f'{BAZA}/redirectioneaza-3-5?lang={limba}'); gata(p); p.wait_for_timeout(300)
        inainte = [u for u in ext if 'formular230' in u]
        p.click('.f230ro-lansare'); p.wait_for_timeout(500)
        ok(f'{limba.upper()} 3,5%: formular230.ro e contactat doar la clic, iar eșecul se spune', not inainte and any('formular230' in u for u in ext)
           and 'contact@brateprietene.ro' in p.locator('#f230-stare').inner_text(), str(inainte))
        ctx.close()
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
    fonturi = []
    p.on('request', lambda r: fonturi.append(r.url) if r.resource_type == 'font' else None)
    for pag in ('', 'transparenta', 'povestea-lui-alex'):
        p.goto(f'{BAZA}/{pag}?lang=ro'); gata(p)
        if not pag:
            p.wait_for_selector('.nl-invite', timeout=8000)  # invitația la newsletter nu are voie să acopere focusul
        ascunse = []
        for tasta in ('Tab', 'Shift+Tab'):
            for _i in range(60):
                p.keyboard.press(tasta); p.wait_for_timeout(10)
                x = p.evaluate('''() => { const e = document.activeElement; if (!e || e === document.body) return '';
                  const r = e.getBoundingClientRect(); let v = 0;
                  for (let i = 1; i < 6; i++) for (let j = 1; j < 4; j++) { const t = document.elementFromPoint(r.left + r.width * i / 6, r.top + r.height * j / 4); if (t && (e.contains(t) || t.contains(e))) v++; }
                  return v ? '' : (e.textContent.trim() || e.className).slice(0, 30); }''')
                if x:
                    ascunse.append(x)
        ok(f'/{pag}: elementul focalizat nu e ascuns, înainte și înapoi cu Tab', not ascunse, str(ascunse[:4]))
    ok('fonturile mari latin-ext nu se descarcă pentru română', any('-ro-' in u for u in fonturi) and not any('latin-ext' in u for u in fonturi), str([u.split('/')[-1] for u in fonturi if 'ext' in u][:3]))
    ctx.close()
    b.close()


@test((320, 375), (390,), (768, 1024))
def latimi(b, *latimi):
    """Fără depășire orizontală pe paginile principale"""
    depasiri = []
    for lat in latimi:
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': lat, 'height': 800})
        for pag in ('', 'povestea-lui-alex', 'transparenta', 'cere-sprijin', 'acc', 'sponsorizare-firme', 'redirectioneaza-3-5', 'faq'):
            p.goto(f'{BAZA}/{pag}?lang=ro'); gata(p)
            w = p.evaluate('document.documentElement.scrollWidth')
            if w > lat + 1:
                depasiri.append(f'{lat}px /{pag}: {w}px')
        ctx.close()
    ok(f'{latimi} px: nicio pagină principală nu iese lateral din ecran', not depasiri, '; '.join(depasiri[:5]))


# ---------- rularea ----------
_pw = _b = None


def _porneste():
    global _pw, _b
    _pw = _pw or sync_playwright().start()
    # fără memoria partajată /dev/shm (mică pe servere): altfel browserul se poate închide singur când rulează mai multe deodată
    _b = _pw.chromium.launch(args=['--disable-dev-shm-usage'], **lansare())


def _ruleaza(nume):
    f, v = TESTE[nume]
    for incercare in (1, 2):  # o eroare de sincronizare se mai încearcă o dată; o verificare picată, nu
        rezultate.clear()
        if not _b.is_connected():
            _porneste()
        t = time.time()
        try:
            f(_b, *v)
        except Exception as e:  # noqa: BLE001
            rezultate.append((f'{nume}: s-a oprit', False, f'{type(e).__name__}: {e}\n' + ''.join(traceback.format_tb(e.__traceback__)[-2:])))
        if _b.is_connected():
            for c in list(_b.contexts):
                c.close()
        if all(r[1] or 's-a oprit' not in r[0] for r in rezultate):
            break
    return nume, list(rezultate), time.time() - t


def _server():
    try:
        urllib.request.urlopen(BAZA + '/', timeout=2)
    except OSError:
        if not BAZA.endswith(':8767'):
            sys.exit(f'Nimic nu răspunde la {BAZA}')
        s = subprocess.Popen([sys.executable, os.path.join(RAD, 'tools', 'server.py'), '8767'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
        return s


def main():
    if '--lista' in ARG:
        print('\n'.join(f'{n:28}{(f.__doc__ or "").strip()}' for n, (f, _v) in TESTE.items()))
        return 0
    val = lambda k, d: ARG[ARG.index(k) + 1] if k in ARG else d
    doar = [x for x in val('--doar', '').split(',') if x]
    alese = [n for n in TESTE if not doar or n.split('[')[0] in doar]
    if doar and {n.split('[')[0] for n in alese} != set(doar):
        sys.exit('Test necunoscut. Numele: --lista')
    try:
        durate = json.load(open(DURATE))
    except (OSError, ValueError):
        durate = {}
    alese.sort(key=lambda n: -durate.get(n, 99))
    n = min(int(val('--lucratori', max(4, 2 * (os.cpu_count() or 2)))), len(alese))
    srv, t0, toate = _server(), time.time(), []
    try:
        with ProcessPoolExecutor(n, initializer=_porneste) as ex:
            for f in as_completed([ex.submit(_ruleaza, x) for x in alese]):
                nume, rez, d = f.result()
                durate[nume] = round(d, 1)
                toate += rez
                pic = [r for r in rez if not r[1]]
                print(f"{'EȘEC' if pic else 'OK  '} {nume} ({len(rez)} verificări, {d:.1f} s)" + ''.join(f'\n     EȘEC {a}' + (f' — {c}' if c else '') for a, _x, c in pic), flush=True)
    finally:
        if srv:
            srv.terminate()
    try:
        json.dump(durate, open(DURATE, 'w'))
    except OSError:
        pass
    trec = sum(1 for r in toate if r[1])
    print(f'\n{trec}/{len(toate)} teste trecute, în {time.time() - t0:.0f} s')
    return 0 if trec == len(toate) and toate else 1


if __name__ == '__main__':
    sys.exit(main())
