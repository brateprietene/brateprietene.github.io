#!/usr/bin/env python3
"""Publică ramura curentă: push, pull request, așteaptă verificarea GitHub, squash merge, așteaptă până e live.

    python3 tools/publica.py "Titlul" [fișier-cu-descrierea.md]
    python3 tools/publica.py --doar-pr "Titlul" [fișier]    doar deschide PR-ul (conținut și modificări importante,
                                                            până aprobă Alex; vezi AI-OPERATING-MODEL.md, secțiunea 6)

    python3 tools/publica.py --aprobat "Titlul" [fișier]    pentru fișierele din SENSIBILE, numai dacă Alex a aprobat
                                                            sau a cerut exact acea modificare

Merge-ul se face numai dacă „Verificări PR” e verde pe exact commitul trimis. Rulat din nou, continuă PR-ul deja deschis.
Se oprește dacă ramura e main, dacă sunt modificări nesalvate sau dacă main are ceva ce ramura nu are.
Nu face force push și nu publică altceva decât commiturile din ramură."""
import json, re, subprocess, sys, time

REPO = 'brateprietene/brateprietene.github.io'
# Plasă de siguranță: ce atinge aceste fișiere nu se publică fără --aprobat. Nu acoperă tot ce cere aprobare.
SENSIBILE = ['content/plati.json', 'content/transparenta.json', 'content/proiecte.json', 'content/anaf.json', 'assets/contract.js',
             'confidentialitate.html', 'povestea-lui-alex.html', '.github', 'CNAME']


def r(*c, gol=False):
    x = subprocess.run(c, capture_output=True, text=True)
    if x.returncode and not gol:
        sys.exit(f'✗ {" ".join(c[:4])}: {(x.stderr or x.stdout).strip()[-400:]}')
    return x.stdout.strip()


def la_zi():
    r('git', 'fetch', '-q', 'origin')
    if r('git', 'log', '--oneline', 'HEAD..origin/main'):
        sys.exit('✗ În main a apărut ceva nou. Adu-l întâi în ramură și rulează din nou testele.')


def sensibile_atinse():
    """Fișierele din SENSIBILE schimbate față de main, fără cele în care diferă doar versiunea ?v=…."""
    atinse = []
    for f in r('git', 'diff', '--name-only', 'origin/main...HEAD', '--', *SENSIBILE).splitlines():
        linii = r('git', 'diff', '-U0', 'origin/main...HEAD', '--', f).splitlines()
        parte = lambda s: [re.sub(r'\?v=\d+', '?v=', x[1:]) for x in linii if x.startswith(s) and not x.startswith(s * 3)]
        if parte('-') != parte('+') or not parte('+'):
            atinse.append(f)
    return atinse


def asteapta(sha, nume, minute):
    """Rezultatul workflow-ului „nume” pentru commit, sau None dacă nu s-a terminat la timp."""
    limita = time.time() + minute * 60
    while time.time() < limita:
        rulari = json.loads(r('gh', 'run', 'list', '-R', REPO, '-c', sha, '--json', 'name,status,conclusion', gol=True) or '[]')
        x = next((x for x in rulari if x['name'] == nume), None)
        if x and x['status'] == 'completed':
            return x['conclusion']
        time.sleep(6)


arg = [a for a in sys.argv[1:] if a not in ('--doar-pr', '--aprobat')]
if not arg:
    sys.exit(__doc__)
titlu = arg[0]
corp = open(arg[1], encoding='utf-8').read() if len(arg) > 1 else titlu
ramura = r('git', 'branch', '--show-current')
if ramura in ('', 'main'):
    sys.exit('✗ Publicarea se face dintr-o ramură, nu din main.')
if r('git', 'status', '--porcelain'):
    sys.exit('✗ Există modificări nesalvate.')
la_zi()
atinse = sensibile_atinse()
if atinse and not {'--doar-pr', '--aprobat'} & set(sys.argv):
    sys.exit('✗ Cere aprobarea lui Alex: ' + ', '.join(atinse) + '. Folosește --doar-pr, sau --aprobat dacă a aprobat deja.')
t = time.time()
sha = r('git', 'rev-parse', 'HEAD')
r('git', 'push', '-q', '-u', 'origin', f'HEAD:refs/heads/{ramura}')
deschise = json.loads(r('gh', 'pr', 'list', '-R', REPO, '--head', ramura, '--base', 'main', '--state', 'open', '--json', 'number'))
n = deschise[0]['number'] if deschise else json.loads(r('gh', 'api', f'repos/{REPO}/pulls', '-f', f'title={titlu}', '-f', f'head={ramura}', '-f', 'base=main', '-f', f'body={corp}'))['number']
print(f'PR {n}: https://github.com/{REPO}/pull/{n}', flush=True)
if '--doar-pr' in sys.argv:
    print('Nu s-a făcut merge: așteaptă aprobarea lui Alex.')
    sys.exit(0)
rez = asteapta(sha, 'Verificări PR', 15)
if rez != 'success':
    sys.exit(f'✗ Verificarea PR-ului: {rez or "neterminată"}. PR-ul rămâne deschis, nimic nu a fost publicat.')
la_zi()
unit = json.loads(r('gh', 'api', '-X', 'PUT', f'repos/{REPO}/pulls/{n}/merge', '-f', 'merge_method=squash', '-f', f'sha={sha}'))['sha']
print(f'Verificare verde, PR {n} unit: {unit[:7]}', flush=True)
rez = asteapta(unit, 'Publicare site', 10)
print(('✓ Live și verificat' if rez == 'success' else f'✗ Publicarea nu s-a terminat cu bine: {rez or "neterminată"}') + f' ({time.time() - t:.0f} s)')
sys.exit(0 if rez == 'success' else 1)
