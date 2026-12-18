#!/usr/bin/env python3
"""Verificări rapide ale conținutului, fără server și fără dependențe.

Rulează înainte de fiecare publicare:  python3 tools/validate.py
Iese cu cod 1 dacă găsește ERORI; AVERTISMENTELE nu opresc publicarea.

Ce verifică:
  - content/transparenta.json: câmpuri obligatorii, sume pozitive, date valide și nu din viitor,
    cursuri BNR plauzibile, reconcilierea intrări = cheltuit + disponibil (sau nota_reconciliere completată);
  - copiile statice din index.html și transparenta.html au aceleași cifre ca JSON-ul
    (după o editare în /admin trebuie rulat tools/date_statice.py);
  - content/articole.json: câmpuri obligatorii, slug-uri unice, fiecare articol are pagina generată;
  - assets/i18n.js: fiecare cheie din en există și în de (și invers).
"""
import datetime as dt
import json
import pathlib
import re
import sys

R = pathlib.Path(__file__).resolve().parent.parent
erori, avert = [], []


def e(msg):
    erori.append(msg)


def w(msg):
    avert.append(msg)


def mii(n):
    return f"{round(n):,}".replace(',', '.')


# ---------- transparență ----------
tr = json.loads((R / 'content/transparenta.json').read_text(encoding='utf-8'))
azi = dt.date.today()
for k in ('actualizat', 'curs_data', 'curs_usd', 'curs_eur', 'surse', 'utilizari'):
    if k not in tr:
        e(f'transparenta.json: lipsește „{k}”')
for k in ('actualizat', 'curs_data'):
    v = str(tr.get(k, ''))
    try:
        d = dt.datetime.fromisoformat(v).date()
        if d > azi + dt.timedelta(days=1):
            e(f'transparenta.json: „{k}” ({v}) este în viitor')
        elif (azi - d).days > 45:
            w(f'transparenta.json: „{k}” ({v}) e mai vechi de 45 de zile; raportul lunar s-a actualizat?')
    except ValueError:
        e(f'transparenta.json: „{k}” nu e o dată AAAA-LL-ZZ (sau AAAA-LL-ZZTHH:MM): {v!r}')
for k, (lo, hi) in {'curs_usd': (3.5, 7), 'curs_eur': (4.5, 7)}.items():
    v = tr.get(k)
    if not isinstance(v, (int, float)) or not lo <= v <= hi:
        e(f'transparenta.json: „{k}” = {v!r} pare greșit (aștept între {lo} și {hi} lei)')
for grup in ('surse', 'utilizari'):
    for k, v in (tr.get(grup) or {}).items():
        if not isinstance(v, (int, float)) or v < 0:
            e(f'transparenta.json: {grup}.{k} = {v!r} (trebuie număr ≥ 0, în lei)')
intrari = sum((tr.get('surse') or {}).values())
iesiri = sum((tr.get('utilizari') or {}).values())
dif = iesiri - intrari
if abs(dif) >= 1:
    msg = (f'transparenta.json: intrări {mii(intrari)} lei ≠ cheltuit + disponibil {mii(iesiri)} lei '
           f'(diferență {dif:+,.0f} lei).')
    if tr.get('nota_reconciliere'):
        w(msg + ' Explicată în nota_reconciliere.')
    else:
        w(msg + ' Pe site nu apare nicio explicație: completați nota_reconciliere {"ro": "...", "en": "...", "de": "..."}.')

# copiile statice (prerender) trebuie să conțină totalul curent
total_txt = mii(intrari)
for f in ('index.html', 'transparenta.html'):
    html = (R / f).read_text(encoding='utf-8')
    if total_txt not in html:
        e(f'{f}: copia statică nu conține totalul curent {total_txt} lei; rulați python3 tools/date_statice.py')

# ---------- articole ----------
art = json.loads((R / 'content/articole.json').read_text(encoding='utf-8'))
slugs = set()
for i, a in enumerate(art):
    for k in ('slug', 'data', 'titlu', 'rezumat', 'corp'):
        if not a.get(k):
            e(f'articole.json[{i}]: lipsește „{k}”')
    s = a.get('slug', '')
    if s in slugs:
        e(f'articole.json: slug duplicat „{s}”')
    slugs.add(s)
    if s and not (R / 'articole' / f'{s}.html').exists():
        e(f'articole.json: „{s}” nu are pagina articole/{s}.html; rulați python3 tools/articole.py')
    try:
        dt.date.fromisoformat(str(a.get('data', ''))[:10])
    except ValueError:
        e(f'articole.json[{i}]: data invalidă {a.get("data")!r}')

# ---------- i18n: aceleași chei în en și de ----------
js = (R / 'assets/i18n.js').read_text(encoding='utf-8')


def chei(limba):
    m = re.search(r'\n    ' + limba + r': \{\n(.*?)\n    \},?\n', js, re.S)
    if not m:
        e(f'i18n.js: nu găsesc secțiunea {limba}')
        return set()
    return set(re.findall(r"^\s*['\"]([\w.\-]+)['\"]\s*:", m.group(1), re.M))


en, de = chei('en'), chei('de')
for k in sorted(en - de):
    e(f'i18n.js: cheia „{k}” există în en, dar lipsește în de')
for k in sorted(de - en):
    e(f'i18n.js: cheia „{k}” există în de, dar lipsește în en')
for f in sorted(R.glob('*.html')):
    m = re.search(r'data-titlu-cheie="([^"]+)"', f.read_text(encoding='utf-8'))
    if m:
        for suf in ('.title', '.desc'):
            if m.group(1) + suf not in en:
                e(f'{f.name}: data-titlu-cheie="{m.group(1)}" dar lipsește {m.group(1)}{suf} în en/de')

# ---------- CSP: fiecare script inline are hash-ul în politica paginii ----------
import subprocess
r = subprocess.run([sys.executable, str(R / 'tools/csp.py'), '--check'], capture_output=True, text=True)
if r.returncode:
    e(r.stdout.strip())

for a in avert:
    print('AVERTISMENT:', a)
for x in erori:
    print('EROARE:', x)
print(f'{len(erori)} erori, {len(avert)} avertismente')
sys.exit(1 if erori else 0)
