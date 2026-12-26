#!/usr/bin/env python3
"""Micșorează CSS-ul și scripturile proprii din folderul publicat (fără comentarii și spații). Rulează la publicare:
    pip install --no-deps rjsmin==1.2.4 rcssmin==1.2.1
    python3 tools/minifica.py _site
Repository-ul păstrează fișierele lizibile. Bibliotecile (*.min.js, marked.umd.js) sunt deja mici și rămân neatinse."""
import pathlib, shutil, subprocess, sys
import rcssmin, rjsmin

D = pathlib.Path(sys.argv[1]) / 'assets'
if not (D / 'i18n.js').exists() or (D.parent / 'tools').exists():
    sys.exit('Folderul nu e cel de publicat; nu modific nimic.')
inainte = dupa = 0
for f in sorted([*D.glob('*.js'), *D.glob('*.css')]):
    if f.name.endswith('.min.js') or f.name == 'marked.umd.js':
        continue
    s = f.read_text(encoding='utf-8')
    m = rjsmin.jsmin(s) if f.suffix == '.js' else rcssmin.cssmin(s)
    if len(m) < len(s) * .3:
        sys.exit(f'{f.name}: rezultat suspect de mic')
    f.write_text(m, encoding='utf-8')
    if f.suffix == '.js' and shutil.which('node') and subprocess.run(['node', '--check', str(f)]).returncode:
        sys.exit(f'{f.name}: sintaxă greșită după micșorare')
    inainte += len(s); dupa += len(m)
print(f'{inainte // 1024} KB -> {dupa // 1024} KB')
