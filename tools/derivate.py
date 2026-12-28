#!/usr/bin/env python3
"""Verifică, după tools/pregateste.py, că fișierele generate din commit sunt chiar cele pe care le produc uneltele.

    python3 tools/pregateste.py && python3 tools/derivate.py

Rulează în verificarea fiecărui PR. Așa, un text schimbat de mână într-o pagină generată (de exemplu un articol)
nu trece drept generat. Versiunile ?v=… nu contează. Iese cu 1 dacă ceva diferă.
"""
import pathlib, re, subprocess, sys

RAD = pathlib.Path(__file__).resolve().parent.parent


def diferente(rad=RAD):
    g = lambda *a: subprocess.run(['git', *a], cwd=rad, capture_output=True, check=True).stdout
    fara_v = lambda b: re.sub(rb'\?v=\d+', b'?v=', b)
    rez = [f + ' (nou, lipsește din commit)' for f in g('ls-files', '-z', '--others', '--exclude-standard').decode().split('\0') if f]
    for f in filter(None, g('diff', '--name-only', '-z', 'HEAD').decode().split('\0')):
        p = pathlib.Path(rad) / f
        if not p.exists() or fara_v(p.read_bytes()) != fara_v(g('show', 'HEAD:' + f)):
            rez.append(f)
    return rez


if __name__ == '__main__':
    d = diferente()
    if d:
        sys.exit('✗ Fișierele generate nu sunt la zi în commit. Rulează tools/pregateste.py și adaugă:\n' + '\n'.join('  ' + x for x in d))
    print('✓ Fișierele generate sunt cele din commit.')
