#!/usr/bin/env python3
"""Publică ramura curentă: push, pull request, așteaptă toate verificările, squash merge, așteaptă până e live.

    python3 tools/publica.py "Titlul" [descriere.md]             publică, dacă poarta e deschisă
    python3 tools/publica.py --doar-pr "Titlul" [descriere.md]   doar deschide sau actualizează PR-ul
    python3 tools/publica.py --pr 101                            continuă un PR deja deschis (de exemplu unul automat sau din cloud)
    … --aprobat "cuvintele lui Alex"                             consemnează în PR aprobarea lui pentru exact această modificare

Merge-ul se face numai dacă, pe exact ultimul commit al PR-ului, sunt verzi toate trei, puse de GitHub Actions:
  site-validation    testele și fișierele generate
  poarta/codex       review Codex PASS: pe Mac, semnat; în cloud, făcut de Codex în GitHub (tools/review_codex.py)
  poarta/aprobare    modificare tehnică sau aprobarea lui Alex (tools/risc.py)
Dacă lipsește ceva, PR-ul rămâne deschis. Nu există opțiune care să sară peste ele, nici din cloud.
--aprobat se folosește numai când Alex a aprobat sau a cerut exact această modificare; citatul rămâne în PR.
Nu face force push și nu scrie direct în main."""
import argparse, os, pathlib, shutil, subprocess, sys, time

import poarta, review_codex, risc
from poarta import BOT, REPO, gh

RAD = pathlib.Path(__file__).resolve().parent.parent
VALIDARE = 'site-validation'
NOTA_AI = 'Pregătit de Claude (AI) și deschis din contul asociației. Aprobarea lui Alex, când e necesară, apare separat în acest PR.'


def git(*a):
    return risc.git(*a).strip()


def descriere(text, mediu=os.environ):
    """Descrierea PR-ului. Când scriptul e rulat de Claude Code (CLAUDECODE=1), spune deschis cine a făcut modificarea."""
    text = text.rstrip()
    return f'{text}\n\n{NOTA_AI}' if mediu.get('CLAUDECODE') and NOTA_AI not in text else text


def verificari(sha):
    """Starea fiecărei verificări pe commit. Se iau în seamă numai cele puse de GitHub Actions."""
    s = dict.fromkeys((VALIDARE, poarta.CODEX, poarta.APROBARE), ('pending', 'nu a rulat încă'))
    rulari = [x for x in gh(f'repos/{REPO}/commits/{sha}/check-runs?check_name={VALIDARE}&filter=latest')['check_runs'] if x['app']['slug'] == 'github-actions']
    if rulari:
        x = max(rulari, key=lambda x: x['id'])
        if x['status'] == 'completed':
            s[VALIDARE] = ('success' if x['conclusion'] == 'success' else 'failure', x['conclusion'])
    vazute = set()
    for x in poarta.toate(f'repos/{REPO}/commits/{sha}/statuses'):  # cele mai noi primele
        if x['context'] in s and x['context'] != VALIDARE and x['context'] not in vazute and (x.get('creator') or {}).get('login') == BOT:
            vazute.add(x['context'])
            s[x['context']] = (x['state'], x['description'])
    return s


def poate_merge(s):
    return all(stare == 'success' for stare, _ in s.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('titlu', nargs='?')
    ap.add_argument('descriere', nargs='?')
    ap.add_argument('--pr', type=int)
    ap.add_argument('--doar-pr', action='store_true')
    ap.add_argument('--aprobat', metavar='CITAT')
    arg = ap.parse_args()
    t, n = time.time(), arg.pr
    git('fetch', '-q', 'origin', 'main')
    if not n:
        if not arg.titlu:
            ap.error('lipsește titlul')
        ramura = git('branch', '--show-current')
        if ramura in ('', 'main'):
            sys.exit('✗ Publicarea se face dintr-o ramură, nu din main.')
        if git('status', '--porcelain'):
            sys.exit('✗ Există modificări nesalvate.')
        if git('log', '--oneline', 'HEAD..origin/main'):
            sys.exit('✗ În main a apărut ceva nou. Adu-l întâi în ramură și rulează din nou testele.')
        git('push', '-q', '-u', 'origin', f'HEAD:refs/heads/{ramura}')
        deschise = gh(f'repos/{REPO}/pulls?state=open&base=main&head={REPO.split("/")[0]}:{ramura}')
        corp = descriere(pathlib.Path(arg.descriere).read_text(encoding='utf-8') if arg.descriere else arg.titlu)
        n = deschise[0]['number'] if deschise else gh(f'repos/{REPO}/pulls', '-f', f'title={arg.titlu}', '-f', f'head={ramura}', '-f', 'base=main',
                                                     '-f', f'body={corp}')['number']
    print(f'PR {n}: https://github.com/{REPO}/pull/{n}', flush=True)
    sha = gh(f'repos/{REPO}/pulls/{n}')['head']['sha']
    git('fetch', '-q', 'origin', f'pull/{n}/head')
    rez, amprenta = risc.analizeaza('origin/main', sha)
    print(risc.raport(rez, amprenta, scurt=3))
    if arg.aprobat is not None:
        if not amprenta:
            sys.exit('✗ Modificarea e tehnică: nu are nevoie de --aprobat.')
        if not arg.aprobat.strip():
            sys.exit('✗ --aprobat cere cuvintele lui Alex, ca să rămână în PR ce a aprobat.')
        gh(f'repos/{REPO}/issues/{n}/comments', '-f', f'body=Aprob {amprenta}\n\nConsemnat de agent pentru `{sha[:7]}`. Alex a scris în conversație: „{arg.aprobat.strip()}”')
    if arg.doar_pr:
        print('Nu s-a făcut merge.')
        return
    for _ in range(15):  # poarta spune întâi dacă review-ul mai e necesar; așa nu se cere unul degeaba
        if verificari(sha)[poarta.CODEX][1] != 'nu a rulat încă':
            break
        time.sleep(8)
    if verificari(sha)[poarta.CODEX][0] == 'pending':
        # pe Mac rulează Codex CLI; unde nu e instalat, review-ul îl face Codex în GitHub
        aici = shutil.which('codex') and review_codex.CHEIE.exists()
        subprocess.run([sys.executable, str(RAD / 'tools/review_codex.py'), '--pr', str(n), *([] if aici else ['--github'])], cwd=RAD)
        t = time.time()
    limita = time.time() + 15 * 60
    while True:
        s = verificari(sha)
        asteapta = s[VALIDARE][0] == 'pending' or any(d == 'nu a rulat încă' for _, d in s.values())
        # după un review sau o aprobare, GitHub are nevoie de câteva secunde ca să recalculeze poarta
        if poate_merge(s) or any(x[0] == 'failure' for x in s.values()) or time.time() > limita or not asteapta and time.time() > t + 120:
            break
        time.sleep(8)
    for k, (stare, d) in s.items():
        print(f'{"✓" if stare == "success" else "✗"} {k}: {d}')
    if not poate_merge(s):
        sys.exit(f'✗ PR-ul {n} rămâne deschis. Nimic nu a fost publicat.')
    if gh(f'repos/{REPO}/compare/main...{sha}')['behind_by']:
        sys.exit('✗ În main a apărut ceva nou. Adu-l întâi în ramură; testele și review-ul se reiau pe commitul nou.')
    try:
        unit = gh(f'repos/{REPO}/pulls/{n}/merge', '-X', 'PUT', '-f', 'merge_method=squash', '-f', f'sha={sha}')['sha']
    except RuntimeError as e:
        sys.exit(f'✗ GitHub a refuzat merge-ul: {e}')
    print(f'PR {n} unit: {unit[:7]}', flush=True)
    limita, rez = time.time() + 600, None
    while time.time() < limita and not rez:
        time.sleep(6)
        rez = next((x['conclusion'] for x in gh(f'repos/{REPO}/actions/runs?head_sha={unit}')['workflow_runs'] if x['name'] == 'Publicare site' and x['status'] == 'completed'), None)
    print(('✓ Live și verificat' if rez == 'success' else f'✗ Publicarea nu s-a terminat cu bine: {rez or "neterminată"}') + f' ({time.time() - t:.0f} s)')
    sys.exit(0 if rez == 'success' else 1)


if __name__ == '__main__':
    try:
        main()
    except RuntimeError as e:
        sys.exit(f'✗ {e}')
