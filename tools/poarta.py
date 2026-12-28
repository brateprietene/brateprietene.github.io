#!/usr/bin/env python3
"""Poarta de publicare: spune dacă un PR are review Codex PASS pe ultimul commit și aprobarea lui Alex, când e nevoie.

    python3 tools/poarta.py --pr 101            arată starea
    python3 tools/poarta.py --pr 101 --scrie    o scrie ca status pe commit (numai din GitHub Actions, vezi poarta.yml)

Două statusuri, legate de SHA-ul exact al ultimului commit:
  poarta/codex      review Codex PASS, semnat cu o cheie din .github/semnatari-codex. Un commit nou nu are semnătură.
  poarta/aprobare   modificarea e tehnică (tools/risc.py) sau Alex a scris în PR „Aprob <amprenta>”.

În GitHub rulează mereu codul de pe main, niciodată cel din PR. Dacă lipsește ceva, poarta rămâne închisă.
Fără API plătit: semnătura se face cu ssh-keygen, pe calculatorul unde a rulat Codex.
"""
import argparse, base64, json, os, pathlib, re, subprocess, sys, tempfile

import risc

REPO = 'brateprietene/brateprietene.github.io'
PROPRIETAR = REPO.split('/')[0]
SEMNATARI = pathlib.Path(__file__).resolve().parent.parent / '.github/semnatari-codex'
IDENTITATE, SPATIU = 'codex', 'brateprietene-codex'
CODEX, APROBARE = 'poarta/codex', 'poarta/aprobare'
BOT = 'github-actions[bot]'
RECORD = re.compile(r'^<!-- review-codex:v1:([A-Za-z0-9+/=]+):([A-Za-z0-9+/=]+) -->', re.M)
CAMPURI = {'v', 'repo', 'pr', 'sha', 'baza', 'verdict', 'grave', 'medii', 'mici', 'neverificat', 'codex', 'data'}


def gh(cale, *a):
    x = subprocess.run(['gh', 'api', cale, *a], capture_output=True, text=True, encoding='utf-8')
    if x.returncode:
        raise RuntimeError(f'gh api {cale}: {(x.stderr or x.stdout).strip()[-300:]}')
    return json.loads(x.stdout) if x.stdout.strip() else None


def toate(cale):
    out, n = [], 1
    while True:
        p = gh(f'{cale}{"&" if "?" in cale else "?"}per_page=100&page={n}')
        out += p
        if len(p) < 100:
            return out
        n += 1


# ---------- dovada review-ului ----------
def semneaza(record, cheie):
    """Comentariul care dovedește review-ul: record JSON și semnătura SSH, ambele în base64."""
    date = json.dumps(record, ensure_ascii=False, sort_keys=True).encode()
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'record'
        f.write_bytes(date)
        x = subprocess.run(['ssh-keygen', '-q', '-Y', 'sign', '-f', str(cheie), '-n', SPATIU, str(f)], capture_output=True, text=True)
        if x.returncode:
            sys.exit(f'✗ Semnătura nu s-a putut face: {x.stderr.strip()}')
        semn = (pathlib.Path(d) / 'record.sig').read_bytes()
    return f'<!-- review-codex:v1:{base64.b64encode(date).decode()}:{base64.b64encode(semn).decode()} -->'


def are_semnatari(fisier):
    f = pathlib.Path(fisier)
    return f.exists() and any(l.strip() and not l.startswith('#') for l in f.read_text(encoding='utf-8').splitlines())


def verifica_semnatura(date, semn, fisier):
    with tempfile.TemporaryDirectory() as d:
        s = pathlib.Path(d) / 'sig'
        s.write_bytes(semn)
        return subprocess.run(['ssh-keygen', '-Y', 'verify', '-f', str(fisier), '-I', IDENTITATE, '-n', SPATIU, '-s', str(s)],
                              input=date, capture_output=True).returncode == 0


def recorduri(comentarii, pr, fisier):
    """Recordurile cu semnătură validă pentru acest PR, cele mai noi la sfârșit. Restul se ignoră."""
    out = []
    for c in comentarii:
        for m in RECORD.finditer(c.get('body') or ''):
            try:
                date, semn = (base64.b64decode(x, validate=True) for x in m.groups())
                r = json.loads(date)
            except ValueError:
                continue
            if isinstance(r, dict) and set(r) == CAMPURI and r['v'] == 1 and r['repo'] == REPO and r['pr'] == pr and verifica_semnatura(date, semn, fisier):
                out.append(r)
    return sorted(out, key=lambda r: r['data'])


def stare_codex(comentarii, pr, sha, fisier=SEMNATARI):
    if not are_semnatari(fisier):
        return 'failure', 'Cheia Codex nu e configurată (.github/semnatari-codex). PR-ul rămâne deschis.'
    toate_r = recorduri(comentarii, pr, fisier)
    r = [x for x in toate_r if x['sha'] == sha]
    if not r:
        return 'pending', ('Review-ul Codex e pentru un commit mai vechi: ' + toate_r[-1]['sha'][:7] + '. Trebuie reluat.' if toate_r
                           else 'Lipsește review-ul Codex pentru acest commit.')
    u = r[-1]
    if u['verdict'] == 'PASS' and u['grave'] == 0:
        return 'success', f'Codex PASS pe {sha[:7]}: {u["medii"]} medii, {u["mici"]} mici.'
    return 'failure', f'Codex FAIL pe {sha[:7]}: {u["grave"]} probleme grave.'


# ---------- aprobarea lui Alex ----------
def stare_aprobare(rez, amprenta, comentarii):
    if amprenta is None:
        return 'success', 'Modificare tehnică: nu cere aprobarea lui Alex.'
    for c in comentarii:
        prim = (c.get('body') or '').strip().split('\n')[0].strip()
        if re.fullmatch(rf'aprob {amprenta}\.?', prim, re.I) and c['user']['login'] == PROPRIETAR and c.get('author_association') == 'OWNER':
            return 'success', f'Aprobat: {amprenta}.'
    fel = ', '.join(dict.fromkeys(k for x in rez if x['aprobare'] for k in x['categorii']))
    return 'pending', f'Aprobarea lui Alex ({fel[:60]}): scrie în PR „Aprob {amprenta}”.'


def pr_pentru(sha):
    """Numărul PR-ului deschis către main al cărui ultim commit e sha, sau 0."""
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        sys.exit('✗ Lipsește --pr sau un --sha complet.')
    return next((p['number'] for p in toate(f'repos/{REPO}/pulls?state=open&base=main') if p['head']['sha'] == sha), 0)


def evalueaza(n):
    pr = gh(f'repos/{REPO}/pulls/{n}')
    sha = pr['head']['sha']
    if pr['base']['ref'] != 'main' or pr['state'] != 'open':
        sys.exit(f'PR {n} nu e deschis către main.')
    risc.git('fetch', '-q', 'origin', 'main', f'pull/{n}/head')  # doar obiectele git; nimic din PR nu se execută
    com = toate(f'repos/{REPO}/issues/{n}/comments')
    rez, amprenta = risc.analizeaza('origin/main', sha)
    return sha, {CODEX: stare_codex(com, n, sha), APROBARE: stare_aprobare(rez, amprenta, com)}, risc.raport(rez, amprenta)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pr', type=int, default=0)
    ap.add_argument('--sha', default='', help='caută PR-ul deschis al cărui ultim commit e acesta')
    ap.add_argument('--scrie', action='store_true')
    arg = ap.parse_args()
    if arg.scrie and os.environ.get('GITHUB_ACTIONS') != 'true':
        sys.exit('✗ Statusurile le scrie numai GitHub Actions (poarta.yml): cele scrise de altcineva nu sunt luate în seamă.')
    try:
        n = arg.pr or pr_pentru(arg.sha)
        if not n:
            print('Niciun PR deschis către main nu are acest ultim commit. Nimic de verificat.')
            sys.exit(0)
        sha, stari, text = evalueaza(n)
        for ctx, (stare, descriere) in stari.items():
            print(f'{ctx}: {stare} – {descriere}')
            if arg.scrie:
                gh(f'repos/{REPO}/statuses/{sha}', '-f', f'state={stare}', '-f', f'context={ctx}', '-f', f'description={descriere[:140]}')
    except RuntimeError as e:
        sys.exit(f'✗ {e}')
    print('\n' + text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8').write('\n'.join(f'- `{k}`: {a}. {b}' for k, (a, b) in stari.items()) + '\n\n' + text + '\n')
