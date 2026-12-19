#!/usr/bin/env python3
"""Scrie Content-Security-Policy (în <meta>) în toate paginile site-ului.

    python3 tools/csp.py          # actualizează paginile
    python3 tools/csp.py --check  # doar verifică (folosit de tools/validate.py)

Scripturile inline sunt permise prin hash-ul lor SHA-256, calculat aici din fiecare pagină,
deci după ce modificați un <script> inline rulați din nou acest fișier.
Pagina Redirecționează 3,5% păstrează politica ușoară, pentru că widgetul formular230.ro
încarcă resurse proprii care nu pot fi testate de aici.
"""
import base64
import hashlib
import pathlib
import re
import sys

R = pathlib.Path(__file__).resolve().parent.parent
EXCEPTII = {'redirectioneaza-3-5.html', 'google40f2770ab8196059.html'}
USOARA = "object-src 'none'; base-uri 'self'; upgrade-insecure-requests"
# Gazde suplimentare pentru analiză, completate doar când se activează (vezi assets/ui.js, ANALITICA)
ANALITICA = []

INLINE = re.compile(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/ld\+json")[^>]*>(.*?)</script>', re.S)
META = re.compile(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">')


def pagini():
    return sorted([*R.glob('*.html'), *R.glob('articole/*.html')])


def hashuri(html):
    return sorted({"'sha256-" + base64.b64encode(hashlib.sha256(m.group(1).encode('utf-8')).digest()).decode() + "'"
                   for m in INLINE.finditer(html)})


# Formularul de abonare la newsletter (Brevo) se încarcă într-un iframe, în fereastra deschisă de butoanele data-newsletter (assets/ui.js)
BREVO_FORM = 'https://d568a95a.sibforms.com'


def cadre(html):
    return BREVO_FORM if 'data-newsletter' in html else "'none'"


def politica(html):
    gazde = ' '.join(ANALITICA)
    script = ' '.join(["'self'", *hashuri(html), *ANALITICA])
    return (f"default-src 'self'; script-src {script}; style-src 'self' 'unsafe-inline'; "
            f"img-src 'self' data: blob:; font-src 'self'; connect-src 'self'{' ' + gazde if gazde else ''}; "
            f"form-action 'self' https://formsubmit.co; frame-src {cadre(html)}; worker-src 'none'; "
            "object-src 'none'; base-uri 'self'; upgrade-insecure-requests")


def main(doar_verificare):
    gresite = []
    for f in pagini():
        if f.name in EXCEPTII:
            continue
        html = f.read_text(encoding='utf-8')
        if 'http-equiv="refresh"' in html and '<body' not in html:
            continue
        tag = f'<meta http-equiv="Content-Security-Policy" content="{politica(html)}">'
        if META.search(html):
            nou = META.sub(tag, html, count=1)
        else:
            nou = html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + tag, 1)
            if nou == html:
                nou = re.sub(r'(<head[^>]*>)', r'\1\n' + tag, html, count=1)
        if nou != html:
            gresite.append(f.relative_to(R).as_posix())
            if not doar_verificare:
                f.write_text(nou, encoding='utf-8')
    return gresite


if __name__ == '__main__':
    verif = '--check' in sys.argv
    g = main(verif)
    if verif and g:
        print('CSP neactualizată în: ' + ', '.join(g) + ' (rulați python3 tools/csp.py)')
        sys.exit(1)
    print(('de actualizat: ' if verif else 'actualizate: ') + (', '.join(g) or 'niciuna'))
