#!/usr/bin/env python3
"""Teste minime în browser (Playwright, Chromium), pe site-ul servit local.

    python3 tools/server.py 8767 &      # în alt terminal
    python3 tools/test_e2e.py [http://localhost:8767]

Verifică: schimbarea limbii (titlu, <html lang>), copierea IBAN/CIF, linkurile Stripe,
generarea locală a contractului de sponsorizare (fără niciun request extern),
tabelele la 360 px (fără depășire orizontală a paginii) și fără erori JS.
Nu trimite nimic în afara calculatorului: requesturile către alte domenii sunt blocate.
"""
import sys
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

    # 2. Copiere IBAN și CIF
    ctx, p, erori, _ = pagina_noua(b)
    p.goto(BAZA + '/?lang=ro'); p.wait_for_load_state('networkidle')
    p.evaluate("window._ev = []; if (window.UI) window.UI.track = (n) => { window._ev.push(n); }; 0")
    p.click('details.bank-details > summary')
    btn = p.locator('button.copy[data-copy^="RO"]').first
    iban = btn.get_attribute('data-copy')
    btn.scroll_into_view_if_needed(); btn.click()
    ok('copiază IBAN în clipboard', p.evaluate('navigator.clipboard.readText()') == iban)
    cif = p.locator('button.copy[data-copy="54572354"]')
    cif.scroll_into_view_if_needed(); cif.click()
    ok('copiază CIF în clipboard', p.evaluate('navigator.clipboard.readText()') == '54572354')
    ev = p.evaluate('window._ev')
    ok('evenimente de copiere (doar dacă există un instrument de analiză)', ev[:2] == ['copy_iban_ron', 'copy_cif'], str(ev))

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
    date_test = {'firma': 'Firma Test SRL', 'sediu': 'Str. Test 1, Cluj-Napoca, Cluj', 'regcom': 'J12/1234/2020',
                 'cui': 'RO12345678', 'iban': 'RO49AAAA1B31007593840000', 'banca': 'Banca Test',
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
    b.close()

esec = [r for r in rezultate if not r[1]]
print(f'\n{len(rezultate) - len(esec)}/{len(rezultate)} teste trecute')
sys.exit(1 if esec else 0)
