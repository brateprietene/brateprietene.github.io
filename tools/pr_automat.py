#!/usr/bin/env python3
"""Folosit de automatizările din GitHub Actions: pune ce s-a schimbat într-o ramură și deschide un PR. Nu scrie în main.

    python3 tools/pr_automat.py anaf "Titlul PR-ului" "De ce există"

Un PR automat mai vechi, cu același nume, se închide: rămâne deschis doar cel mai nou.
PR-ul trece prin aceeași poartă ca oricare altul (teste, review Codex, risc). Îl îmbină tools/publica.py --pr N.
"""
import datetime, os, re, subprocess, sys

import poarta
from poarta import REPO, gh

AUTOR = ['-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com']


def ramura_permisa(r):
    return bool(re.fullmatch(r'automat/[a-z]+-\d{8}-\d{6}', r))


def git(*a):
    x = subprocess.run(['git', *a], capture_output=True, text=True)
    if x.returncode:
        sys.exit(f'✗ git {" ".join(a[:3])}: {x.stderr.strip()}')
    return x.stdout.strip()


def trimite(ramura):
    if not ramura_permisa(ramura):
        sys.exit(f'✗ Automatizările nu scriu în „{ramura}”, doar în ramuri automat/….')
    git('push', '-q', 'origin', f'HEAD:refs/heads/{ramura}')


def main(nume, titlu, motiv):
    git('add', '-A')
    if not git('status', '--porcelain'):
        print('Nimic de actualizat.')
        return
    ramura = f'automat/{nume}-{datetime.datetime.now(datetime.timezone.utc):%Y%m%d-%H%M%S}'
    git('switch', '-q', '-c', ramura)
    git(*AUTOR, 'commit', '-q', '-m', titlu)
    trimite(ramura)
    corp = f'{motiv}\n\nPR deschis automat (`tools/pr_automat.py`). Se publică cu `python3 tools/publica.py --pr <număr>`, după review Codex.'
    try:
        n = gh(f'repos/{REPO}/pulls', '-f', f'title={titlu}', '-f', f'head={ramura}', '-f', 'base=main', '-f', f'body={corp}')['number']
    except RuntimeError as e:
        sys.exit(f'✗ Ramura {ramura} e pregătită, dar GitHub nu a permis deschiderea PR-ului ({e}).\nVerifică Settings → Actions → General → „Allow GitHub '
                 f'Actions to create and approve pull requests”, sau deschide-l de aici: https://github.com/{REPO}/compare/main...{ramura}?expand=1')
    print(f'PR {n}: https://github.com/{REPO}/pull/{n}')
    for p in poarta.toate(f'repos/{REPO}/pulls?state=open&base=main'):
        r = p['head']['ref']
        if p['number'] != n and ramura_permisa(r) and r.startswith(f'automat/{nume}-') and p['user']['login'] == poarta.BOT:
            gh(f'repos/{REPO}/issues/{p["number"]}/comments', '-f', f'body=Înlocuit de #{n}.')
            gh(f'repos/{REPO}/pulls/{p["number"]}', '-X', 'PATCH', '-f', 'state=closed')
            git('push', '-q', 'origin', '--delete', r)
    # PR-urile deschise cu GITHUB_TOKEN nu pornesc singure verificările; workflow_dispatch e excepția permisă
    gh(f'repos/{REPO}/actions/workflows/pr-checks.yml/dispatches', '-f', f'ref={ramura}')
    gh(f'repos/{REPO}/actions/workflows/poarta.yml/dispatches', '-f', 'ref=main', '-f', f'inputs[pr]={n}')


if __name__ == '__main__':
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        sys.exit('✗ Se folosește numai din GitHub Actions. Pentru restul: tools/publica.py')
    try:
        main(*sys.argv[1:4])
    except RuntimeError as e:
        sys.exit(f'✗ {e}')
