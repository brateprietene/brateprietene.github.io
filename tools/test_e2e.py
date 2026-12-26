#!/usr/bin/env python3
"""Teste minime în browser (Playwright, Chromium), pe site-ul servit local.

    python3 tools/server.py 8767 &      # în alt terminal
    python3 tools/test_e2e.py [http://localhost:8767]

Verifică: schimbarea limbii (titlu, <html lang>), copierea IBAN, linkurile Stripe,
generarea locală a contractului de sponsorizare (fără niciun request extern),
tabelele la 360 px (fără depășire orizontală a paginii) și fără erori JS.
Nu trimite nimic în afara calculatorului: requesturile către alte domenii sunt blocate.
"""
import json
import os, sys
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

BAZA = (sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8767').rstrip('/')
GAZDA = urlparse(BAZA).netloc
rezultate = []


def ok(nume, cond, detaliu=''):
    rezultate.append((nume, bool(cond), detaliu))
    print(('OK   ' if cond else 'EȘEC ') + nume + (f' — {detaliu}' if detaliu and not cond else ''))


def pagina_noua(browser, **kw):
    ctx = browser.new_context(**kw)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=BAZA)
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


with sync_playwright() as pw:
    b = pw.chromium.launch()

    # 1. Limba: titlul și <html lang> se schimbă; în română rămâne titlul static (SEO)
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    titlu_ro = p.title()
    ok('RO: titlul paginii principale păstrează cuvintele-cheie', '|' in titlu_ro or '–' in titlu_ro, titlu_ro)
    for limba in ('en', 'de'):
        p.goto(f'{BAZA}/?lang={limba}'); p.wait_for_load_state('networkidle')
        ok(f'{limba.upper()}: <html lang> = {limba}', p.evaluate('document.documentElement.lang') == limba)
        ok(f'{limba.upper()}: titlul e tradus', p.title() != titlu_ro, p.title())
    for pag in ('acc', 'cere-sprijin', 'confidentialitate', 'disclaimer', 'feedback', 'transparenta'):
        p.goto(f'{BAZA}/{pag}?lang=en'); p.wait_for_load_state('networkidle')
        t = p.title()
        ok(f'EN /{pag}: titlul e în engleză', 'Association' in t and 'Asociația' not in t, t)
    ok('fără erori JS (limbă)', not erori, '; '.join(erori))
    ctx.close()

    # 2. Copiere IBAN
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    p.evaluate("window._ev = []; if (window.UI) window.UI.track = (n) => { window._ev.push(n); }; 0")
    p.click('details.bank-details > summary')
    btn = p.locator('button.copy[data-copy^="RO"]').first
    iban = btn.get_attribute('data-copy')
    btn.scroll_into_view_if_needed(); btn.click()
    ok('copiază IBAN în clipboard', p.evaluate('navigator.clipboard.readText()') == iban)
    ev = p.evaluate('window._ev')
    p.wait_for_timeout(120)
    ok('copierea e anunțată cititoarelor de ecran', p.locator('#copy-status[role=status]').inner_text().strip() != '')
    ok('eveniment de copiere IBAN (doar dacă există un instrument de analiză)', ev[:1] == ['copy_iban_ron'], str(ev))

    # 3. Linkurile Stripe
    hrefs = p.eval_on_selector_all('a[data-track="click_stripe"]', 'a => a.map(x => x.href)')
    ok('3 linkuri Stripe (RON/EUR/USD) spre donate.stripe.com',
       len(hrefs) >= 3 and all(h.startswith('https://donate.stripe.com/') for h in hrefs), str(hrefs))
    ok('fără erori JS (donații)', not erori, '; '.join(erori))
    ctx.close()

    # 4. Contractul se generează local, fără request extern
    ctx, p, erori, externe = pagina_noua(b, accept_downloads=True)
    p.goto(BAZA + '/sponsorizare-firme?lang=ro'); p.wait_for_load_state('networkidle')
    radio = p.locator('input[name="co-varianta"]').first
    if radio.count():
        radio.check(force=True)
    date_test = {'firma': 'Firma Test SRL', 'sediu': 'Str. Ștefan cel Mare 1, Târgu Mureș, Mureș', 'regcom': 'J12/1234/2020',
                 'cui': 'RO18547290', 'iban': 'RO49AAAA1B31007593840000', 'banca': 'Banca Test',
                 'reprezentant': 'Ion Test', 'calitate': 'Administrator', 'suma': '100',
                 'contact': 'Ion Test', 'email': 'test@example.com'}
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
        model = _re.search(r"MODEL = '([^']+)'", open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'contract.js')).read()).group(1)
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

    # 5. Tabele la 360 px: pagina nu depășește lățimea ecranului, tabelele derulabile au focus
    for pag in ('povestea-lui-alex', 'acc', 'transparenta', 'confidentialitate'):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 360, 'height': 780})
        p.goto(f'{BAZA}/{pag}?lang=ro'); p.wait_for_load_state('networkidle')
        lat = p.evaluate('document.documentElement.scrollWidth')
        ok(f'360 px /{pag}: fără depășire orizontală', lat <= 361, f'{lat}px')
        fara_focus = p.evaluate("[...document.querySelectorAll('.table-wrap')].filter(w => w.scrollWidth > w.clientWidth && w.tabIndex < 0).length")
        ok(f'360 px /{pag}: tabelele derulabile se pot accesa cu tastatura', fara_focus == 0, str(fara_focus))
        if pag == 'confidentialitate':
            maxw = p.evaluate("Math.max(0, ...[...document.querySelectorAll('.prose table')].map(t => t.scrollWidth))")
            ok('360 px /confidentialitate: tabelele încap rezonabil (< 900px)', maxw < 900, f'{maxw}px')
        ok(f'fără erori JS (/{pag})', not erori, '; '.join(erori))
        ctx.close()
    # 6. Toate paginile (RO și EN): fără erori JS și fără resurse blocate de CSP; analiza nu se încarcă implicit
    import pathlib
    rad = pathlib.Path(__file__).resolve().parent.parent
    pag = [f.stem for f in sorted(rad.glob('*.html')) if f.stem not in ('google40f2770ab8196059', 'donatii', 'newsletter')]
    pag += ['articole/' + f.stem for f in sorted((rad / 'articole').glob('*.html')) if f.stem != 'index'] + ['articole/']
    ctx, p, erori, externe = pagina_noua(b)
    for x in pag:
        for limba in ('ro', 'en'):
            p.goto(f'{BAZA}/{"" if x == "index" else x}?lang={limba}'); p.wait_for_load_state('networkidle')
    ok(f'{len(pag)} pagini × 2 limbi: fără erori JS și fără blocări CSP', not erori, '; '.join(erori[:5]))
    externe = [u for u in externe if not u.startswith(('https://formular230.ro/', 'https://d568a95a.sibforms.com/'))]  # widgetul 230 și formularul de newsletter Brevo, încărcate intenționat
    ok('nicio cerere externă la încărcarea paginilor (analiza e inactivă)', not externe, '; '.join(externe[:3]))

    # 7. hreflang și canonical per limbă
    p.goto(BAZA + '/acc?lang=en'); p.wait_for_load_state('networkidle')
    can = p.evaluate("document.querySelector('link[rel=canonical]').href")
    ok('EN /acc?lang=en: canonical spre versiunea statică /en/acc', can.endswith('/en/acc'), can)
    p.goto(BAZA + '/acc?lang=ro'); p.wait_for_load_state('networkidle')
    can = p.evaluate("document.querySelector('link[rel=canonical]').href")
    ok('RO /acc: canonical fără parametru', can == 'https://brateprietene.ro/acc', can)
    hl = p.evaluate("[...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => l.hreflang).join(',')")
    ok('RO /acc: hreflang ro,en,de,x-default', hl == 'ro,en,de,x-default', hl)

    # 7b. Articolele (doar în română) păstrează descrierea lor și în EN; /proiect fără ?p= are H1 și titlu tradus
    p.goto(BAZA + '/articole/cancerul-in-romania?lang=en'); p.wait_for_load_state('networkidle')
    d = p.evaluate("document.querySelector('meta[name=description]').content")
    ok('EN articol: descrierea articolului, nu cea generală', 'No one should fight' not in d and len(d) > 40, d[:60])
    p.goto(BAZA + '/proiect?lang=de'); p.wait_for_load_state('networkidle')
    ok('DE /proiect fără proiect: H1 și titlu în germană', p.locator('#proiect h1').inner_text() == 'Projekt nicht gefunden'
       and p.title().startswith('Projekt nicht gefunden'), p.title())

    # 7b2. Cardul de pe prima pagină e deja în HTML: JavaScript nu îl redesenează când e identic (altfel poza apare de două ori)
    ctx2, p2, _, _ = pagina_noua(b)
    p2.add_init_script("document.addEventListener('DOMContentLoaded', () => { window.__poza = document.querySelector('#proiect-curent .feat-img'); })")
    for u in ['/?lang=ro', '/?lang=en', '/?lang=de'] + [f'/{l}/' for l in ('en', 'de') if os.path.exists(f'{l}/index.html')]:
        p2.goto(BAZA + u); p2.wait_for_load_state('networkidle')
        ok(f'{u}: poza de pe prima pagină nu e redesenată', p2.evaluate("!!window.__poza && window.__poza === document.querySelector('#proiect-curent .feat-img')"))
    p2.goto(BAZA + '/?lang=en'); p2.wait_for_load_state('networkidle')
    ok('/?lang=en: cardul de pe prima pagină e tradus complet (text, link, descrierea pozei)', p2.evaluate("""() => {
        const c = document.querySelector('#proiect-curent'), l = c.querySelector('.feat-img-link');
        return !/[ăâîșț]/i.test(c.querySelector('h2').textContent + l.getAttribute('aria-label')) && l.getAttribute('href') === c.querySelector('.cta-actions a').getAttribute('href');
    }"""))
    ctx2.close()

    # 7b3. Sponsorizare: erorile apar lângă câmpuri, în limba paginii, legate de câmp; dispar când câmpul e corectat
    ctx2, p2, _, _ = pagina_noua(b)
    for limba, gol in (('ro', 'Completați acest câmp.'), ('en', 'Please fill in this field.'), ('de', 'Bitte füllen Sie dieses Feld aus.')):
        p2.goto(f'{BAZA}/sponsorizare-firme?lang={limba}'); p2.wait_for_load_state('networkidle')
        p2.check('input[name="co-varianta"][value="transfer"]')
        p2.fill('input[name="cui"]', 'RO12345678'); p2.fill('input[name="email"]', 'nume@')
        p2.click('#gen-contract')
        r = p2.evaluate("""() => ['firma', 'cui', 'email', 'suma'].map((n) => { const i = document.querySelector(`[name=${n}]`);
            return [i.getAttribute('aria-invalid'), (document.getElementById(i.getAttribute('aria-describedby')) || {}).textContent || '']; })""")
        ok(f'{limba.upper()} /sponsorizare-firme: erori lângă câmp, în limba paginii', all(x[0] == 'true' and x[1] for x in r) and r[0][1] == gol and r[1][1] != gol and r[2][1] != gol, str(r))
        ok(f'{limba.upper()} /sponsorizare-firme: cursorul merge la primul câmp greșit', p2.evaluate('document.activeElement.name') == 'firma')
        p2.fill('input[name="firma"]', 'Test SRL')
        ok(f'{limba.upper()} /sponsorizare-firme: eroarea dispare după corectare', p2.locator('#err-firma').count() == 0)

    # 7b4. „Sari la conținut” e primul la Tab și duce la conținut
    for u in ('/?lang=ro', '/transparenta?lang=ro', '/articole/cancerul-in-lume?lang=ro'):
        p2.goto(BAZA + u); p2.wait_for_load_state('networkidle'); p2.keyboard.press('Tab')
        intai = p2.evaluate("document.activeElement.className"); p2.keyboard.press('Enter')
        ok(f'{u}: „Sari la conținut” funcționează', intai == 'skip' and p2.evaluate('document.activeElement.id') == 'continut')

    # 7b5. Resurse: două grupuri, în fiecare limbă
    for limba in ('ro', 'en', 'de'):
        p2.goto(f'{BAZA}/resurse?lang={limba}'); p2.wait_for_load_state('networkidle')
        ok(f'{limba.upper()} /resurse: două grupuri, 9 resurse', p2.locator('#linkuri-lista h2').count() == 2 and p2.locator('#linkuri-lista li').count() == 9)

    # 7b6. Pe telefon, textul din Transparență are cel puțin 14 px și pagina nu iese din ecran
    p2.set_viewport_size({'width': 320, 'height': 700}); p2.goto(BAZA + '/transparenta?lang=ro'); p2.wait_for_load_state('networkidle')
    ok('/transparenta la 320 px: text de minimum 14 px, fără depășire', p2.evaluate("""() => document.documentElement.scrollWidth <= 320 &&
        [...document.querySelectorAll('main *')].every((e) => !e.offsetParent || ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || parseFloat(getComputedStyle(e).fontSize) >= 14)"""))
    ctx2.close()

    # 7c. Versiunile statice /en/ și /de/ (generate de tools/limbi.py), dacă există
    if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'en', 'acc.html')):
        erori_l = []
        for u, limba_a, h1 in (('/en/acc', 'en', 'What is adenoid cystic carcinoma'), ('/de/transparenta', 'de', 'Transparenz'), ('/en/', 'en', 'No one should')):
            p.goto(BAZA + u); p.wait_for_load_state('networkidle')
            if p.evaluate('document.documentElement.lang') != limba_a or h1 not in p.locator('h1').first.inner_text():
                erori_l.append(u)
        ok('paginile /en/ și /de/: limba și titlul H1 corecte', not erori_l, ', '.join(erori_l))
        p.goto(BAZA + '/en/acc'); p.wait_for_load_state('networkidle')
        p.click('.lang-switch button[data-lang="ro"]'); p.wait_for_load_state('networkidle')
        ok('comutarea limbii pe /en/acc duce la /acc în română', p.url.rstrip('/').endswith('/acc') and p.evaluate('document.documentElement.lang') == 'ro', p.url)
        p.evaluate("localStorage.setItem('lang','ro')")

    # 7d. Transparență: puntea total → sold, Stripe împărțit, datele separate, nota de pe prima pagină
    p.goto(BAZA + '/transparenta?lang=ro'); p.wait_for_load_state('networkidle')
    ok('Transparență: detaliile sunt pliate la început, cifrele de sus sunt vizibile',
       p.locator('.trd details[open]').count() == 0 and p.locator('.trk li:visible').count() == 4 and p.locator('#rc-log').is_hidden())
    _k = [p.locator(x).inner_text() for x in ('#tr-total', '#tr-k-out', '#tr-k-fee', '#tr-k-av')]
    ok('Transparență: patru cifre, în lei', all(x.endswith(' lei') for x in _k) and len(set(_k)) == 4, str(_k))
    _w = p.locator('#tr-w-list').inner_text()
    ok('Transparență: bara „Unde sunt banii” are trei părți cu procente', p.locator('#tr-w-bar span').count() == 3 and _w.count('%') == 3, _w)
    ok('Transparență: banii altor beneficiari, separat de totalul pentru Alex',
       p.locator('#trp-sp').inner_text() not in p.locator('.trp-p.alex').inner_text() and 'Nu intră în totalul' in p.locator('.trp-p.alti').inner_text())
    ok('Transparență: fiecare cifră de sus are perioada', all('2026' in x or '202' in x for x in p.locator('.trk em').all_inner_texts()) and p.locator('.trk em').count() == 4)
    ok('Transparență: destinația banilor rămași se vede fără clic', p.locator('#bani-ramasi').is_visible() and 'o anunțăm aici' in p.locator('.trk-left').inner_text())
    p.goto(BAZA + '/transparenta?lang=ro#metodologie'); p.wait_for_load_state('networkidle')
    ok('Transparență: un link către o secțiune pliată o deschide', p.locator('#metodologie[open]').count() == 1)
    p.goto(BAZA + '/transparenta?lang=ro'); p.wait_for_load_state('networkidle')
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
       upd.startswith('Situația conturilor la') and 'corectat la' in upd and 'verificat la' in upd, upd)
    p.goto(BAZA + '/transparenta?lang=en'); p.wait_for_load_state('networkidle')
    p.evaluate("document.querySelectorAll('.trd details').forEach(d => d.open = true)")
    ok('Transparency EN: puntea în engleză', 'Total raised for Alex' in p.locator('#tr-bridge').inner_text())
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    nota = p.locator('#trs-note').inner_text()
    ok('Prima pagină: nota despre banii disponibili', 'strâns minus plătit' in nota, nota)
    p.evaluate("localStorage.setItem('lang','ro')")

    # 7e. Footerul fără mențiunea despre instrumentele AI; povestea fără numele și vârstele copiilor (decizia lui Alex, 21.12.2026)
    p.goto(BAZA + '/povestea-lui-alex?lang=ro'); p.wait_for_load_state('networkidle')
    corp = p.locator('body').text_content()  # și textul din secțiunile pliate
    ok('footer fără „verificat de Gemini și ChatGPT”', 'Gemini' not in corp and 'ChatGPT' not in corp)
    ok('povestea fără numele copiilor și fără detaliul despre moștenirea variantei ATR',
       'Andrei' not in corp and 'Bogdan' not in corp and 'germinal' not in corp)

    # 7f. Faza 3: nota cu bani, povestea fără „înseamnă că tratamentul funcționează”, HTML static EN/DE fără română
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    ok('prima pagină: diferența în lei, cu bani (335,50 lei)', '335,50 lei' in p.locator('#trs-note').inner_text(), p.locator('#trs-note').inner_text())
    p.goto(BAZA + '/povestea-lui-alex?lang=ro'); p.wait_for_load_state('networkidle')
    corp = p.locator('body').text_content()  # și textul din secțiunile pliate
    ok('povestea: speranță, fără afirmația că tratamentul funcționează',
       'înseamnă că tratamentul funcționează' not in corp and 'îmi dă speranță' in corp)
    import re as _re2, os as _os2
    rad = _os2.path.dirname(_os2.path.dirname(_os2.path.abspath(__file__)))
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

    # 7g. Auditul final: politica, puntea, ACC fără „lastReviewed”, nota EN cu echivalent, contact pentru presă
    p.goto(BAZA + '/confidentialitate?lang=ro'); p.wait_for_load_state('networkidle')
    pol = p.locator('main').text_content()
    ok('politica: trimiterea unui mesaj nu e considerată consimțământ explicit',
       'nu considerăm trimiterea lui drept consimțământ explicit' in pol and 'consimțământul explicit pe care ni-l dați trimițându-le' not in pol)
    p.goto(BAZA + '/transparenta?lang=ro'); p.wait_for_load_state('networkidle')
    p.evaluate("document.querySelectorAll('.trd details').forEach(d => d.open = true)")
    _pt = p.locator('#tr-bridge').inner_text()
    ok('puntea: doar banii asociației, fără Zelle',
       '454.471,21 − 226.700,00' in _pt and 'Zelle' not in _pt, _pt[-300:])
    for _l, _g in (('ro', 'soția lui Alex'), ('en', 'the wife of Alex'), ('de', 'die Ehefrau von Alex')):
        p.goto(BAZA + ('/transparenta?lang=ro' if _l == 'ro' else f'/{_l}/transparenta')); p.wait_for_load_state('networkidle')
        ok(f'transparența {_l}: nota de guvernanță', _g in p.locator('#guvernanta + ul').inner_text())
    p.goto(BAZA + '/acc?lang=ro'); p.wait_for_load_state('networkidle')
    _ld = p.locator('script[type="application/ld+json"]').first.text_content()
    ok('ACC: date structurate fără „lastReviewed” (pagina nu e revizuită medical)', 'lastReviewed' not in _ld and 'dateModified' in _ld)
    for _l in ('en', 'de'):
        p.goto(BAZA + f'/{_l}/acc'); p.wait_for_load_state('networkidle')
        _d = json.loads(p.locator('script[type="application/ld+json"]').first.text_content())
        ok(f'/{_l}/acc: date structurate în limba paginii', _d['inLanguage'] == _l and _d['url'].endswith(f'/{_l}/acc') and 'Ce este' not in _d['name'] and 'glande' not in json.dumps(_d).lower(), str(_d)[:200])
    p.goto(BAZA + '/de/'); p.wait_for_load_state('networkidle')
    ok('DE: articolele (în română) nu apar', p.locator('.home-art:visible').count() == 0 and p.locator('[data-i18n="nav.articles"]:visible').count() == 0)
    p.goto(BAZA + '/en/'); p.wait_for_load_state('networkidle')
    _tb = p.locator('.trs-table').inner_text()
    ok('EN: articolele apar, cu nota că sunt în română; newsletterul spune și el limba',
       p.locator('.home-art:visible').count() == 1 and 'Romanian only' in p.locator('.home-art .art-lang').inner_text()
       and p.locator('footer [data-i18n="nav.articles"]').is_visible() and 'in Romanian' in p.locator('[data-i18n="nl.text"]').inner_text())
    ok('EN: sumarul pe proiecte (Alex, alți beneficiari, total)', all(x in _tb for x in ('Alex', 'Others', '$91,053', '$8,409', '$45,419', '$45,566')) and '$99,461' in p.locator('#trs-total').inner_text(), _tb)
    ok('EN: nota cu lei și echivalentul în dolari', '335.50 lei (≈ $' in p.locator('#trs-note').inner_text(), p.locator('#trs-note').inner_text())
    p.goto(BAZA + '/despre-noi?lang=ro'); p.wait_for_load_state('networkidle')
    ok('Despre noi: contact pentru presă', 'Pentru presă' in p.locator('main').inner_text())
    p.evaluate("localStorage.setItem('lang','ro')")

    # 7h. Adresa scurtă /newsletter deschide formularul de abonare, în română
    p.goto(BAZA + '/newsletter'); p.wait_for_url('**/?lang=ro#newsletter')
    p.wait_for_selector('dialog[open] .nl-frame')
    ok('/newsletter deschide formularul de abonare, în română',
       p.locator('#nl-dialog-title').inner_text() == 'Abonează-te la newsletter' and p.evaluate('document.documentElement.lang') == 'ro')
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')

    # 7i. Pagina de mulțumire după donație: invitația la newsletter deschide formularul
    p.goto(BAZA + '/multumim?lang=ro'); p.wait_for_load_state('networkidle')
    p.locator('.thanks-card [data-newsletter]').click(); p.wait_for_selector('dialog[open] .nl-frame')
    ok('Mulțumim: butonul de newsletter deschide formularul', p.locator('dialog[open]').count() == 1)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')

    # 7j. Invitația la newsletter: la prima vizită, o singură dată, fără Brevo înainte de clic, niciodată pe paginile sensibile
    ci, pi, _, ext = pagina_noua(b, locale='ro-RO', viewport={'width': 360, 'height': 740})
    pi.goto(BAZA + '/cere-sprijin'); pi.wait_for_timeout(9000)
    ok('invitația la newsletter nu apare pe Cere sprijin', pi.locator('.nl-invite').count() == 0)
    for u in ('/en/', '/de/', '/articole/?lang=en'):
        pi.goto(BAZA + u); pi.wait_for_timeout(4500)
        ok(f'invitația la newsletter nu apare în altă limbă ({u})', pi.locator('.nl-invite').count() == 0)
    pi.goto(BAZA + '/?lang=ro'); pi.wait_for_selector('.nl-invite', timeout=15000)
    ok('invitația apare la prima vizită, fără să încarce Brevo', not any('sibforms' in u for u in ext) and 'Prima dată' in pi.locator('.nl-invite').inner_text())
    pi.locator('.nl-invite-open').click(); pi.wait_for_selector('dialog[open] .nl-frame')
    ok('clic pe invitație deschide formularul și o ascunde', pi.locator('.nl-invite').count() == 0)
    pi.goto(BAZA + '/transparenta'); pi.wait_for_timeout(9500)
    ok('invitația nu mai apare a doua oară', pi.locator('.nl-invite').count() == 0)
    ci.close()

    # 8. Cere sprijin: rezumat, întrebări și canal sigur pentru documente, în toate limbile
    # Deocamdată asociația nu primește documente medicale (decizia lui Alex, 21.12.2026)
    for limba, cuvant in (('ro', 'nu primim documente medicale'), ('en', 'do not accept medical documents'), ('de', 'nehmen wir derzeit nicht entgegen')):
        p.goto(f'{BAZA}/cere-sprijin?lang={limba}'); p.wait_for_load_state('networkidle')
        txt = p.inner_text('main')
        ok(f'{limba.upper()} /cere-sprijin: rezumat + 5 întrebări + fără documente medicale',
           p.locator('.help-short li').count() == 4 and p.locator('.help-faq details').count() == 5 and cuvant in txt)
        ok(f'{limba.upper()} /cere-sprijin: buton de email cu subiect și adresa care se copiază',
           (p.locator('.help-cta a.btn').get_attribute('href') or '').startswith('mailto:contact@brateprietene.ro?subject=') and p.locator('.help-cta .copy').get_attribute('data-copy') == 'contact@brateprietene.ro')
        ok(f'{limba.upper()} /cere-sprijin: emailul precompletat nu are litere pe care unele aplicații le strică (Yahoo Mail pe Android)',
           p.evaluate("[...document.querySelectorAll('main a[href^=mailto]')].every((a) => /^[\\x20-\\x7e\\r\\n]*$/.test(decodeURIComponent(a.href)))"))
        p.click('.help-cta .copy'); p.wait_for_timeout(150)
        ok(f'{limba.upper()} /cere-sprijin: butonul de copiere răspunde', p.locator('#copy-status').inner_text().strip() != '', p.locator('.help-cta .copy').inner_text())
    # 8b. Markdown curățat (assets/marked-sigur.js): fără script, on…=, javascript:, iframe
    p.goto(BAZA + '/acc'); p.wait_for_load_state('networkidle')
    rez = p.evaluate("""() => marked.parse('<img src=x onerror=alert(1)> [a](javascript:alert(1)) <script>alert(1)</script><iframe src=//e.com></iframe> <figure class=acc-fig><img src=/a.webp alt=b></figure>')""")
    ok('markdown curățat: fără script, on…=, javascript:, iframe; figurile rămân',
       all(x not in rez.lower() for x in ('<script', 'onerror', 'javascript:', '<iframe')) and 'class="acc-fig"' in rez and 'alt="b"' in rez, rez)

    ctx.close()

    # 8c. Lista de articole: fiecare articol care are imagine în assets/articole o arată (fără imagine e permis, vezi ARTICOLE.md)
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 844})
    p.goto(BAZA + '/articole/?lang=ro'); p.wait_for_load_state('networkidle')
    fara = p.evaluate("""async () => {
        const rele = [];
        for (const li of document.querySelectorAll('.at-item')) {
            const img = li.querySelector('.at-foto');
            const r = img && img.src.includes('/' + li.dataset.slug + '-640.webp') && await fetch(img.src);
            if (!r || !r.ok) rele.push(li.dataset.slug);
        }
        return rele;
    }""")
    fara = [x for x in fara if (pathlib.Path(rad) / 'assets/articole' / f'{x}.jpg').exists()]
    ok('lista de articole: fiecare articol are poza lui', p.locator('.at-item').count() > 0 and not fara, ', '.join(fara))
    ok('lista de articole: prima poză se afișează', p.evaluate("(() => { const i = document.querySelector('.at-foto'); return !!i && i.complete && i.naturalWidth > 0; })()"))
    ok('fără erori JS (lista de articole)', not erori, '; '.join(erori))
    ctx.close()

    # 9. Accesibilitate (axe-core, WCAG 2.2 A/AA): nicio problemă gravă sau critică pe paginile principale, RO și EN
    axe = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vendor', 'axe.min.js')).read()
    # reduced_motion: altfel axe poate măsura contrastul la mijlocul animației de apariție
    ctx = b.new_context(bypass_csp=True, reduced_motion='reduce')  # doar ca să putem injecta axe; CSP-ul e testat separat la punctul 6
    pa = ctx.new_page()
    pa.route('**/sibforms.com/**', lambda r: r.abort())
    probleme = []
    for pag in ('', 'povestea-lui-alex', 'despre-noi', 'transparenta', 'cere-sprijin', 'acc', 'resurse', 'articole/',
                'faq', 'redirectioneaza-3-5', 'sponsorizare-firme', 'feedback', 'confidentialitate', 'disclaimer'):
        for limba in ('ro', 'en'):
            pa.goto(f'{BAZA}/{pag}?lang={limba}'); pa.wait_for_load_state('networkidle')
            pa.add_script_tag(content=axe)
            rez = pa.evaluate("""async () => (await axe.run(document, {runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}))
                .violations.filter(v => v.impact === 'serious' || v.impact === 'critical')
                .map(v => v.id + ' (' + v.nodes.length + '): ' + v.nodes[0].target.join(' '))""")
            probleme += [f'/{pag}?lang={limba} {r}' for r in rez]
    ok('accesibilitate (axe, WCAG 2.2 AA): nicio problemă gravă pe 14 pagini × 2 limbi', not probleme, '; '.join(probleme[:4]))
    ctx.close()

    # 10. Scenariile din promptul de audit care nu erau acoperite
    # 10a. Copiere CIF și SWIFT
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    p.evaluate("document.querySelectorAll('details.bank-details').forEach(d => d.open = true)")
    ok('donații: card (3 monede), 3 IBAN-uri, 3,5% și firme; Zelle nu mai apare',
       p.locator('#sustine a[data-cur]').count() == 3 and p.locator('#sustine .ibans > div').count() == 3
       and p.locator('#sustine [data-track=click_230], #sustine [data-track=click_company_sponsorship]').count() == 2 and 'zelle' not in p.content().lower())
    for cod, nume in (('54572354', 'CIF'), ('BTRLRO22', 'SWIFT')):
        btn = p.locator(f'button.copy[data-copy="{cod}"]').first
        btn.scroll_into_view_if_needed(); btn.click()
        ok(f'copiază {nume} în clipboard', p.evaluate('navigator.clipboard.readText()') == cod)

    ok('fără erori JS (CIF, SWIFT)', not erori, '; '.join(erori))
    ctx.close()

    # 10c. Contract: IBAN-ul și CUI-ul greșite (cifre de control) nu generează contractul
    ctx, p, erori, externe = pagina_noua(b, accept_downloads=True)
    p.goto(BAZA + '/sponsorizare-firme?lang=ro'); p.wait_for_load_state('networkidle')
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

    # 10d. Navigare: Formularul 230 și Cere sprijin din prima pagină; limba aleasă se păstrează
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    p.click('a[data-track="click_230"]'); p.wait_for_load_state('networkidle')
    ok('prima pagină → Formularul 230', '/redirectioneaza-3-5' in p.url and p.locator('h1').count() == 1, p.url)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    p.locator('a[data-i18n="helpcta.button"]').first.click(); p.wait_for_load_state('networkidle')
    ok('prima pagină → Cere sprijin', '/cere-sprijin' in p.url, p.url)
    p.goto(BAZA + '/'); p.wait_for_load_state('networkidle')
    p.click('.lang-switch button[data-lang="en"]'); p.wait_for_load_state('networkidle')
    p.locator('header a[href*="transparenta"]').first.click(); p.wait_for_load_state('networkidle')
    ok('limba aleasă (EN) se păstrează la navigare', p.evaluate('document.documentElement.lang') == 'en', p.url)
    p.click('.lang-switch button[data-lang="ro"]'); p.wait_for_load_state('networkidle')
    ok('fără erori JS (navigare)', not erori, '; '.join(erori))
    ctx.close()

    # 10e. Lățimi de ecran: 320, 375, 390, 768, 1024 px, fără depășire orizontală pe paginile principale
    depasiri = []
    for lat in (320, 375, 390, 768, 1024):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': lat, 'height': 800})
        for pag in ('', 'povestea-lui-alex', 'transparenta', 'cere-sprijin', 'acc', 'sponsorizare-firme', 'redirectioneaza-3-5', 'faq'):
            p.goto(f'{BAZA}/{pag}?lang=ro'); p.wait_for_load_state('networkidle')
            w = p.evaluate('document.documentElement.scrollWidth')
            if w > lat + 1:
                depasiri.append(f'{lat}px /{pag}: {w}px')
        ctx.close()
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 360, 'height': 740})
    taiate = []
    for pref in ('', 'en/', 'de/'):
        for pag in ('transparenta', 'povestea-lui-alex', 'acc'):
            p.goto(f'{BAZA}/{pref}{pag}'); p.wait_for_load_state('networkidle'); p.wait_for_timeout(500)
            p.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            taiate += [f'{pref}{pag}: {x}' for x in p.evaluate("[...document.querySelectorAll('.table-wrap')].filter(w => w.offsetParent && w.scrollWidth > w.clientWidth + 1).map(w => w.scrollWidth + '/' + w.clientWidth)")]
    ctx.close()
    ok('360 px: niciun tabel nu e tăiat și nu cere derulare laterală (RO/EN/DE)', not taiate, '; '.join(taiate[:5]))
    ok('320–1024 px: nicio pagină principală nu iese lateral din ecran', not depasiri, '; '.join(depasiri[:5]))
    # 11. Structura din dec. 2026: meniu cu 4 intrări, drumul pacientului, subsol, pagina 404
    for limba, asteptat in (('ro', ['Pentru pacienți', 'Despre noi', 'Transparență', 'Articole']),
                            ('en', ['For patients', 'About us', 'Transparency', 'Articles']),
                            ('de', ['Für Patienten', 'Über uns', 'Transparenz'])):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800})
        p.goto(f'{BAZA}/?lang={limba}'); p.wait_for_load_state('networkidle')
        m = [x.inner_text() for x in p.locator('.main-nav > a').all() if x.is_visible()]
        ok(f'{limba.upper()}: meniul are intrările stabilite', m == asteptat, str(m))
        ok(f'{limba.upper()}: butonul pentru pacienți e sus pe prima pagină și duce la Cere sprijin',
           p.locator('.hero a.btn[href$="cere-sprijin"]').is_visible())
        for pag in ('acc', 'resurse'):
            p.goto(f'{BAZA}/{pag}?lang={limba}'); p.wait_for_load_state('networkidle')
            ok(f'{limba.upper()}: /{pag} se încheie cu drumul către Cere sprijin',
               p.locator('#ai-nevoie-de-sprijin a.btn[href$="cere-sprijin"]').is_visible() and p.locator('.subnav a').count() == 3)
        legale = p.locator('footer .foot-legal a')
        ok(f'{limba.upper()}: subsolul are confidențialitate, termeni, feedback, FAQ și newsletter',
           legale.count() == 3 and p.locator('footer a[data-i18n="faq.title"]').is_visible() and p.locator('footer [data-newsletter]').is_visible())
        ctx.close()
    for cale, cheie in (('/adresa-care-nu-exista', 'Pagina nu există'), ('/articole/adresa-veche', 'Pagina nu există'),
                        ('/en/adresa-care-nu-exista', 'Page not found'), ('/de/adresa-care-nu-exista', 'Seite nicht gefunden')):
        ctx, p, erori, _ = pagina_noua(b, locale='ro-RO')
        r = p.goto(BAZA + cale); p.wait_for_load_state('networkidle')
        linkuri = p.evaluate("[...document.querySelectorAll('main a')].filter(a => a.offsetParent).map(a => a.href)")
        coduri = [p.request.get(u.split('#')[0]).status for u in linkuri]
        ok(f'404 la {cale}: mesajul potrivit, stilurile încărcate, linkuri bune',
           r.status == 404 and p.locator('main h1').inner_text() == cheie and not erori and coduri and set(coduri) == {200}
           and p.evaluate("getComputedStyle(document.querySelector('.nf-list')).display") == 'grid', f'{r.status} {coduri} {erori}')
        ctx.close()
    # 12. Finisarea din dec. 2026: povestea pe capitole, costurile separate, un singur nume pentru banii rămași
    for limba, short, tag in (('ro', 'Pe scurt', ['Cheltuieli inițiale', 'Cheltuieli recurente']), ('en', 'In short', ['Initial costs', 'Recurring costs']),
                              ('de', 'Kurz gesagt', ['Anfangskosten', 'Wiederkehrende Kosten'])):
        ctx, p, erori, _ = pagina_noua(b, viewport={'width': 390, 'height': 844})
        p.goto(f'{BAZA}/povestea-lui-alex?lang={limba}'); p.wait_for_load_state('networkidle')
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
        p.goto(f'{BAZA}/transparenta?lang={limba}'); p.wait_for_load_state('networkidle')
        av = p.locator('.trk .av > span').inner_text()
        ok(f'{limba.upper()} transparența: același nume pentru banii rămași, cu împărțirea bancă și Stripe',
           av in p.locator('#tr-w-list').inner_text() and 'Stripe' in p.locator('#tr-k-split').inner_text() and '{' not in p.locator('main').inner_text(), av)
        ctx.close()
    # 13. Panoul de administrare a fost scos (cerut de Alex, 25.12.2026)
    ctx, p, erori, _ = pagina_noua(b)
    ok('/admin/ nu mai există', p.request.get(BAZA + '/admin/index.html').status == 404 and p.request.get(BAZA + '/admin/config.yml').status == 404)
    ctx.close()
    # 14. Reparațiile tehnice din 25.12.2026: formular230.ro doar la clic, focus vizibil, fonturi mici pentru ă, ș, ț
    for limba in ('ro', 'en', 'de'):
        ctx, p, erori, ext = pagina_noua(b, viewport={'width': 390, 'height': 844})
        p.goto(f'{BAZA}/redirectioneaza-3-5?lang={limba}'); p.wait_for_load_state('networkidle'); p.wait_for_timeout(300)
        inainte = [u for u in ext if 'formular230' in u]
        p.click('.f230ro-lansare'); p.wait_for_timeout(500)
        ok(f'{limba.upper()} 3,5%: formular230.ro e contactat doar la clic, iar eșecul se spune', not inainte and any('formular230' in u for u in ext)
           and 'contact@brateprietene.ro' in p.locator('#f230-stare').inner_text(), str(inainte))
        ctx.close()
    ctx, p, erori, _ = pagina_noua(b, viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
    fonturi = []
    p.on('request', lambda r: fonturi.append(r.url) if r.resource_type == 'font' else None)
    for pag in ('', 'transparenta', 'povestea-lui-alex'):
        p.goto(f'{BAZA}/{pag}?lang=ro'); p.wait_for_load_state('networkidle')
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

esec = [r for r in rezultate if not r[1]]
print(f'\n{len(rezultate) - len(esec)}/{len(rezultate)} teste trecute')
sys.exit(1 if esec else 0)
