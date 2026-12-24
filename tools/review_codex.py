"""Cere un review independent de la Codex CLI (ChatGPT), doar în citire. Vezi tools/REVIEW-CODEX.md.

    python3 tools/review_codex.py                      modificările față de origin/main
    python3 tools/review_codex.py --text ciorna.txt    un text (postare, articol)
    python3 tools/review_codex.py --imagine poza.png   adaugă o imagine (se poate repeta)

Iese cu 0 dacă review-ul a rulat (chiar dacă are observații), 1 dacă nu a putut rula, 2 dacă nu e nimic de verificat.
"""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile

RAD = pathlib.Path(__file__).resolve().parent.parent
MAX = 250_000  # caractere de diferențe trimise direct; restul îl citește Codex din fișiere


def git(*a):
    r = subprocess.run(['git', *a], cwd=RAD, capture_output=True, text=True, encoding='utf-8')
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


ap = argparse.ArgumentParser()
ap.add_argument('--text', help='fișier text de verificat, în locul modificărilor din git')
ap.add_argument('--imagine', action='append', default=[], help='imagine de verificat')
arg = ap.parse_args()

prompt = re.search(r'<!--PROMPT-START-->\n(.*?)<!--PROMPT-END-->', (RAD / 'tools/REVIEW-CODEX.md').read_text(encoding='utf-8'), re.S)[1]
if arg.text:
    prompt += '\nDe verificat: textul de mai jos, scris pentru publicare.\n\n<text>\n' + pathlib.Path(arg.text).read_text(encoding='utf-8') + '\n</text>\n'
else:
    baza = git('merge-base', 'origin/main', 'HEAD').strip()
    dif = fara_versiuni(git('diff', baza))
    noi = [f for f in git('ls-files', '--others', '--exclude-standard').split('\n') if f]
    if not dif.strip() and not noi and not arg.imagine:
        print('Nimic de verificat: nicio modificare față de origin/main.')
        sys.exit(2)
    if len(dif) > MAX:
        dif = dif[:MAX] + f'\n[diferențele sunt tăiate aici; vezi restul cu: git diff {baza}]\n'
    prompt += '\nDe verificat: modificările de mai jos (schimbările de ?v= sunt omise).\n\n<diff>\n' + dif + '\n</diff>\n'
    if noi:
        prompt += '\nFișiere noi, necuprinse mai sus; citește-le pe cele care țin de modificare:\n' + '\n'.join('- ' + f for f in noi) + '\n'

codex = shutil.which('codex')
if not codex:
    sys.exit('✗ Codex CLI nu e instalat. Review-ul NU a rulat.')
if subprocess.run([codex, 'login', 'status'], capture_output=True).returncode:
    sys.exit('✗ Codex nu e autentificat. Alex rulează singur: codex login. Review-ul NU a rulat.')

with tempfile.TemporaryDirectory() as d:
    rez = pathlib.Path(d) / 'review.md'
    cmd = [codex, 'exec', '--sandbox', 'read-only', '--web-search', 'live', '--ephemeral', '--color', 'never', '-C', str(RAD), '-o', str(rez)]
    for i in arg.imagine:
        cmd += ['--image', str(pathlib.Path(i).resolve())]
    print('Codex verifică… poate dura câteva minute.', flush=True)
    try:
        r = subprocess.run(cmd + ['-'], input=prompt, text=True, encoding='utf-8', capture_output=True, timeout=1500)
    except subprocess.TimeoutExpired:
        sys.exit('✗ Codex nu a răspuns în 25 de minute. Review-ul NU e complet.')
    text = rez.read_text(encoding='utf-8').strip() if rez.exists() else ''
    if r.returncode or not text:
        sys.exit('✗ Review-ul NU a rulat (limită atinsă, conexiune sau versiune veche de Codex):\n' + (r.stderr or r.stdout)[-1500:])
print('\n=== Review Codex ===\n' + text)
