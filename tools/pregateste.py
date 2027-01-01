"""Pregătește site-ul pentru publicare, într-o singură comandă (Mac, Linux).

    python3 tools/pregateste.py            regenerează, actualizează versiunile fișierelor, validează
    python3 tools/pregateste.py --teste    la fel, plus testele complete, în paralel (cam un minut)

Nu face commit și nu publică. Se oprește la prima eroare.
"""
import datetime, pathlib, re, subprocess, sys, time, urllib.request

RAD = pathlib.Path(__file__).resolve().parent.parent
PORT = 8767  # generatoarele folosesc acest port


def raspunde():
    try:
        return urllib.request.urlopen(f'http://127.0.0.1:{PORT}/', timeout=2).status == 200
    except OSError:
        return False


def ruleaza(nume, *arg):
    t = time.time()
    if subprocess.run([sys.executable, f'tools/{nume}', *arg], cwd=RAD).returncode:
        sys.exit(f'✗ {nume} a găsit o problemă. Nimic nu a fost publicat.')
    print(f'→ {nume} ({time.time() - t:.1f} s)', flush=True)


def versiuni():
    v = datetime.datetime.now().strftime('%Y%m%d%H%M')
    pagini = subprocess.run(['git', 'ls-files', '*.html'], cwd=RAD, capture_output=True, text=True, check=True).stdout.split('\n')
    for p in filter(None, pagini):
        f = RAD / p
        if not f.exists():
            continue
        vechi = f.read_text(encoding='utf-8')
        nou = re.sub(r'\?v=\d+', f'?v={v}', vechi)
        if nou != vechi:
            f.write_text(nou, encoding='utf-8')
    print(f'→ versiunea fișierelor: {v}', flush=True)


srv = None
if not raspunde():
    srv = subprocess.Popen([sys.executable, 'tools/server.py', str(PORT)], cwd=RAD)
    for _ in range(40):
        if raspunde():
            break
        time.sleep(.25)
    else:
        srv.terminate()
        sys.exit('✗ Serverul local nu a pornit.')
try:
    for g in ('dimensiuni.py', 'antet_subsol.py', 'articole.py', 'date_statice.py', 'prerender.py', 'cautare.py'):
        ruleaza(g)
    versiuni()
    for g in ('csp.py', 'validate.py', 'limbi.py'):
        ruleaza(g)
    if '--teste' in sys.argv:
        ruleaza('test_e2e.py')
finally:
    if srv:
        srv.terminate()
print('✓ Gata de commit.')
