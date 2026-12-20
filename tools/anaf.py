#!/usr/bin/env python3
"""Verifică automat, prin serviciul web public al ANAF, dacă asociația este înscrisă în
Registrul entităților/unităților de cult pentru care se acordă deduceri fiscale.

Rulează din GitHub Actions (.github/workflows/anaf.yml), săptămânal și la cerere:
    python3 tools/anaf.py                       # interoghează ANAF
    python3 tools/anaf.py --raspuns fisier.json # folosește un răspuns salvat (pentru teste)

Scrie content/anaf.json și propoziția în română din subsolul paginilor (id="anaf-status");
în celelalte limbi o scrie JavaScript (assets/ui.js), din același fișier.
Dacă asociația nu apare în registru la data de azi sau ANAF nu răspunde corect, se oprește cu
eroare: GitHub trimite email, iar propoziția de pe site rămâne cea de la ultima verificare reușită
(sau dispare, dacă registrul spune că asociația nu mai e înscrisă).

Reguli ANAF: maximum 500 de CUI-uri pe cerere și o cerere pe secundă; aici facem una pe săptămână.
"""
import datetime, json, os, re, sys, urllib.request
from zoneinfo import ZoneInfo

RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUI = 54572354
URL = 'https://webservicesp.anaf.ro/RegCult/api/v2/ws/cult'
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie',
        'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']


def iso(v):
    """Data din răspunsul ANAF în format AAAA-LL-ZZ (acceptă și ZZ.LL.AAAA); altfel None."""
    v = (v or '').strip()
    m = re.match(r'^(\d{4})-(\d{2})-(\d{2})', v)
    if m:
        return '-'.join(m.groups())
    m = re.match(r'^(\d{2})\.(\d{2})\.(\d{4})', v)
    if m:
        return f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
    return None


def data_ro(d):
    d = datetime.date.fromisoformat(d)
    return f'{d.day} {LUNI[d.month - 1]} {d.year}'


def interogheaza(azi):
    corp = json.dumps([{'cui': CUI, 'data': azi}]).encode()
    req = urllib.request.Request(URL, data=corp, method='POST',
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'brateprietene.ro'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def scrie_html(text):
    """Propoziția în română, în subsolul tuturor paginilor (id="anaf-status")."""
    import glob
    fisiere = glob.glob(os.path.join(RAD, '*.html')) + glob.glob(os.path.join(RAD, 'articole', '*.html'))
    gasite = 0
    for f in fisiere:
        s = open(f).read()
        m = re.search(r'<p class="foot-anaf anaf-status" id="anaf-status"[^>]*>.*?</p>', s, re.S)
        if not m:
            continue
        gasite += 1
        nou = (f'<p class="foot-anaf anaf-status" id="anaf-status">{text}</p>' if text
               else '<p class="foot-anaf anaf-status" id="anaf-status" hidden></p>')
        open(f, 'w').write(s[:m.start()] + nou + s[m.end():])
    if not gasite:
        sys.exit('Nicio pagină nu are <p class="foot-anaf anaf-status" id="anaf-status">')


def main():
    azi = datetime.datetime.now(ZoneInfo('Europe/Bucharest')).date().isoformat()
    if '--raspuns' in sys.argv:
        rasp = json.load(open(sys.argv[sys.argv.index('--raspuns') + 1]))
    else:
        rasp = interogheaza(azi)
    if rasp.get('cod') != 200:
        sys.exit(f'ANAF a răspuns: {rasp.get("cod")} {rasp.get("message")}')
    gasit = [x for x in rasp.get('found') or [] if str(x.get('cui', '')).strip() == str(CUI)]
    if not gasit:
        sys.exit(f'CUI {CUI} nu apare în răspunsul ANAF (notFound: {rasp.get("notFound")}). Nu modific nimic.')
    x = gasit[0]
    in_registru = x.get('statusRegCult') is True
    date = {
        'verificat': azi,
        'cui': CUI,
        'denumire': (x.get('denumire') or '').strip(),
        'stare': (x.get('stare_inregistrare') or '').strip(),
        'in_registru': in_registru,
        'inscris_din': iso(x.get('dataInceputRegCult')),
        'radiat_din': iso(x.get('dataAnulareRegCult')),
        'sursa': 'Serviciul web ANAF pentru Registrul entităților/unităților de cult (' + URL + ')',
    }
    json.dump(date, open(os.path.join(RAD, 'content/anaf.json'), 'w'), ensure_ascii=False, indent=2)
    open(os.path.join(RAD, 'content/anaf.json'), 'a').write('\n')
    if in_registru:
        din = f' din {data_ro(date["inscris_din"])}' if date['inscris_din'] else ''
        scrie_html(f'Verificat automat în Registrul entităților/unităților de cult al ANAF la {data_ro(azi)}: '
                   f'înscrisă în registru{din}.')
        print(json.dumps(date, ensure_ascii=False))
    else:
        scrie_html('')
        sys.exit(f'ATENȚIE: ANAF spune că CUI {CUI} NU este înscris în registru la {azi} '
                 f'(înscris din {date["inscris_din"]}, radiat din {date["radiat_din"]}). '
                 'Textele „Înscrisă în Registrul entităților…” de pe site trebuie verificate.')


if __name__ == '__main__':
    main()
