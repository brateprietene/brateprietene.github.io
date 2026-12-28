#!/usr/bin/env python3
"""Deschide un Pull Request pentru ramura curentă; nu face niciodată merge direct.

    python3 tools/publica.py "Titlul" [fișier-cu-descrierea.md]

Merge-ul este responsabilitatea regulilor GitHub (checks obligatorii, review Codex
verificabil și auto-merge). Până când aceste protecții sunt configurate, PR-ul
rămâne deschis. Nu face force push și nu publică direct în main."""
import json, subprocess, sys

REPO = 'brateprietene/brateprietene.github.io'


def r(*c, gol=False):
    x = subprocess.run(c, capture_output=True, text=True)
    if x.returncode and not gol:
        sys.exit(f'✗ {" ".join(c[:4])}: {(x.stderr or x.stdout).strip()[-400:]}')
    return x.stdout.strip()


titlu = sys.argv[1]
corp = open(sys.argv[2], encoding='utf-8').read() if len(sys.argv) > 2 else titlu
ramura = r('git', 'branch', '--show-current')
if ramura in ('', 'main'):
    sys.exit('✗ Publicarea se face dintr-o ramură, nu din main.')
if r('git', 'status', '--porcelain'):
    sys.exit('✗ Există modificări nesalvate.')
r('git', 'fetch', '-q', 'origin')
if r('git', 'log', '--oneline', 'HEAD..origin/main'):
    sys.exit('✗ În main a apărut ceva nou. Adu-l întâi în ramură și rulează din nou testele.')
r('git', 'push', '-q', '-u', 'origin', ramura)
n = json.loads(r('gh', 'api', f'repos/{REPO}/pulls', '-f', f'title={titlu}', '-f', f'head={ramura}', '-f', 'base=main', '-f', f'body={corp}'))['number']
pr = json.loads(r('gh', 'api', f'repos/{REPO}/pulls/{n}'))
print(f"✓ PR #{n} creat: {pr['html_url']}")
print("Nu s-a făcut merge. GitHub va putea aplica auto-merge numai după configurarea verificărilor obligatorii și a protecției pentru main.")
