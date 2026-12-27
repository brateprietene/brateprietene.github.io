#!/usr/bin/env python3
"""Verifică după publicare că site-ul live arată versiunea din repository (nu o copie veche din cache)
și că nimic nu e injectat în pagini. Rulează în GitHub Actions, după publicare:
    python3 tools/verifica_live.py [https://brateprietene.ro]
Pentru fiecare pagină compară câteva repere din fișierul local cu pagina servită."""
import json, pathlib, re, sys, time, urllib.request

R = pathlib.Path(__file__).resolve().parent.parent
BAZA = (sys.argv[1] if len(sys.argv) > 1 else 'https://brateprietene.ro').rstrip('/')
tr = json.loads((R / 'content/transparenta.json').read_text(encoding='utf-8'))
total = sum((tr.get('surse') or {}).values()) + sum((p.get('intrari') or {}).get('destinatie_speciala') or 0 for p in tr['reconciliere']['perioade'])
mii = lambda n: f'{round(n):,}'.replace(',', '.')

REPERE = {
    '/': [mii(total) + ' lei', 'total strâns de asociație', 'Alți beneficiari'],
    '/transparenta': [mii(total) + ' lei', 'Total în conturile bancare', 'din care în curs de decontare', 'De la totalul strâns la sold', 'Total strâns pentru Alex'],
    '/cere-sprijin': ['nu primim documente medicale'],
    '/acc': ['nu a fost revizuit de un medic'],
    '/en/acc': ['has not been reviewed by a doctor'],
    '/en/articole/cancerul-in-lume': ['Cancer worldwide: what has changed', 'has not been reviewed by a doctor'],
    '/de/articole/cancerul-in-lume': ['Cancer worldwide: what has changed', 'nur auf Rumänisch und Englisch', 'nicht von einem Arzt geprüft'],
}
INTERZISE = ['verificat de Gemini', 'Andrei (16', 'cloudflareinsights', 'googletagmanager', 'google-analytics', 'facebook.net/en_US/fbevents']

erori = []
for cale, repere in REPERE.items():
    html = ''
    for incercare in range(3):
        try:
            req = urllib.request.Request(BAZA + cale + f'?verificare={int(time.time())}', headers={'User-Agent': 'brateprietene-verificare'})
            html = urllib.request.urlopen(req, timeout=20).read().decode('utf-8', 'replace')
            if all(r in html for r in repere):
                break
        except Exception as e:  # noqa: BLE001
            html = ''
            print(f'{cale}: {e}')
        time.sleep(20)
    for r in repere:
        if r not in html:
            erori.append(f'{cale}: lipsește „{r}” (pagina live nu e versiunea din repository?)')
    for x in INTERZISE:
        if x in html:
            erori.append(f'{cale}: conține „{x}” (script de statistică injectat; politica spune că nu folosim analiză de trafic)')
    print(('ok   ' if not any(e.startswith(cale + ':') for e in erori) else 'EȘEC ') + cale)

for e in erori:
    print('EROARE:', e)
sys.exit(1 if erori else 0)
