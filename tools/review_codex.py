"""Cere un review independent de la Codex CLI (ChatGPT), doar în citire. Vezi tools/REVIEW-CODEX.md.

    python3 tools/review_codex.py --pr 101             review pe ultimul commit al PR-ului; rezultatul semnat ajunge în PR
    python3 tools/review_codex.py --pr 101 --github    cere review-ul lui Codex din GitHub și așteaptă rezultatul (merge și din cloud)
    python3 tools/review_codex.py                      review de lucru, pe modificările față de origin/main (nu deschide poarta)
    python3 tools/review_codex.py --text ciorna.txt    un text (postare, articol)
    python3 tools/review_codex.py --imagine poza.png   adaugă o imagine (se poate repeta)
    python3 tools/review_codex.py --cheie              face o singură dată cheia de semnat și arată linia publică

Iese cu 0 la PASS (sau când review-ul de lucru a rulat), 3 la FAIL, 2 dacă nu e nimic de verificat, 1 dacă nu a putut rula.
Folosește abonamentul ChatGPT din Codex CLI. Refuză să ruleze cu o cheie API plătită.
"""
import argparse, datetime, json, os, pathlib, re, secrets, shutil, subprocess, sys, tempfile, time

import poarta

RAD = pathlib.Path(__file__).resolve().parent.parent
MAX = 250_000  # caractere de diferențe trimise direct; restul îl citește Codex din fișiere
CHEIE = pathlib.Path(os.environ.get('BP_CHEIE_CODEX') or pathlib.Path.home() / '.config/brateprietene/codex_ed25519')
SIR, INTREG = {'type': 'string'}, {'type': 'integer'}
SCHEMA = {
    'type': 'object', 'additionalProperties': False, 'required': ['cod_control', 'verdict', 'probleme', 'neverificat'],
    'properties': {
        'cod_control': SIR, 'verdict': {'type': 'string', 'enum': ['PASS', 'FAIL']}, 'neverificat': {'type': 'array', 'items': SIR},
        'probleme': {'type': 'array', 'items': {
            'type': 'object', 'additionalProperties': False,
            'required': ['gravitate', 'adusa_de_modificare', 'fisier', 'linie', 'descriere', 'corectura', 'siguranta'],
            'properties': {'gravitate': {'type': 'string', 'enum': ['GRAVĂ', 'MEDIE', 'MICĂ']}, 'adusa_de_modificare': {'type': 'boolean'}, 'fisier': SIR,
                           'linie': INTREG, 'descriere': SIR, 'corectura': SIR, 'siguranta': {'type': 'string', 'enum': ['mare', 'medie', 'mică']}}}}}}


def git(*a, rad=RAD):
    r = subprocess.run(['git', *a], cwd=rad, capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        sys.exit(f'✗ git {a[0]}: {r.stderr.strip()}')
    return r.stdout


def fara_versiuni(dif):
    """Scoate bucățile în care s-a schimbat doar ?v=… (versiunea fișierelor)."""
    out = []
    for fis in re.split(r'(?m)^(?=diff --git )', dif):
        if not fis.strip():
            continue
        cap, *buc = re.split(r'(?m)^(?=@@ )', fis)
        pastrate = []
        for b in buc:
            n = lambda s: [re.sub(r'\?v=\d+', '?v=', l[1:]) for l in b.split('\n')[1:] if l.startswith(s)]
            if n('-') != n('+'):
                pastrate.append(b)
        if pastrate or not buc:
            out.append(cap + ''.join(pastrate))
    return ''.join(out)


def interpreteaza(text, cod):
    """Răspunsul lui Codex, verificat. Întoarce (verdict, date) sau oprește: un răspuns neclar nu e PASS."""
    try:
        d = json.loads(text)
    except ValueError:
        raise ValueError('răspunsul nu e JSON')
    if not isinstance(d, dict) or set(d) != set(SCHEMA['required']) or d['verdict'] not in ('PASS', 'FAIL') \
            or not isinstance(d['probleme'], list) or not isinstance(d['neverificat'], list):
        raise ValueError('răspunsul nu respectă formatul')
    camp = set(SCHEMA['properties']['probleme']['items']['required'])
    if any(not isinstance(p, dict) or set(p) != camp or p['gravitate'] not in ('GRAVĂ', 'MEDIE', 'MICĂ') or not isinstance(p['adusa_de_modificare'], bool)
           for p in d['probleme']):
        raise ValueError('o problemă nu respectă formatul')
    if d['cod_control'] != cod:
        raise ValueError('codul de control nu e cel trimis')
    grave = any(p['gravitate'] == 'GRAVĂ' and p['adusa_de_modificare'] for p in d['probleme'])
    if grave != (d['verdict'] == 'FAIL'):
        raise ValueError('verdictul nu se potrivește cu problemele raportate')
    return d['verdict'], d


def afiseaza(d):
    l = [f'- {p["gravitate"]}{"" if p["adusa_de_modificare"] else " (exista deja)"} · `{p["fisier"]}:{p["linie"]}` · {p["descriere"]} → {p["corectura"]} '
         f'(siguranță {p["siguranta"]})' for p in d['probleme']] or ['Nicio problemă găsită.']
    return '\n'.join(l + ['', 'Neverificat: ' + ('; '.join(d['neverificat']) or 'nimic menționat')])


def codex_gata():
    codex = shutil.which('codex')
    if not codex:
        sys.exit('✗ Codex CLI nu e instalat aici. Review-ul NU a rulat, PR-ul rămâne deschis.')
    if os.environ.get('CODEX_API_KEY') or os.environ.get('OPENAI_API_KEY'):
        sys.exit('✗ E setată o cheie API OpenAI (plătită). Scoate CODEX_API_KEY / OPENAI_API_KEY și reia. Review-ul NU a rulat.')
    s = subprocess.run([codex, 'login', 'status'], capture_output=True, text=True)
    if s.returncode:
        sys.exit('✗ Codex nu e autentificat. Alex rulează singur: codex login. Review-ul NU a rulat.')
    if re.search(r'api key', s.stdout + s.stderr, re.I):
        sys.exit('✗ Codex e autentificat cu o cheie API plătită, nu cu abonamentul ChatGPT. Review-ul NU a rulat.')
    return codex


def ruleaza(codex, prompt, rad, imagini, cod):
    with tempfile.TemporaryDirectory() as d:
        rez, sch = pathlib.Path(d) / 'review.json', pathlib.Path(d) / 'schema.json'
        sch.write_text(json.dumps(SCHEMA), encoding='utf-8')
        cmd = [codex, 'exec', '--sandbox', 'read-only', '--web-search', 'live', '--ephemeral', '--color', 'never', '-C', str(rad),
               '--output-schema', str(sch), '-o', str(rez)]
        for i in imagini:
            cmd += ['--image', str(pathlib.Path(i).resolve())]
        print('Codex verifică… poate dura câteva minute.', flush=True)
        try:
            r = subprocess.run(cmd + ['-'], input=prompt, text=True, encoding='utf-8', capture_output=True, timeout=1500)
        except subprocess.TimeoutExpired:
            sys.exit('✗ Codex nu a răspuns în 25 de minute. Review-ul NU e complet.')
        text = rez.read_text(encoding='utf-8').strip() if rez.exists() else ''
        if r.returncode or not text:
            sys.exit('✗ Review-ul NU a rulat (limită atinsă, conexiune sau versiune veche de Codex):\n' + (r.stderr or r.stdout)[-1500:])
    try:
        return interpreteaza(text, cod)
    except ValueError as e:
        sys.exit(f'✗ Review-ul NU e valabil: {e}. Nu se consideră PASS.\n{text[-1500:]}')


def prompt_de_baza(rad, cod):
    p = re.search(r'<!--PROMPT-START-->\n(.*?)<!--PROMPT-END-->', (rad / 'tools/REVIEW-CODEX.md').read_text(encoding='utf-8'), re.S)[1]
    return p + ('\nRăspunsul e JSON, în formatul cerut. Verdictul e FAIL dacă modificarea aduce cel puțin o problemă GRAVĂ, altfel PASS. '
                'Problemele care existau deja nu schimbă verdictul. Ce nu ai putut verifica se scrie la `neverificat`.\n'
                f'La `cod_control` pune exact: {cod}\n')


def diferente(baza, sha, rad):
    dif = fara_versiuni(git('diff', baza, *([sha] if sha else []), rad=rad))
    if len(dif) > MAX:
        dif = dif[:MAX] + f'\n[diferențele sunt tăiate aici; vezi restul cu: git diff {baza} {sha or ""}]\n'
    return dif


def review_pr(n, imagini, acord=None):
    """Review pe o copie curată a commitului din PR, apoi record semnat, pus în PR ca un comentariu."""
    if not CHEIE.exists():
        sys.exit(f'✗ Lipsește cheia de semnat ({CHEIE}). Rulează întâi: python3 tools/review_codex.py --cheie')
    codex = codex_gata()
    peste_limita(n, acord)
    R = f'repos/{poarta.REPO}'
    sha = poarta.gh(f'{R}/pulls/{n}')['head']['sha']
    git('fetch', '-q', 'origin', 'main', f'pull/{n}/head')
    baza = git('merge-base', 'origin/main', sha).strip()
    dif = diferente(baza, sha, RAD)
    if not dif.strip():
        print('Doar versiuni ?v= schimbate; review-ul rulează oricum, ca să existe dovada.')
    cod = secrets.token_hex(8)
    with tempfile.TemporaryDirectory() as d:
        copie = pathlib.Path(d) / 'pr'
        git('worktree', 'add', '-q', '--detach', str(copie), sha)
        try:
            # promptul vine din main: un PR nu își poate schimba singur regulile de review
            verdict, r = ruleaza(codex, prompt_de_baza(reguli_din_main(d), cod) + f'\nDe verificat: PR {n}, commitul {sha}, față de {baza} '
                                 '(schimbările de ?v= sunt omise).\n\n<diff>\n' + dif + '\n</diff>\n', copie, imagini, cod)
        finally:
            git('worktree', 'remove', '--force', str(copie))
    if poarta.gh(f'{R}/pulls/{n}')['head']['sha'] != sha:
        sys.exit('✗ În PR a apărut un commit nou în timpul review-ului. Reia-l.')
    nr = lambda g: sum(p['gravitate'] == g and p['adusa_de_modificare'] for p in r['probleme'])
    record = {'v': 1, 'repo': poarta.REPO, 'pr': n, 'sha': sha, 'baza': baza, 'verdict': verdict, 'grave': nr('GRAVĂ'), 'medii': nr('MEDIE'), 'mici': nr('MICĂ'),
              'neverificat': len(r['neverificat']), 'codex': subprocess.run([codex, '--version'], capture_output=True, text=True).stdout.strip()[:40],
              'data': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
    corp = poarta.semneaza(record, CHEIE) + f'\n**Review Codex: {verdict}** pentru `{sha}`\n\n' + afiseaza(r) \
        + '\n\nReview tehnic făcut de un AI. Nu e revizie medicală, juridică sau contabilă.'
    poarta.gh(f'{R}/issues/{n}/comments', '-f', f'body={corp}')
    print(f'\n=== Review Codex: {verdict} pentru {sha[:7]} ===\n' + afiseaza(r))
    sys.exit(0 if verdict == 'PASS' else 3)


def rezultat_github(n, sha, dupa):
    """(stare, text) puse de poartă după ce Codex din GitHub și-a scris rezultatul la cererea făcută la `dupa`; altfel None."""
    R = f'repos/{poarta.REPO}'
    raspuns = max((c['updated_at'] for c in poarta.toate(f'{R}/issues/{n}/comments')
                   if c['user']['login'] == f'{poarta.CODEX_BOT}[bot]' and c['updated_at'] >= dupa), default=None)
    if not raspuns:
        return None
    x = next((x for x in poarta.toate(f'{R}/commits/{sha}/statuses')  # cele mai noi primele
              if x['context'] == poarta.CODEX and (x.get('creator') or {}).get('login') == poarta.BOT), None)
    return (x['state'], x['description']) if x and x['created_at'] >= raspuns else ('pending', 'Codex a scris în PR, dar poarta nu are încă un rezultat.')


def peste_limita(n, acord):
    """Cel mult două review-uri la un PR, pe Mac și în GitHub la un loc (regula lui Alex, 28 decembrie 2026)."""
    com = poarta.toate(f'repos/{poarta.REPO}/issues/{n}/comments')
    facute = sum(bool(poarta.RECORD.search(c.get('body') or '')) or (c.get('body') or '').startswith('@codex review') for c in com)
    if facute >= 2 and not (acord or '').strip():
        sys.exit(f'✗ PR-ul {n} are deja {facute} review-uri. Oprește-te, spune-i lui Alex ce a rămas și întreabă-l. Dacă e de acord cu încă unul: --acord "cuvintele lui".')
    if facute >= 2:
        poarta.gh(f'repos/{poarta.REPO}/issues/{n}/comments', '-f', f'body=Încă un review Codex, peste limita de două. Alex a scris în conversație: „{acord.strip()}”')


def cere_in_github(n, minute=25, acord=None):
    """Cere în PR review-ul lui Codex din GitHub pentru ultimul commit și așteaptă până când poarta are un rezultat."""
    R = f'repos/{poarta.REPO}'
    sha = poarta.gh(f'{R}/pulls/{n}')['head']['sha']
    semn = f'<!-- cere-codex:{sha} -->'
    prag = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minute)).strftime('%Y-%m-%dT%H:%M:%SZ')
    cerut = max((c['created_at'] for c in poarta.toate(f'{R}/issues/{n}/comments') if semn in (c.get('body') or '') and c['created_at'] > prag), default=None)
    # o cerere aflată în curs nu se dublează: fiecare review consumă din limita planului
    if not cerut or (rezultat_github(n, sha, cerut) or ('pending',))[0] != 'pending':
        peste_limita(n, acord)
        cerut = poarta.gh(f'{R}/issues/{n}/comments', '-f', f'body=@codex review\n\n{semn}')['created_at']
    print(f'Codex verifică în GitHub commitul {sha[:7]}… poate dura câteva minute.', flush=True)
    limita, rez = time.time() + minute * 60, None
    while time.time() < limita:
        time.sleep(20)
        if poarta.gh(f'{R}/pulls/{n}')['head']['sha'] != sha:
            sys.exit('✗ În PR a apărut un commit nou în timpul review-ului. Reia-l.')
        rez = rezultat_github(n, sha, cerut)
        if rez and rez[0] != 'pending':
            print(f'\n=== Review Codex în GitHub: {"PASS" if rez[0] == "success" else "FAIL"} ===\n{rez[1]}\nhttps://github.com/{poarta.REPO}/pull/{n}')
            sys.exit(0 if rez[0] == 'success' else 3)
    sys.exit(f'✗ Review-ul NU are rezultat după {minute} minute; PR-ul {n} rămâne deschis. ' + (
        f'Codex a răspuns în PR: citește ce spune (de exemplu limita planului atinsă). Poarta: {rez[1]}' if rez else
        'Codex nu a răspuns: repository-ul nu e conectat în ChatGPT sau serviciul nu merge. Rămâne review-ul de pe Mac.'))


def reguli_din_main(d):
    """tools/REVIEW-CODEX.md din origin/main, scris într-un dosar temporar."""
    p = pathlib.Path(d) / 'main'
    (p / 'tools').mkdir(parents=True)
    (p / 'tools/REVIEW-CODEX.md').write_text(git('show', 'origin/main:tools/REVIEW-CODEX.md'), encoding='utf-8')
    return p


def fa_cheia():
    if not CHEIE.exists():
        CHEIE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-C', 'review-codex', '-f', str(CHEIE)], check=True)
    tip, pub = CHEIE.with_name(CHEIE.name + '.pub').read_text().split()[:2]
    print(f'Cheia privată rămâne aici: {CHEIE}. Nu o copia, nu o trimite nimănui, nu o pune în repository.\n'
          f'În .github/semnatari-codex se adaugă linia publică:\n\n{poarta.IDENTITATE} namespaces="{poarta.SPATIU}" {tip} {pub}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pr', type=int, help='numărul PR-ului; rezultatul semnat ajunge în PR')
    ap.add_argument('--github', action='store_true', help='împreună cu --pr: review-ul îl face Codex în GitHub, nu pe acest calculator')
    ap.add_argument('--acord', metavar='CITAT', help='cuvintele lui Alex, pentru al treilea review la același PR')
    ap.add_argument('--cheie', action='store_true', help='face cheia de semnat și arată linia publică')
    ap.add_argument('--text', help='fișier text de verificat, în locul modificărilor din git')
    ap.add_argument('--imagine', action='append', default=[], help='imagine de verificat')
    arg = ap.parse_args()
    if arg.cheie:
        return fa_cheia()
    if arg.github:
        return cere_in_github(arg.pr, acord=arg.acord) if arg.pr else ap.error('--github cere și --pr')
    if arg.pr:
        return review_pr(arg.pr, arg.imagine, arg.acord)
    cod = secrets.token_hex(8)
    prompt = prompt_de_baza(RAD, cod)
    if arg.text:
        prompt += '\nDe verificat: textul de mai jos, scris pentru publicare.\n\n<text>\n' + pathlib.Path(arg.text).read_text(encoding='utf-8') + '\n</text>\n'
    else:
        dif = diferente(git('merge-base', 'origin/main', 'HEAD').strip(), None, RAD)
        noi = [f for f in git('ls-files', '--others', '--exclude-standard').split('\n') if f]
        if not dif.strip() and not noi and not arg.imagine:
            print('Nimic de verificat: nicio modificare față de origin/main.')
            sys.exit(2)
        prompt += '\nDe verificat: modificările de mai jos (schimbările de ?v= sunt omise).\n\n<diff>\n' + dif + '\n</diff>\n'
        if noi:
            prompt += '\nFișiere noi, necuprinse mai sus; citește-le pe cele care țin de modificare:\n' + '\n'.join('- ' + f for f in noi) + '\n'
    verdict, r = ruleaza(codex_gata(), prompt, RAD, arg.imagine, cod)
    print(f'\n=== Review Codex de lucru: {verdict} (nu deschide poarta; pentru PR: --pr N) ===\n' + afiseaza(r))


if __name__ == '__main__':
    main()
