#!/usr/bin/env python3
"""Generează secțiunea de articole din content/articole.json.

Rulare (din rădăcina site-ului):  python3 tools/articole.py
Creează articole/index.html și articole/<slug>.html, folosind antetul și subsolul din faq.html,
și actualizează sitemap.xml. Pentru un articol nou: adaugă-l la începutul listei din JSON și rulează din nou.

Traducerile în engleză stau în content/articole-en.json (vezi tools/ARTICOLE.md). Paginile /en/articole/ le scrie
tools/limbi.py la publicare, din pagini_en(). Un articol fără traducere rămâne doar în română.
"""
import hashlib, html, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://brateprietene.ro'
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august',
        'septembrie', 'octombrie', 'noiembrie', 'decembrie']


LUNI_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
           'September', 'October', 'November', 'December']
CATEGORII_EN = {'Date și statistici': 'Data and statistics', 'Prevenție': 'Prevention', 'Depistare': 'Detection', 'Tratamente': 'Treatments',
                'Istoria tratamentelor': 'History of treatments', 'Nutriție': 'Nutrition', 'Viața cu cancerul': 'Living with cancer', 'Noutăți': 'News'}
# textele paginilor de articol care nu trec prin data-i18n
TEXTE = {
    'ro': {'min': 'min de citit', 'surse': 'Surse', 'verif': 'Surse și cifre verificate la', 'act': 'Text actualizat la', 'asoc': 'Asociația Brațe Prietene',
           'acasa': 'Acasă', 'articole': 'Articole', 'sufix': 'Brațe Prietene',
           'desc': 'Articole despre sănătate scrise pe înțelesul tuturor: prevenție, depistare, date și statistici, nutriție. Cu surse citate.'},
    'en': {'min': 'min read', 'surse': 'Sources', 'verif': 'Sources and figures checked on', 'act': 'Text updated on', 'asoc': 'Brațe Prietene Association',
           'acasa': 'Home', 'articole': 'Articles', 'sufix': 'Brațe Prietene',
           'desc': 'Articles about health that everyone can understand: prevention, screening, data and nutrition. With cited sources.'},
}


def data_ro(iso, l='ro'):
    a, luna, z = iso.split('-')
    return f'{int(z)} {(LUNI_EN if l == "en" else LUNI)[int(luna) - 1]} {a}'


def amprenta(a):
    """Amprenta textului românesc: arată dacă traducerea a rămas în urma lui (câmpul „ro” din articole-en.json)."""
    text = [a['titlu'], a['rezumat'], a['corp'], *(x if isinstance(x, str) else x.get('text', '') for x in a['surse'])]
    return hashlib.sha256('\n'.join(text).encode('utf-8')).hexdigest()[:12]


def incarca():
    """(articolele în română, cele traduse în engleză), cele mai noi primele."""
    ro = json.loads((ROOT / 'content/articole.json').read_text(encoding='utf-8'))
    ro.sort(key=lambda a: a['data'], reverse=True)
    trad = json.loads((ROOT / 'content/articole-en.json').read_text(encoding='utf-8'))
    en = []
    for a in ro:
        e = trad.get(a['slug'])
        if not e:
            continue
        # linkurile surselor vin mereu din română; în engleză se traduce doar textul lor
        surse = [t if isinstance(s, str) else {**s, 'text': t} for s, t in zip(a['surse'], e['surse'])]
        en.append({'slug': a['slug'], 'data': a['data'], 'verificat': a.get('verificat'), 'actualizat': a.get('actualizat'),
                   'categorie': CATEGORII_EN[a['categorie']], 'categorie_ro': a['categorie'],
                   **{k: e[k] for k in ('titlu', 'titlu_seo', 'rezumat', 'descriere_seo', 'coperta', 'corp') if k in e}, 'surse': surse})
    return ro, en


def minute(corp):
    cuvinte = len(re.sub(r'<[^>]+>', ' ', corp).split())
    return max(1, round(cuvinte / 200))


def esc(s):
    return html.escape(s, quote=True)


def sablon():
    s = (ROOT / 'faq.html').read_text(encoding='utf-8')
    head_end = s.index('</head>')
    body_start = s.index('<body')
    main_start = s.index('<main')
    main_end = s.index('</main>') + len('</main>')
    head = s[:head_end]
    header = s[s.index('>', body_start) + 1:main_start]
    footer = s[main_end:]
    return head, header, footer


def relativ(fragment):
    """Prefixează cu ../ linkurile relative, pentru paginile din /articole/."""
    def rep(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|tel:|#|/|\.\./|data:)', url):
            return m.group(0)
        if url.startswith('./'):
            url = url[2:]
        return f'{attr}="../{url}"'
    return re.sub(r'\b(href|src|data-i18n-link)="([^"]*)"', rep, fragment)


def alternative(cale):
    """hreflang pentru o pagină care există în română și în engleză."""
    return ''.join(f'<link rel="alternate" hreflang="{h}" href="{SITE}{p}/articole/{cale}">\n' for h, p in (('ro', ''), ('en', '/en'), ('x-default', '')))


def construieste_head(head, titlu, desc, url, og_type, extra='', titlu_seo='', desc_seo=''):
    # titlu_seo și desc_seo: variantele scurte pentru Google (câmpurile „titlu_seo” și „descriere_seo”); pagina și distribuirile le folosesc pe cele întregi
    head = re.sub(r'<title>.*?</title>', lambda m: f'<title>{esc(titlu_seo or titlu)} | Brațe Prietene</title>', head)
    head = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{esc(desc_seo or desc)}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(titlu)}">', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', head)
    head = re.sub(r'<meta property="og:type" content="[^"]*">', f'<meta property="og:type" content="{og_type}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', head)  # cele ale articolelor, dacă există traducere, vin din alternative()
    head = relativ(head)
    return head + extra + '</head>\n'


def nav_curent(header, cale):
    header = header.replace(' aria-current="page"', '')
    return header.replace(f'href="{cale}" data-i18n-link="{cale}" data-i18n="nav.articles"',
                          f'href="{cale}" data-i18n-link="{cale}" data-i18n="nav.articles" aria-current="page"')


def imagine(a, l='ro'):
    """Imaginea postării: assets/articole/<slug>.jpg (1080 × 1080), cu varianta .webp făcută de tools/imagini_articole.py.
    În engleză, coperta cu text englezesc (tools/coperte.py): imaginea postării are textul în română."""
    if l == 'en':
        b, c = f'../assets/articole/{a["slug"]}', a['coperta']
        return (f'      <figure class="art-foto"><picture><source type="image/webp" srcset="{b}-card-en.webp">'
                f'<img src="{b}-en.jpg" width="1080" height="1080" alt="{esc(c["mare"] + " " + c["text"])}" decoding="async"></picture></figure>\n')
    if not (ROOT / 'assets/articole' / f'{a["slug"]}.jpg').exists():
        return ''
    b = f'../assets/articole/{a["slug"]}'
    return (f'      <figure class="art-foto"><picture><source type="image/webp" srcset="{b}-640.webp 640w, {b}.webp 1080w" sizes="(max-width: 640px) 92vw, 560px">'
            f'<img src="{b}.jpg" width="1080" height="1080" alt="{esc(a.get("imagine_alt", ""))}" decoding="async"></picture></figure>\n')


def card(a, prefix, l='ro'):
    return (f'<li class="art-card"><a href="{prefix}{a["slug"]}">'
            f'<span class="art-cat">{esc(a["categorie"])}</span>'
            f'<span class="art-card-title">{esc(a["titlu"])}</span>'
            f'<span class="art-card-sum">{esc(a["rezumat"])}</span>'
            f'<span class="art-meta"><time datetime="{a["data"]}">{data_ro(a["data"], l)}</time> · {minute(a["corp"])} {TEXTE[l]["min"]}</span>'
            f'</a></li>')


def card_poza(a, prefix, en=None):
    """Cardul de pe prima pagină: doar poza și titlul (cerut de Alex, 23 dec 2026).
    data-en: titlul englezesc, folosit de assets/carusel.js și tools/limbi.py; cardul fără traducere nu apare în engleză."""
    b = f'assets/articole/{a["slug"]}'
    li = f'<li class="art-card art-card-foto"{f""" data-en="{esc(en["titlu"])}" """.rstrip() if en else ""}>'
    adresa = f'{prefix}{a["slug"]}'
    leg = f'<a href="{adresa}" data-i18n-link="{adresa}">'
    if not (ROOT / f'{b}.jpg').exists():
        return (f'{li}{leg}'
                f'<span class="art-card-title">{esc(a["titlu"])}</span></a></li>')
    # coperta simplă (tools/coperte.py) se citește și la mărimea cardului; fără ea, imaginea postării
    if (ROOT / f'{b}-card.webp').exists():
        b_card = f'{b}-card.webp'
    else:
        b_card = f'{b}-640.webp'
    # poza are alt gol: titlul de sub ea spune deja despre ce e articolul, iar linkul are un singur nume
    return (f'{li}{leg}'
            f'<img src="{b_card}" width="640" height="640" alt="" loading="lazy" decoding="async">'
            f'<span class="art-card-title">{esc(a["titlu"])}</span></a></li>')


# teme apropiate, când o categorie are prea puține articole
APROAPE = {'Prevenție': ('Nutriție', 'Depistare'), 'Nutriție': ('Prevenție',), 'Depistare': ('Prevenție', 'Date și statistici'),
           'Date și statistici': ('Depistare', 'Prevenție'), 'Viața cu cancerul': ('Nutriție', 'Prevenție'), 'Noutăți': ('Viața cu cancerul', 'Prevenție')}


def similare(a, articole, folosit, cate=3):
    """Trei articole de la finalul unui articol: întâi aceeași categorie, apoi o temă apropiată, apoi restul.
    La egalitate, cele recomandate mai rar până acum, ca fiecare articol să primească linkuri; apoi cele mai noi."""
    def ordine(x):
        c, ca = x.get('categorie_ro', x['categorie']), a.get('categorie_ro', a['categorie'])
        treapta = 0 if c == ca else 1 if c in APROAPE.get(ca, ()) else 3 if c == 'Noutăți' else 2
        return treapta, folosit.get(x['slug'], 0), articole.index(x)
    alese = sorted((x for x in articole if x is not a), key=ordine)[:cate]
    for x in alese:
        folosit[x['slug']] = folosit.get(x['slug'], 0) + 1
    return alese


def pagini(articole, l, traduse):
    """{nume: html} pentru listă („index”) și pentru fiecare articol, în limba l. „traduse”: slug-urile care au și engleză.
    Meniul, subsolul și textele cu data-i18n rămân în română; pentru /en/ le traduce tools/limbi.py."""
    T, rez = TEXTE[l], {}
    BAZA = SITE + ('/en' if l == 'en' else '')
    head, header, footer = sablon()
    header_rel, footer_rel = relativ(header), relativ(footer)
    # butonul „Donează” fix, jos, pe telefon, ca pe prima pagină (Alex, 27 dec 2026): în antetul de telefon nu mai e
    footer_rel = ('\n\n<aside class="donate-bara" aria-label="Donează" data-i18n-attr="aria-label:nav.donate"><a class="mobile-donate" href="../#sustine" data-i18n-link="../#sustine" data-i18n="nav.donate" data-track="click_donate">Donează</a></aside>'
                  + footer_rel)

    def nota_lb(cale, tradus):
        # se vede doar când meniul e în altă limbă decât articolul (în română, textul e gol)
        if l == 'en':  # se vede doar în /de/articole/, unde textul articolelor e în engleză
            return (f'<p class="art-lang art-de"><span data-i18n="art.deNote"></span> '
                    f'<a href="/articole/{cale}" hreflang="ro" data-i18n="art.readRo">Citește în română</a></p>')
        if tradus:
            return f'<a class="art-lang" href="/en/articole/{cale}" data-i18n-link="/articole/{cale}" hreflang="en" data-i18n="art.readEn"></a>'
        return '<p class="art-lang" data-i18n="art.onlyRo"></p>'

    disclaimer = ('<p class="fine art-disclaimer" data-i18n="art.disclaimer">Articol cu rol informativ și educativ, '
                  'scris de asociație pe baza surselor citate. Nu a fost revizuit de un medic, nu este un sfat medical '
                  'și nu înlocuiește consultul medicului.</p>')

    # Pagina de listă
    desc = T['desc']
    categorii = []
    for a in articole:
        if a['categorie'] not in categorii:
            categorii.append(a['categorie'])
    index_json = json.dumps([{
        'slug': a['slug'], 'titlu': a['titlu'], 'rezumat': a['rezumat'], 'categorie': a['categorie'],
        'text': re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', a['corp']))).strip(),
    } for a in articole], ensure_ascii=False).replace('</', '<\\/')

    def element_timeline(a, prima=False):
        # poza, ca pe prima pagină (cerut de Alex, 24 dec 2026); alt gol: titlul de lângă ea spune despre ce e articolul
        b = f'assets/articole/{a["slug"]}'
        are_poza = (ROOT / f'{b}.jpg').exists()
        incarcare = 'fetchpriority="high"' if prima else 'loading="lazy"'  # prima poză se vede fără derulare
        poza = f'<img class="at-foto" src="../{b}-{"card-en" if l == "en" else "640"}.webp" width="640" height="640" alt="" {incarcare} decoding="async">' if are_poza else ''
        return (f'<li class="at-item" data-slug="{a["slug"]}" data-cat="{esc(a["categorie"])}">'
                f'<div class="at-date"><time datetime="{a["data"]}">{data_ro(a["data"], l)}</time></div>'
                f'<div class="at-dot" aria-hidden="true"></div>'
                f'<div class="at-card{" at-card-foto" if are_poza else ""}"><a href="{a["slug"]}">{poza}<div class="at-text">'
                f'<span class="art-cat">{esc(a["categorie"])}</span>'
                f'<h2 class="at-title">{esc(a["titlu"])}</h2>'
                f'<p class="at-sum">{esc(a["rezumat"])}</p>'
                f'<p class="at-snippet" hidden></p>'
                f'<span class="art-meta"><span class="at-date-inline">{data_ro(a["data"], l)} · </span>{minute(a["corp"])} {T["min"]}</span>'
                f'</div></a></div></li>')

    subiecte = ''.join(
        f'<button type="button" class="at-topic" data-cat="{esc(c)}" aria-pressed="false">{esc(c)}</button>'
        for c in categorii)
    nota = nota_lb('', bool(traduse))
    corp_idx = (f'<main id="continut" class="article articles" tabindex="-1">\n  <div class="wrap">\n'
                f'    <h1 data-i18n="art.title">Articole</h1>\n'
                f'    <p class="lead" data-i18n="art.lead">Informații despre sănătate pe înțelesul tuturor: '
                f'prevenție, depistare, tratamente și nutriție, cu surse citate.</p>\n    {nota}\n'
                f'    <div class="at-tools" hidden>\n'
                f'      <div class="at-search"><label for="at-q" class="sr-only" data-i18n="art.searchLabel">Caută în articole</label>'
                f'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
                f'<input type="search" id="at-q" autocomplete="off" spellcheck="false" '
                f'placeholder="Caută: screening, fibre, HPV, fumat…" data-i18n-attr="placeholder:art.searchPh">'
                f'<button type="button" class="at-clear" hidden aria-label="Șterge căutarea" data-i18n-attr="aria-label:art.clear">×</button></div>\n'
                f'      <div class="at-topics" role="group" aria-label="Subiecte" data-i18n-attr="aria-label:art.topics">'
                f'<button type="button" class="at-topic" data-cat="" aria-pressed="true" data-i18n="art.allTopics">Toate</button>{subiecte}</div>\n'
                f'      <p class="at-status" id="at-status" aria-live="polite"></p>\n'
                f'    </div>\n'
                f'    <ol class="at-timeline" id="at-timeline">\n      ' + '\n      '.join(element_timeline(a, i == 0) for i, a in enumerate(articole)) +
                '\n    </ol>\n'
                '    <button type="button" class="btn outline at-more" id="at-more" hidden data-i18n="art.older">Arată articole mai vechi</button>\n'
                f'    <script type="application/json" id="art-index" data-lang="{l}">{index_json}</script>\n'
                '    <script src="../assets/articole-cautare.js?v=1" defer></script>\n'
                '  </div>\n</main>')
    pag = (construieste_head(head, T['articole'], desc, f'{BAZA}/articole/', 'website', alternative('') if traduse else '') +
           '<body data-titlu-cheie="page.articles">\n' + nav_curent(header_rel, '../articole/') +
           corp_idx + footer_rel)
    rez['index'] = pag

    # Paginile de articol
    folosit = {}
    for i, a in enumerate(articole):
        url = f'{BAZA}/articole/{a["slug"]}'
        tradus = a['slug'] in traduse
        figura = imagine(a, l)
        poza = f'{SITE}/assets/articole/{a["slug"]}{"-en" if l == "en" else ""}.jpg' if figura else f'{SITE}/cover.jpg'
        ld = {
            '@context': 'https://schema.org', '@type': 'Article', 'headline': a['titlu'],
            'description': a['rezumat'], 'datePublished': a['data'], 'dateModified': max(a['data'], a.get('actualizat') or '', a.get('verificat') or ''),
            'inLanguage': l, 'mainEntityOfPage': url, 'image': poza,
            'author': {'@type': 'Organization', 'name': 'Asociația Brațe Prietene', 'url': SITE + '/'},
            'publisher': {'@type': 'Organization', 'name': 'Asociația Brațe Prietene',
                          'logo': {'@type': 'ImageObject', 'url': f'{SITE}/logo.png'}},
        }
        firimituri = {
            '@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': n, 'name': nume, **({'item': adresa} if adresa else {})}
                for n, (nume, adresa) in enumerate([(T['acasa'], BAZA + '/'), (T['articole'], BAZA + '/articole/'), (a['titlu'], '')], 1)]}
        extra = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
                 '<script type="application/ld+json">' + json.dumps(firimituri, ensure_ascii=False) + '</script>\n'
                 f'<meta property="article:published_time" content="{a["data"]}">\n' + (alternative(a['slug']) if tradus else ''))
        # o sursă poate fi text sau {"text": ..., "url": ...} (link la articolul, ghidul sau pagina exactă)
        def sursa(x):
            if isinstance(x, dict) and x.get('url'):
                return f'<li><a href="{esc(x["url"])}" target="_blank" rel="noopener">{esc(x.get("text") or x["url"])}</a></li>'
            return f'<li>{esc(x if isinstance(x, str) else x.get("text", ""))}</li>'
        surse = ''.join(sursa(x) for x in a['surse'])
        # data la care cifrele și sursele au fost verificate (câmpul „verificat”), plus ultima actualizare a textului
        verif = ''
        if a.get('verificat'):
            verif = f'<p class="fine art-verif">{T["verif"]} <time datetime="{a["verificat"]}">{data_ro(a["verificat"], l)}</time>.'
            if a.get('actualizat'):
                verif += f' {T["act"]} <time datetime="{a["actualizat"]}">{data_ro(a["actualizat"], l)}</time>.'
            verif += '</p>'
        altele = similare(a, articole, folosit)
        corp = (f'<main id="continut" class="article" tabindex="-1">\n  <div class="wrap">\n    <article class="art">\n'
                '      <nav class="crumbs" aria-label="Ești aici" data-i18n-attr="aria-label:art.crumbs"><ol><li><a href="../" data-i18n-link="../" data-i18n="art.home">Acasă</a></li>'
                '<li><a href="./" data-i18n="nav.articles">Articole</a></li></ol></nav>\n'
                f'      <p class="art-cat">{esc(a["categorie"])}</p>\n'
                f'      <h1>{esc(a["titlu"])}</h1>\n'
                f'      <p class="art-meta"><time datetime="{a["data"]}">{data_ro(a["data"], l)}</time> · '
                f'{T["asoc"]} · {minute(a["corp"])} {T["min"]}</p>\n      {nota_lb(a["slug"], tradus)}\n'
                f'      <p class="lead">{esc(a["rezumat"])}</p>\n'
                + figura +
                f'      <div class="prose">{a["corp"]}</div>\n'
                f'      <section class="art-sources" aria-labelledby="surse-{i}"><h2 id="surse-{i}">{T["surse"]}</h2><ul>{surse}</ul>{verif}</section>\n'
                f'      {disclaimer}\n    </article>\n'
                '    <aside class="art-nl" aria-labelledby="art-nl-titlu"><div class="nl-band"><div>'
                '<h2 id="art-nl-titlu" data-i18n="nl.title">Primește noutățile pe email</h2>'
                '<p data-i18n="nl.text">Un email pe lună: articolele publicate, noutăți despre asociație, proiecte și campanii, plus redirecționarea impozitului, când e momentul.</p></div>'
                '<a class="btn" href="#newsletter" data-newsletter data-i18n="nl.button">Abonează-te</a></div></aside>\n'
                f'    <section class="art-more" aria-labelledby="altele"><h2 id="altele" data-i18n="art.more">Alte articole</h2>\n'
                f'      <ul class="art-list">' + ''.join(card(x, '', l) for x in altele) + '</ul>\n    </section>\n'
                '  </div>\n</main>')
        cap = construieste_head(head, a['titlu'], a['rezumat'], url, 'article', extra, a.get('titlu_seo', ''), a.get('descriere_seo', ''))
        cap = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + poza, cap)
        cap = re.sub(r'<meta property="og:image:(?:width|height|alt)"[^>]*>\n?', '', cap)
        pag = (cap +
               '<body data-titlu="dinamic">\n' + nav_curent(header_rel, '../articole/') + corp + footer_rel)
        rez[a['slug']] = pag
    return rez


def pagini_en():
    """Paginile din /en/articole/ și /de/articole/, cu articolele în engleză; tools/limbi.py traduce și meniul, apoi le scrie.
    Cele din /de/ au adresa canonică în /en/ și o notă: articolele există doar în română și engleză (Alex, 27 dec 2026)."""
    _, en = incarca()
    return pagini(en, 'en', {a['slug'] for a in en}) if en else {}


def main():
    articole, en = incarca()
    traduse = {a['slug']: a for a in en}
    out = ROOT / 'articole'
    out.mkdir(exist_ok=True)
    for f in out.glob('*.html'):
        f.unlink()
    for nume, pag in pagini(articole, 'ro', set(traduse)).items():
        (out / f'{nume}.html').write_text(pag, encoding='utf-8')

    # Secțiunea de pe prima pagină (cele mai recente 8 articole, în HTML static)
    idx = (ROOT / 'index.html').read_text(encoding='utf-8')
    carduri = '\n        '.join(card_poza(a, 'articole/', traduse.get(a['slug'])) for a in articole[:8])
    sectiune = (
        '  <!--ARTICOLE-START-->\n'
        '  <section class="home-art" id="articole" aria-labelledby="home-art-title">\n    <div class="wrap">\n'
        '      <div class="home-art-head">\n'
        '        <h2 id="home-art-title" data-i18n="art.homeTitle">Articole recente</h2>\n'
        '        <a class="home-art-all" href="articole/" data-i18n-link="articole/" data-i18n="art.all">Toate articolele</a>\n'
        '      </div>\n'
        '      <p class="home-art-lead" data-i18n="art.lead">Informații despre sănătate pe înțelesul tuturor: '
        'prevenție, depistare, tratamente și nutriție, cu surse citate.</p>\n'
        '      <p class="art-lang art-de" data-i18n="art.deNote"></p>\n'
        '      <div class="art-carousel" aria-roledescription="carusel" data-i18n-attr="aria-roledescription:art.carousel">\n'
        '        <ul class="art-list art-track" id="art-track" lang="ro">\n        ' + carduri + '\n        </ul>\n'
        '        <div class="art-controls" hidden>\n'
        '          <button type="button" class="art-btn" data-dir="-1" aria-controls="art-track" aria-label="Articolul anterior" data-i18n-attr="aria-label:art.prev">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>\n'
        '          <button type="button" class="art-btn art-pause" aria-controls="art-track" aria-pressed="false" aria-label="Oprește derularea automată">'
        '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6v12M15 6v12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'
        '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></button>\n'
        '          <button type="button" class="art-btn" data-dir="1" aria-controls="art-track" aria-label="Articolul următor" data-i18n-attr="aria-label:art.next">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>\n'
        '        </div>\n      </div>\n    </div>\n  </section>\n  <!--ARTICOLE-END-->')
    idx = re.sub(r'  <!--ARTICOLE-START-->.*?<!--ARTICOLE-END-->', lambda m: sectiune, idx, flags=re.S)
    (ROOT / 'index.html').write_text(idx, encoding='utf-8')

    # Sitemap
    sm = (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
    sm = re.sub(r'\s*<url><loc>https://brateprietene\.ro/(?:en/)?articole/[^<]*</loc>(?:<lastmod>[^<]*</lastmod>)?</url>', '', sm)
    noi = [f'  <url><loc>{SITE}/articole/</loc><lastmod>{articole[0]["data"]}</lastmod></url>'] + [
        f'  <url><loc>{SITE}/articole/{a["slug"]}</loc><lastmod>{a.get("actualizat", a["data"])}</lastmod></url>'
        for a in articole]
    if en:
        noi += [f'  <url><loc>{SITE}/en/articole/</loc><lastmod>{en[0]["data"]}</lastmod></url>'] + [
            f'  <url><loc>{SITE}/en/articole/{a["slug"]}</loc><lastmod>{a.get("actualizat") or a["data"]}</lastmod></url>' for a in en]
    sm = sm.replace('</urlset>', '\n'.join(noi) + '\n</urlset>')
    (ROOT / 'sitemap.xml').write_text(sm, encoding='utf-8')
    print(f'{len(articole)} articole generate, {len(en)} și în engleză')


if __name__ == '__main__':
    main()
