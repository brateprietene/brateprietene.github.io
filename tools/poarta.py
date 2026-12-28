#!/usr/bin/env python3
"""Poarta de publicare: spune dacă un PR are review Codex PASS pe ultimul commit și aprobarea lui Alex, când e nevoie.

    python3 tools/poarta.py --pr 101            arată starea
    python3 tools/poarta.py --pr 101 --scrie    o scrie ca status pe commit (numai din GitHub Actions, vezi poarta.yml)

Două statusuri, legate de SHA-ul exact al ultimului commit:
  poarta/codex      review Codex PASS pe acest commit, dovedit într-unul din două feluri:
                    - făcut de Codex în GitHub: starea pe care aplicația lui o scrie în PR, cu SHA-ul complet;
                    - făcut pe Mac: record semnat cu o cheie din .github/semnatari-codex.
  poarta/aprobare   modificarea e tehnică (tools/risc.py) sau Alex a scris în PR „Aprob <amprenta>”.

În GitHub rulează mereu codul de pe main, niciodată cel din PR. Dacă lipsește ceva, poarta rămâne închisă.
Fără API plătit: ambele feluri folosesc abonamentul ChatGPT.
"""
import argparse, base64, json, os, pathlib, re, subprocess, sys, tempfile, time

import risc

REPO = 'brateprietene/brateprietene.github.io'
PROPRIETAR = REPO.split('/')[0]
SEMNATARI = pathlib.Path(__file__).resolve().parent.parent / '.github/semnatari-codex'
IDENTITATE, SPATIU = 'codex', 'brateprietene-codex'
CODEX, APROBARE = 'poarta/codex', 'poarta/aprobare'
BOT = 'github-actions[bot]'
RECORD = re.compile(r'^<!-- review-codex:v1:([A-Za-z0-9+/=]+):([A-Za-z0-9+/=]+) -->', re.M)
CODEX_BOT = 'chatgpt-codex-connector'  # aplicația GitHub „ChatGPT Codex Connector”
STARE_BOT = re.compile(r'<!--\s*codex-review-state:v1\s*(\{.*?\})\s*-->', re.S)
OBSERVATIE = '<!-- codex-code-review-finding:v1 -->'
GRAVITATE = re.compile(r'\*\*<sub><sub>!\[P([0-3]) Badge\]\(https://img\.shields\.io/badge/P\1-')  # la începutul observației
PRIMIT = '<!-- codex-review-receipt:v1 -->'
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


def editat_doar_de_codex(c):
    """Adevărat numai dacă nimeni în afară de aplicația Codex nu a modificat comentariul.

    Cine are drept de scriere poate edita comentariul altcuiva, iar autorul afișat rămâne același. De aceea
    se citește istoricul editărilor. Orice nu se poate dovedi (istoric incomplet, editor necunoscut) înseamnă nu.
    """
    x = subprocess.run(['gh', 'api', 'graphql', '-f', f'id={c["node_id"]}', '-f', 'query=query($id: ID!) { node(id: $id) { ... on Comment { '
                        'body author { login __typename } lastEditedAt editor { login __typename } '
                        'userContentEdits(first: 100) { totalCount pageInfo { hasNextPage } nodes { editor { login __typename } } } } } }'],
                       capture_output=True, text=True, encoding='utf-8')
    try:
        n = json.loads(x.stdout)['data']['node']
        e, codex = n['userContentEdits'], {'login': CODEX_BOT, '__typename': 'Bot'}
        if x.returncode or n['author'] != codex or n['body'] != c['body'] or e['pageInfo']['hasNextPage'] is not False or len(e['nodes']) != e['totalCount']:
            return False
        if n['lastEditedAt'] is None:
            return e['totalCount'] == 0
        return n['editor'] == codex and e['totalCount'] > 0 and all(k['editor'] == codex for k in e['nodes'])
    except (ValueError, KeyError, TypeError):
        return False


def e_codex(c):
    return c.get('user', {}).get('login') == f'{CODEX_BOT}[bot]' and c['user'].get('type') == 'Bot'


def observatii_github(comentarii, sha, observatii, reviewuri, neatins):
    """(stare, text) când Codex din GitHub are observații: P0 și P1 deschise închid poarta, P2 și P3 nu.

    Starea lui Codex nu spune gravitatea, deci se citește din eticheta fiecărei observații. Codex numără și observațiile
    din review-urile mai vechi ale PR-ului; una e deschisă cât timp rândul ei nu s-a schimbat (GitHub îi păstrează `line`).
    Ce nu se poate citi sigur se tratează ca grav.
    """
    ajuns = any(e_codex(r) and r.get('commit_id') == sha for r in reviewuri) \
        or any(e_codex(c) and (c.get('body') or '').startswith(PRIMIT) and f'`{sha[:10]}`' in c['body'] for c in comentarii)
    ale_lui = [o for o in observatii if e_codex(o) and not o.get('in_reply_to_id')]
    if not ajuns or not ale_lui:
        return 'pending', f'Codex anunță observații pe {sha[:7]}, dar ele nu au apărut încă în PR.'
    grave = minore = 0
    for o in ale_lui:
        g = GRAVITATE.match(o['body']) if OBSERVATIE in o['body'] else None
        if g and neatins(o) and (g[1] in '23' or o.get('line') is None and o.get('subject_type') != 'file' and o['original_commit_id'] != sha):
            minore += g[1] in '23' and o.get('line') is not None
        else:
            grave += 1
    if grave:
        return 'failure', f'Codex pe {sha[:7]}: {grave} probleme grave (P0/P1) deschise sau necitite. Vezi PR-ul.'
    return 'success', f'Codex PASS pe {sha[:7]}, în GitHub: nimic grav; {minore} observații minore (P2/P3) deschise.'


def stare_codex_github(comentarii, sha, neatins=editat_doar_de_codex, observatii=(), reviewuri=()):
    """Starea scrisă în PR de Codex din GitHub. Formatul nu e documentat de OpenAI: ce nu se recunoaște exact nu deschide poarta."""
    stari = []
    for c in comentarii:
        if not e_codex(c):
            continue
        gasite = STARE_BOT.findall(c.get('body') or '')
        if len(gasite) != 1:
            continue
        try:
            r = json.loads(gasite[0])['code_review']
            if r['commit_sha'] != sha:
                stari.append(('pending', 'Review-ul Codex din GitHub e pentru alt commit. Trebuie cerut din nou.'))
            elif r['status'] != 'completed':
                stari.append(('pending', f'Codex în GitHub, pe {sha[:7]}: încă nu a terminat.'))
            elif not neatins(c):
                stari.append(('pending', 'Nu se poate dovedi că numai Codex a scris comentariul cu rezultatul. Rămâne review-ul de pe Mac.'))
            elif r['has_any_findings'] is False and r['has_unresolved_findings'] is False:
                stari.append(('success', f'Codex PASS pe {sha[:7]}, în GitHub: nicio observație.'))
            elif r['has_any_findings'] is True:
                stari.append(observatii_github(comentarii, sha, observatii, reviewuri, neatins))
        except (ValueError, KeyError, TypeError):
            continue
    return cea_mai_stricta(stari) or ('pending', 'Lipsește review-ul Codex pentru acest commit.')


def cea_mai_stricta(stari):
    """O problemă găsită într-un loc nu e acoperită de un PASS din altul."""
    gata = [s for f in ('failure', 'success') for s in stari if s[0] == f]
    return (gata + [s for s in stari if not s[1].startswith('Lipsește')] + stari + [None])[0]


def stare_codex(comentarii, pr, sha, fisier=SEMNATARI, neatins=editat_doar_de_codex, observatii=(), reviewuri=(), la_fel=lambda vechi, nou: vechi == nou):
    """la_fel(vechi, nou) spune dacă un review făcut pe vechi e valabil pentru nou (risc.aceeasi_modificare)."""
    verificat = next((x for x in sha_verificate(comentarii) if x != sha and la_fel(x, sha)), None)
    return cea_mai_stricta([stare_codex_semnat(comentarii, pr, sha, fisier, la_fel),
                            stare_codex_github(comentarii, verificat if verificat and sha not in sha_verificate(comentarii) else sha, neatins, observatii, reviewuri)])


def sha_verificate(comentarii):
    """SHA-urile din stările scrise de Codex în GitHub (una pe PR, cea a ultimului review)."""
    out = []
    for c in comentarii:
        for t in STARE_BOT.findall(c.get('body') or '') if e_codex(c) else ():
            try:
                x = json.loads(t)['code_review']['commit_sha']
            except (ValueError, KeyError, TypeError):
                continue
            if isinstance(x, str) and re.fullmatch(r'[0-9a-f]{40}', x):
                out.append(x)
    return out


def stare_codex_semnat(comentarii, pr, sha, fisier=SEMNATARI, la_fel=lambda vechi, nou: vechi == nou):
    if not are_semnatari(fisier):
        return 'pending', 'Lipsește review-ul Codex pentru acest commit.'
    toate_r = recorduri(comentarii, pr, fisier)
    r = [x for x in toate_r if la_fel(x['sha'], sha)]
    if not r:
        return 'pending', ('Review-ul Codex e pentru un commit mai vechi: ' + toate_r[-1]['sha'][:7] + '. Trebuie reluat.' if toate_r
                           else 'Lipsește review-ul Codex pentru acest commit.')
    u = r[-1]
    if u['verdict'] == 'PASS' and u['grave'] == 0:
        return 'success', f'Codex PASS pe {u["sha"][:7]}: {u["medii"]} medii, {u["mici"]} mici.' + ('' if u['sha'] == sha else ' Apoi s-a adus doar main.')
    return 'failure', f'Codex FAIL pe {u["sha"][:7]}: {u["grave"]} probleme grave.'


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


def cu_scutire(codex, motiv):
    """Aplică scutirile hotărâte de Alex pe 28 decembrie 2026 (tools/REVIEW-CODEX.md), dovedite de risc.fara_codex.

    Ține loc doar de un review care lipsește. Dacă unul a rulat și a găsit ceva grav, poarta rămâne închisă.
    Testele și aprobarea lui Alex se cer în continuare, separat.
    """
    return ('success', f'Nu cere review Codex: {motiv}.') if motiv and codex[0] == 'pending' else codex


def pr_pentru(sha):
    """Numărul PR-ului deschis către main al cărui ultim commit e sha, sau 0."""
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        sys.exit('✗ Lipsește --pr sau un --sha complet.')
    return next((p['number'] for p in toate(f'repos/{REPO}/pulls?state=open&base=main') if p['head']['sha'] == sha), 0)


def evalueaza(n):
    pr = gh(f'repos/{REPO}/pulls/{n}')
    sha = pr['head']['sha']
    if pr['base']['ref'] != 'main' or pr['state'] != 'open':
        # Se întâmplă când un comentariu ajunge aici imediat după merge: nu e o eroare și nu se scrie niciun status.
        print(f'PR {n} nu e deschis către main: nimic de verificat.')
        sys.exit(0 if pr['state'] != 'open' else 1)
    risc.git('fetch', '-q', 'origin', 'main', f'pull/{n}/head')  # doar obiectele git; nimic din PR nu se execută
    for incercare in range(4):  # observațiile pot apărea la câteva secunde după ce Codex anunță că a terminat
        com, obs, rev = (toate(f'repos/{REPO}/{c}') for c in (f'issues/{n}/comments', f'pulls/{n}/comments', f'pulls/{n}/reviews'))
        codex = stare_codex(com, n, sha, observatii=obs, reviewuri=rev, la_fel=risc.aceeasi_modificare)
        if 'nu au apărut încă' not in codex[1] or incercare == 3:
            break
        time.sleep(15)
    codex = cu_scutire(codex, risc.fara_codex('origin/main', sha))
    rez, amprenta = risc.analizeaza('origin/main', sha)
    return sha, {CODEX: codex, APROBARE: stare_aprobare(rez, amprenta, com)}, risc.raport(rez, amprenta)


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
