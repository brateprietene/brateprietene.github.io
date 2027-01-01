#!/usr/bin/env python3
"""Meniul și subsolul: o singură sursă pentru toate paginile.

Rulare (din rădăcina site-ului):  python3 tools/antet_subsol.py        (o pornește și tools/pregateste.py)
Sursa este index.html. Schimbă acolo <header> și <footer>, apoi rulează scriptul: le copiază în toate
paginile din rădăcină, marchează pagina curentă în meniu și reface 404.html. Articolele le iau din faq.html
(tools/articole.py), iar /en/ și /de/ se generează la publicare (tools/limbi.py).
    --verifica   nu scrie nimic; iese cu eroare dacă o pagină are alt meniu sau alt subsol
"""
import pathlib, re, sys

RAD = pathlib.Path(__file__).resolve().parent.parent
ANTET = re.compile(r'<header>.*?</header>', re.S)
SUBSOL = re.compile(r'<footer id="contact">.*?</footer>', re.S)
# pagina curentă în meniu
CURENT = {'cere-sprijin': ('cere-sprijin', 'page'), 'acc': ('acc', 'page'), 'resurse': ('resurse', 'page'),
          'despre-noi': ('despre-noi', 'page'), 'transparenta': ('transparenta', 'page')}
PACIENTI = ('cere-sprijin', 'acc', 'resurse')  # paginile din lista „Pentru pacienți”
# starea ANAF din subsol o scrie tools/anaf.py în fiecare pagină; aici se păstrează cea din index.html


def antet(sursa, pagina):
    a = re.sub(r'(<nav class="main-nav".*?</nav>)', lambda m: m.group(1).replace(' aria-current="page"', ''), sursa, flags=re.S)
    if pagina in CURENT:
        link, fel = CURENT[pagina]
        vechi = f'<a href="{link}" data-i18n-link="{link}"'
        assert a.count(vechi) == 1, f'{link}: nu e o singură dată în meniu'
        a = a.replace(vechi, f'{vechi} aria-current="{fel}"')
    if pagina in PACIENTI:
        a = a.replace('class="nav-grup"', 'class="nav-grup activ"')
    return a


def absolut(fragment):
    """404.html se afișează la orice adresă, deci linkurile și fișierele ei au adrese absolute."""
    def rep(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|tel:|#|/|data:)', url):
            return m.group(0)
        return f'{attr}="/{url[2:] if url.startswith("./") else url}"'
    return re.sub(r'\b(href|src|data-i18n-link)="([^"]*)"', rep, fragment)


PRINCIPAL_404 = '''<main id="continut" class="article" tabindex="-1">
  <div class="wrap">
    <article class="privacy">
      <h1 data-i18n="nf.title">Pagina nu există</h1>
      <p class="lead" data-i18n="nf.text">Adresa e greșită sau pagina a fost mutată. Poate cauți una dintre acestea:</p>
      <ul class="nf-list">
        <li><a href="cere-sprijin" data-i18n-link="cere-sprijin"><strong data-i18n="nav.patients">Pentru pacienți</strong><span data-i18n="nf.patients">Cum te putem ajuta dacă tu sau cineva drag aveți carcinom adenoid chistic (ACC)</span></a></li>
        <li><a href="./#sustine" data-i18n-link="./#sustine"><strong data-i18n="foot.h.help">Cum poți ajuta</strong><span data-i18n="nf.help">3,5% din impozit și sponsorizare pentru firme</span></a></li>
        <li><a href="articole/" data-i18n-link="articole/"><strong data-i18n="nav.articles">Articole</strong><span data-i18n="nf.articles">Informații despre sănătate, cu surse citate</span></a></li>
      </ul>
      <p><a href="./" data-i18n-link="./" data-i18n="nf.home">Mergi la prima pagină</a></p>
    </article>
  </div>
</main>'''


def pagina_404(faq):
    s = re.sub(r'<main.*?</main>', lambda m: PRINCIPAL_404, faq, flags=re.S)
    s = re.sub(r'<title>.*?</title>', '<title>Pagina nu există | Asociația Brațe Prietene</title>\n<meta name="robots" content="noindex">', s)
    s = re.sub(r'<(?:link rel="(?:canonical|alternate)"|meta (?:property="og:|name="(?:description|twitter:)))[^>]*>\n?', '', s)
    s = s.replace('data-titlu-cheie="page.faq"', 'data-titlu-cheie="page.nf"')
    return absolut(s)


def main():
    verifica = '--verifica' in sys.argv
    sursa = (RAD / 'index.html').read_text(encoding='utf-8')
    h, f = ANTET.search(sursa).group(0), SUBSOL.search(sursa).group(0)
    diferite = []
    for p in sorted(RAD.glob('*.html')):
        s = p.read_text(encoding='utf-8')
        if p.name == '404.html' or not (ANTET.search(s) and SUBSOL.search(s)):
            continue
        nou = SUBSOL.sub(lambda m: f, ANTET.sub(lambda m: antet(h, p.stem), s, count=1), count=1)
        if nou != s:
            diferite.append(p.name)
            if not verifica:
                p.write_text(nou, encoding='utf-8')
    nf = pagina_404((RAD / 'faq.html').read_text(encoding='utf-8'))
    p404 = RAD / '404.html'
    fara_versiuni = lambda x: re.sub(r'\?v=\d+|<meta http-equiv="Content-Security-Policy"[^>]*>', '', x)
    if not p404.exists() or fara_versiuni(p404.read_text(encoding='utf-8')) != fara_versiuni(nf):
        diferite.append('404.html')
        if not verifica:
            p404.write_text(nf, encoding='utf-8')
    if verifica and diferite:
        sys.exit('Meniul sau subsolul diferă de index.html în: ' + ', '.join(diferite) + '. Rulați python3 tools/antet_subsol.py')
    print(f'meniu și subsol: {len(diferite)} pagini actualizate' if not verifica else 'meniu și subsol: identice pe toate paginile')


if __name__ == '__main__':
    main()
