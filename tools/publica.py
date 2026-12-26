#!/usr/bin/env python3
"""Publică ramura curentă, după ce Alex a spus da: push, pull request, squash merge, apoi așteaptă până e live.

    python3 tools/publica.py "Titlul" [fișier-cu-descrierea.md]

Se oprește dacă ramura e main, dacă sunt modificări nesalvate sau dacă main are ceva ce ramura nu are.
Nu face force push și nu publică altceva decât commiturile din ramură."""
import json, subprocess, sys, time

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
t = time.time()
r('git', 'push', '-q', '-u', 'origin', ramura)
n = json.loads(r('gh', 'api', f'repos/{REPO}/pulls', '-f', f'title={titlu}', '-f', f'head={ramura}', '-f', 'base=main', '-f', f'body={corp}'))['number']
sha = json.loads(r('gh', 'api', '-X', 'PUT', f'repos/{REPO}/pulls/{n}/merge', '-f', 'merge_method=squash'))['sha']
print(f'PR {n} unit: {sha[:7]}', flush=True)
while time.time() - t < 540:
    time.sleep(6)
    rulari = json.loads(r('gh', 'run', 'list', '-R', REPO, '-c', sha, '--json', 'name,status,conclusion', gol=True) or '[]')
    if any(x['name'] == 'Publicare site' for x in rulari) and all(x['status'] == 'completed' for x in rulari):
        break
for x in rulari:
    print(f"{x['name']}: {x['conclusion'] or x['status']}")
bun = any(x['name'] == 'Publicare site' and x['conclusion'] == 'success' for x in rulari)
print(('✓ Live și verificat' if bun else '✗ Publicarea nu s-a terminat cu bine') + f' ({time.time() - t:.0f} s)')
sys.exit(0 if bun else 1)
