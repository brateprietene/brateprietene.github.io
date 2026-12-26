"""Comun pentru uneltele care deschid paginile în browser (teste, generatoare).

GATA: pagina e gata când s-a încărcat, toate cererile fetch() s-au terminat și răspunsurile au fost citite.
E mai rapid și mai sigur decât „networkidle”, care așteaptă mereu încă 500 ms.
"""
import os

RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Numără cererile fetch() și citirea răspunsurilor (json, text)
NUMARA = """(() => {
  const s = window.__cereri = { n: 0, t: performance.now() };
  const urm = (f) => function (...a) {
    s.n++;
    const gata = () => { s.n--; s.t = performance.now(); };
    const r = f.apply(this, a);
    r.then(gata, gata);
    return r;
  };
  window.fetch = urm(window.fetch);
  for (const k of ['json', 'text']) Response.prototype[k] = urm(Response.prototype[k]);
})()"""
GATA = "() => document.readyState === 'complete' && window.__cereri && !window.__cereri.n && performance.now() - window.__cereri.t > 60"


def lansare():
    """PW_CANAL=chrome folosește browserul deja instalat pe mașină (GitHub Actions), fără să mai descarce altul."""
    c = os.environ.get('PW_CANAL')
    return {'channel': c} if c else {}


def gata(p):
    p.wait_for_function(GATA, polling=20)


async def gata_async(p):
    await p.wait_for_function(GATA, polling=20)
