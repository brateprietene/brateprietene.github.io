#!/usr/bin/env python3
"""Verificări rapide ale conținutului, fără server și fără dependențe.

Rulează înainte de fiecare publicare:  python3 tools/validate.py
Iese cu cod 1 dacă găsește ERORI; AVERTISMENTELE nu opresc publicarea.

Ce verifică:
  - content/transparenta.json: câmpuri obligatorii, sume pozitive, date valide și nu din viitor,
    cursuri BNR plauzibile, reconcilierea pe trimestre (fiecare perioadă se închide, soldul final = disponibil = soldurile pe conturi),
    sursele = totalurile din reconciliere, istoricul modificărilor în ro/en/de;
  - copiile statice din index.html și transparenta.html au aceleași cifre ca JSON-ul
    (după o editare în content/ trebuie rulat tools/date_statice.py);
  - content/articole.json: câmpuri obligatorii, slug-uri unice, fiecare articol are pagina generată;
  - assets/i18n.js: fiecare cheie din en există și în de (și invers).
"""
import datetime as dt
import json
import pathlib
import re
import sys

R = pathlib.Path(__file__).resolve().parent.parent
erori, avert = [], []


def e(msg):
    erori.append(msg)


def w(msg):
    avert.append(msg)


def mii(n):
    return f"{round(n):,}".replace(',', '.')


# ---------- transparență ----------
tr = json.loads((R / 'content/transparenta.json').read_text(encoding='utf-8'))
azi = dt.date.today()
for k in ('actualizat', 'curs_data', 'curs_usd', 'curs_eur', 'surse', 'utilizari'):
    if k not in tr:
        e(f'transparenta.json: lipsește „{k}”')
for k in ('actualizat', 'curs_data'):
    v = str(tr.get(k, ''))
    try:
        d = dt.datetime.fromisoformat(v).date()
        if d > azi + dt.timedelta(days=1):
            e(f'transparenta.json: „{k}” ({v}) este în viitor')
        elif (azi - d).days > 45:
            w(f'transparenta.json: „{k}” ({v}) e mai vechi de 45 de zile; raportul lunar s-a actualizat?')
    except ValueError:
        e(f'transparenta.json: „{k}” nu e o dată AAAA-LL-ZZ (sau AAAA-LL-ZZTHH:MM): {v!r}')
for k, (lo, hi) in {'curs_usd': (3.5, 7), 'curs_eur': (4.5, 7)}.items():
    v = tr.get(k)
    if not isinstance(v, (int, float)) or not lo <= v <= hi:
        e(f'transparenta.json: „{k}” = {v!r} pare greșit (aștept între {lo} și {hi} lei)')
for grup in ('surse', 'utilizari'):
    for k, v in (tr.get(grup) or {}).items():
        if not isinstance(v, (int, float)) or v < 0:
            e(f'transparenta.json: {grup}.{k} = {v!r} (trebuie număr ≥ 0, în lei)')
intrari = sum((tr.get('surse') or {}).values())

# reconcilierea pe trimestre: fiecare perioadă se închide, perioadele se leagă, soldul final = disponibil
rc = tr.get('reconciliere') or {}
per = rc.get('perioade') or []
if not per:
    e('transparenta.json: lipsește reconciliere.perioade')
sold = 0.0
tot = {}
for p in per:
    pid = p.get('id', '?')
    if abs(p.get('sold_deschidere', 0) - sold) > 0.01:
        e(f'reconciliere {pid}: soldul de deschidere {p.get("sold_deschidere")} ≠ soldul de închidere anterior {round(sold, 2)}')
    calc = (p.get('sold_deschidere', 0) + sum((p.get('intrari') or {}).values()) - p.get('comisioane', 0)
            - sum((p.get('cheltuieli') or {}).values()) + p.get('diferente_curs', 0))
    if abs(calc - p.get('sold_inchidere', 0)) > 0.01:
        e(f'reconciliere {pid}: deschidere + intrări − comisioane − cheltuieli ± curs = {calc:.2f}, dar soldul de închidere e {p.get("sold_inchidere")}')
    for grup in ('intrari', 'cheltuieli'):
        for k, v in (p.get(grup) or {}).items():
            tot[(grup, k)] = tot.get((grup, k), 0) + v
    sold = p.get('sold_inchidere', 0)
# convenția de semn: toate sumele din perioade sunt pozitive (comisioanele și cheltuielile se scad în formulă);
# diferențele de curs pot avea orice semn. Fără -0.0 și fără text în loc de număr.
_ids = set()
_ant = None
for p in per:
    pid = p.get('id', '?')
    if pid in _ids:
        e(f'reconciliere: perioada {pid} apare de două ori')
    _ids.add(pid)
    try:
        d1, d2 = dt.date.fromisoformat(p.get('de_la', '')), dt.date.fromisoformat(p.get('pana_la', ''))
        if d2 < d1:
            e(f'reconciliere {pid}: pana_la ({d2}) e înainte de de_la ({d1})')
        if _ant and d1 != _ant + dt.timedelta(days=1):
            e(f'reconciliere {pid}: începe pe {d1}, dar perioada anterioară se termină pe {_ant} (goluri sau suprapuneri)')
        _ant = d2
    except (TypeError, ValueError):
        e(f'reconciliere {pid}: de_la / pana_la trebuie să fie date AAAA-LL-ZZ')
    for nume, v in [('comisioane', p.get('comisioane')), ('diferente_curs', p.get('diferente_curs')),
                    ('sold_deschidere', p.get('sold_deschidere')), ('sold_inchidere', p.get('sold_inchidere'))] + \
                   [(f'intrari.{k}', v) for k, v in (p.get('intrari') or {}).items()] + \
                   [(f'cheltuieli.{k}', v) for k, v in (p.get('cheltuieli') or {}).items()]:
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            e(f'reconciliere {pid}: {nume} = {v!r} nu e număr')
            continue
        if nume != 'diferente_curs' and (v < 0 or (v == 0 and str(v).startswith('-'))):
            e(f'reconciliere {pid}: {nume} = {v!r}; convenția e sumă pozitivă (se scade în formulă), fără -0.0')
if per and (rc.get('sold_final') or {}).get('data') and _ant and str(_ant) != rc['sold_final']['data']:
    w(f'reconciliere: ultima perioadă se termină pe {_ant}, soldul pe conturi e la {rc["sold_final"]["data"]}')
# Raportul conține doar banii asociației (decizie din 23 decembrie 2026): Zelle nu se mai adună
if tr.get('zelle') or (tr.get('surse') or {}).get('zelle'):
    e('transparenta.json: Zelle nu face parte din raportul asociației (decizie din 23 decembrie 2026)')
util = tr.get('utilizari') or {}
if per and abs(sold - util.get('disponibil', 0)) > 1:
    e(f'reconciliere: soldul final {sold:.2f} ≠ utilizari.disponibil {util.get("disponibil")}')
sf = rc.get('sold_final') or {}
if sf:
    b_ = sf.get('bt_lei', 0) + sf.get('bt_eur', 0) * tr.get('curs_eur', 0) + sf.get('bt_usd', 0) * tr.get('curs_usd', 0) + sf.get('stripe_lei', 0)
    # la ban: soldul final se calculează din valori nerotunjite (inclusiv euro din Stripe), iar stripe_lei e
    # rotunjit, deci rămâne o diferență sub 1 ban (16.12.2026: 0,0076 lei); orice diferență de 1 ban sau mai mare e o eroare
    if abs(b_ - sold) >= 0.01:
        e(f'reconciliere: soldurile pe conturi ({b_:.4f}) ≠ soldul final ({sold:.2f}), diferență {b_ - sold:+.4f} lei')
    if sf.get('data') != str(tr.get('curs_data')):
        w(f'reconciliere: soldul pe conturi e la {sf.get("data")}, cursul BNR la {tr.get("curs_data")}')
su = tr.get('surse') or {}
for cheie, cheiRc in (('firme', ('firme_contracte', 'firme_177')), ('persoane', ('persoane',)), ('impozit', ('impozit',)), ('card', ('card',))):
    v = sum(tot.get(('intrari', k), 0) for k in cheiRc)
    if per and abs(v - su.get(cheie, 0)) > 1:
        e(f'surse.{cheie} = {su.get(cheie)} ≠ reconcilierea {v:.2f}')
if per and abs(tot.get(('cheltuieli', 'alex'), 0) - util.get('alex', 0)) > 1:
    e(f'utilizari.alex = {util.get("alex")} ≠ reconcilierea {tot.get(("cheltuieli", "alex"), 0):.2f}')
# soldul Stripe: disponibil pentru virare + în curs de decontare = soldul Stripe total
if sf and ('stripe_disponibil_lei' in sf or 'stripe_in_decontare_lei' in sf):
    sa, sp = sf.get('stripe_disponibil_lei'), sf.get('stripe_in_decontare_lei')
    if not all(isinstance(x, (int, float)) and x >= 0 for x in (sa, sp)):
        e(f'sold_final: stripe_disponibil_lei = {sa!r}, stripe_in_decontare_lei = {sp!r} (trebuie numere ≥ 0)')
    elif abs(sa + sp - sf.get('stripe_lei', 0)) > 0.01:
        e(f'sold_final: Stripe disponibil {sa} + în decontare {sp} ≠ stripe_lei {sf.get("stripe_lei")}')
elif sf:
    w('sold_final: soldul Stripe nu e împărțit în disponibil și în curs de decontare')
# datele: soldurile sunt la „actualizat”; corectarea și verificarea nu pot fi înaintea lor
for k in ('corectat', 'verificat'):
    v = tr.get(k)
    if v is not None and (not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(v)) or str(v) < str(tr.get('actualizat'))[:10]):
        e(f'transparenta.json: {k} = {v!r} (dată AAAA-LL-ZZ, cel puțin data soldurilor {tr.get("actualizat")})')
# puntea afișată pe Transparență: total pentru Alex − folosit + dobândă − comisioane ± curs = sold (la ban)
if per:
    _in = ('persoane', 'impozit', 'firme_contracte', 'firme_177', 'card')
    _tot = sum(tot.get(('intrari', k), 0) for k in _in)
    _fol = tot.get(('cheltuieli', 'alex'), 0)
    _punte = _tot - _fol + tot.get(('intrari', 'dobanda'), 0) - sum(p.get('comisioane', 0) for p in per) + sum(p.get('diferente_curs', 0) for p in per)
    if abs(_punte - sold) > 0.01:
        e(f'puntea total → sold: {_punte:.2f} ≠ soldul final {sold:.2f}')
    if abs(_tot - sum(su.values())) > 1:
        e(f'totalul pentru Alex din reconciliere ({_tot:.2f}) ≠ suma surselor ({sum(su.values())})')
    # sponsorizările cu destinație specială: plătite integral și excluse din totalul pentru Alex
    _spi, _spo = tot.get(('intrari', 'destinatie_speciala'), 0), tot.get(('cheltuieli', 'destinatie_speciala'), 0)
    if abs(_spi - _spo) > 0.01:
        e(f'sponsorizări cu destinație specială: intrate {_spi:.2f} ≠ plătite {_spo:.2f} (pagina spune „plătite integral”)')
    if _spi and abs(sum(su.values()) - _spi - _tot) <= 1:
        e('sponsorizările cu destinație specială par incluse în sursele totalului pentru Alex')
log = tr.get('changelog') or []
if not log:
    w('transparenta.json: istoricul modificărilor (changelog) e gol')
elif max(str(x.get('data')) for x in log) < str(tr.get('actualizat'))[:10]:
    w('transparenta.json: ultima actualizare nu are încă o intrare în changelog')
for x in log:
    for l in ('ro', 'en', 'de'):
        if not x.get(l):
            e(f'changelog {x.get("data")}: lipsește textul {l}')

# data situației din metodologie (RO/EN/DE) trebuie să fie data actualizării
_LUNI_RO = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']
_LUNI_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_LUNI_DE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember']
try:
    _y, _m, _d = (int(x) for x in str(tr.get('actualizat'))[:10].split('-'))
    _tr_html = (R / 'transparenta.html').read_text(encoding='utf-8')
    _i18n = ''.join((R / f'assets/i18n-{_l}.js').read_text(encoding='utf-8') for _l in ('en', 'de'))
    for _unde, _txt, _nevoie in (
        ('transparenta.html (metodologie RO)', _tr_html, f'Situația este la {_d} {_LUNI_RO[_m - 1]} {_y}'),
        ('i18n.js (rc.method EN)', _i18n, f'Figures are as of {_d} {_LUNI_EN[_m - 1]} {_y}'),
        ('i18n.js (rc.method DE)', _i18n, f'Stand: {_d}. {_LUNI_DE[_m - 1]} {_y}'),
    ):
        if _nevoie not in _txt:
            e(f'{_unde}: data situației nu e cea din transparenta.json; caut „{_nevoie}”')
except ValueError:
    pass

# copiile statice (prerender) trebuie să conțină totalul curent
total_txt = mii(intrari + tot.get(('intrari', 'destinatie_speciala'), 0))
for f in ('index.html', 'transparenta.html'):
    html = (R / f).read_text(encoding='utf-8')
    if total_txt not in html:
        e(f'{f}: copia statică nu conține totalul curent {total_txt} lei; rulați python3 tools/date_statice.py')

# fiecare sumă scrisă static trebuie să vină din transparenta.json (nu doar totalul): prinde o cifră modificată de mână
def _bloc(html, id_):
    m = re.search(r'<([a-z0-9]+)[^>]*\sid="%s"[^>]*>' % re.escape(id_), html)
    if not m:
        return None
    z = html.find(f'</{m.group(1)}>', m.end())
    return html[m.end():z]


_tr_h, _ix_h = (R / 'transparenta.html').read_text(encoding='utf-8'), (R / 'index.html').read_text(encoding='utf-8')
_ut = tr.get('utilizari') or {}
_chelt = sum(v for k, v in _ut.items() if k != 'disponibil')
_alti_in, _alti_out = tot.get(('intrari', 'destinatie_speciala'), 0), tot.get(('cheltuieli', 'destinatie_speciala'), 0)
_gen = intrari + _alti_in
def _lei_usd(v, unitate=' lei'):
    """Suma așa cum o scrie site-ul: în lei, cu echivalentul în dolari la cursul din fișier (la zero, fără echivalent)."""
    return f'{mii(v)}{unitate}' + (f'<small class="usd">≈ {mii(v / tr["curs_usd"])} $</small>' if round(v) else '')


for f, html, id_, v in (('index.html', _ix_h, 'trs-total', _gen), ('transparenta.html', _tr_h, 'tr-total', _gen)):
    b = _bloc(html, id_)
    if b is None or b.strip().replace('&nbsp;', ' ').replace('\xa0', ' ') != _lei_usd(v):
        e(f'{f}: #{id_} = {b!r}, dar în transparenta.json e {_lei_usd(v)}; rulați python3 tools/date_statice.py')
# tabelul pe proiecte de pe prima pagină: Alex, alte cauze, total × strâns, plătit, disponibil
_disp = _ut.get('disponibil', 0)
_ast = [_lei_usd(x, '') for x in (intrari, _chelt, _disp - (_alti_in - _alti_out), _alti_in, _alti_out, _alti_in - _alti_out, _gen, _chelt + _alti_out, _disp)]
_are = re.findall(r'<td>(?:<i[^>]*></i>)?(.*?)</td>', (_bloc(_ix_h, 'trs-tab') or '').replace('&nbsp;', ' ').replace('\xa0', ' '))
if _are != _ast:
    e(f'index.html: tabelul pe proiecte arată {_are}, dar din transparenta.json rezultă {_ast}; rulați python3 tools/date_statice.py')
if per and sf:
    _bt_e, _bt_u = sf.get('bt_eur', 0) * tr.get('curs_eur', 0), sf.get('bt_usd', 0) * tr.get('curs_usd', 0)
    _val = [_gen, intrari, *su.values(), *_ut.values(), _tot, _fol, sold, _spi, _spo]
    for p in per:
        _i, _c = p.get('intrari') or {}, p.get('cheltuieli') or {}
        _val += [p.get('sold_deschidere', 0), p.get('sold_inchidere', 0), p.get('comisioane', 0), p.get('diferente_curs', 0),
                 *_i.values(), *_c.values(), sum(_i.values()), sum(_c.values())]
    _val += list(tot.values()) + [sum(v for (g, _), v in tot.items() if g == 'intrari'), sum(v for (g, _), v in tot.items() if g == 'cheltuieli'),
             sum(p.get('comisioane', 0) for p in per), sum(p.get('diferente_curs', 0) for p in per)]
    _val += [sf.get('bt_lei', 0), _bt_e, _bt_u, sf.get('bt_lei', 0) + _bt_e + _bt_u,
             sf.get('stripe_lei', 0), sf.get('stripe_disponibil_lei', 0), sf.get('stripe_in_decontare_lei', 0)]
    _permise = {mii(abs(v)) for v in _val}
    # cele patru cifre de sus: ajutor + comisioane + sold = încasări + dobândă ± curs (baza barei „Unde sunt banii”)
    _aj, _com = _fol + _spo, sum(p.get('comisioane', 0) for p in per)
    if abs(_aj + _com + sold - (_gen + tot.get(('intrari', 'dobanda'), 0) + sum(p.get('diferente_curs', 0) for p in per))) > 1:
        e('transparenta.json: ajutor + comisioane + sold ≠ încasări + dobândă ± diferențe de curs')
    for id_, v in (('tr-k-out', _aj), ('tr-k-fee', _com), ('tr-k-av', sold), ('trp-in', intrari), ('trp-out', _fol),
                   ('trp-bal', sold - (_spi - _spo)), ('trp-sp', _spi), ('trp-sp-out', _spo), ('trp-sp-bal', _spi - _spo)):
        if (_bloc(_tr_h, id_) or '').strip().replace('&nbsp;', ' ').replace('\xa0', ' ') != _lei_usd(v):
            e(f'transparenta.html: #{id_} = {_bloc(_tr_h, id_)!r}, dar din transparenta.json rezultă {_lei_usd(v)}; rulați python3 tools/date_statice.py')
    if _spo and not (isinstance(tr.get('alti_beneficiari'), int) and tr['alti_beneficiari'] > 0):
        e('transparenta.json: lipsește „alti_beneficiari” (câți alți beneficiari au primit sponsorizările cu destinație specială)')
    for id_ in ('tr-src', 'tr-table', 'tr-bridge', 'rc-table', 'rc-bal'):
        i = _tr_h.find(f'id="{id_}"')
        zona = _tr_h[i:_tr_h.find('</table>', i) if id_ not in ('tr-table', 'tr-src') else _tr_h.find('</tbody>', i)]
        zona = re.sub(r'≈[^<]*|<small>.*?</small>', '', zona)   # echivalentele în dolari și notele cu cursul
        for x in re.findall(r'(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d.,])', zona):
            if x not in _permise:
                e(f'transparenta.html: #{id_} arată {x} lei, sumă care nu rezultă din transparenta.json; rulați python3 tools/date_statice.py')

# Zelle nu mai e o modalitate de donație: cuvântul poate rămâne doar în istoricul modificărilor (care nu se rescrie)
for f in [*R.glob('*.html'), *R.glob('articole/*.html'), *R.glob('assets/*.js'), *R.glob('content/*.json')]:
    if f.name.endswith('.min.js'):
        continue
    t = f.read_text(encoding='utf-8')
    if f.name == 'transparenta.json':
        t = json.dumps({k: v for k, v in json.loads(t).items() if k != 'changelog'}, ensure_ascii=False)
    elif f.name == 'transparenta.html':
        i = t.find('id="rc-log"')
        t = t[:i] + t[t.find('</ul>', i):]
    if re.search(r'\bzelle\b', t, re.I):
        e(f'{f.relative_to(R)}: menționează Zelle în afara istoricului modificărilor (decizie din 23 decembrie 2026)')

# ---------- articole ----------
art = json.loads((R / 'content/articole.json').read_text(encoding='utf-8'))
slugs = set()
for i, a in enumerate(art):
    for k in ('slug', 'data', 'titlu', 'rezumat', 'corp'):
        if not a.get(k):
            e(f'articole.json[{i}]: lipsește „{k}”')
    s = a.get('slug', '')
    if s in slugs:
        e(f'articole.json: slug duplicat „{s}”')
    slugs.add(s)
    if s and not (R / 'assets/articole' / f'{s}.jpg').exists():
        w(f'articole.json: „{s}” nu are imagine (assets/articole/{s}.jpg)')
    elif s and (not a.get('imagine_alt') or not (R / 'assets/articole' / f'{s}-640.webp').exists()):
        e(f'articole.json: „{s}”: lipsește imagine_alt sau varianta .webp (python3 tools/imagini_articole.py)')
    if s and not (R / 'articole' / f'{s}.html').exists():
        e(f'articole.json: „{s}” nu are pagina articole/{s}.html; rulați python3 tools/articole.py')
    try:
        dt.date.fromisoformat(str(a.get('data', ''))[:10])
    except ValueError:
        e(f'articole.json[{i}]: data invalidă {a.get("data")!r}')

# traducerile în engleză: aceleași cifre, aceeași structură și aceleași surse ca în română
sys.path.insert(0, str(R / 'tools'))
from articole import CATEGORII_EN, amprenta  # noqa: E402


def _cifre(t, en):
    import html
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', t) if en else re.sub(r'(?<=\d)\.(?=\d{3}(?!\d))', '', t).replace(',', '.')
    return sorted(re.findall(r'\d+(?:\.\d+)?', t))


_en = json.loads((R / 'content/articole-en.json').read_text(encoding='utf-8'))
for s in sorted(set(_en) - slugs):
    e(f'articole-en.json: „{s}” nu există în articole.json')
for a in art:
    s, x = a.get('slug', ''), _en.get(a.get('slug', ''))
    if not x:
        w(f'articole-en.json: „{s}” nu are traducere în engleză; articolul apare doar în română')
        continue
    lipsa = [k for k in ('titlu', 'rezumat', 'corp', 'surse', 'coperta') if not x.get(k)]
    if lipsa:
        e(f'articole-en.json: „{s}”: lipsește {", ".join(lipsa)}')
        continue
    if a.get('categorie') not in CATEGORII_EN:
        e(f'tools/articole.py: categoria „{a.get("categorie")}” nu are traducere în CATEGORII_EN')
    if x.get('ro') != amprenta(a):
        e(f'articole-en.json: „{s}”: textul românesc s-a schimbat după traducere; actualizați engleza, apoi puneți "ro": "{amprenta(a)}"')
    for k in ('titlu', 'rezumat', 'corp'):
        if _cifre(a[k], False) != _cifre(x[k], True):
            e(f'articole-en.json: „{s}”: cifrele din {k} nu sunt aceleași ca în română')
    if re.findall(r'<[^>]+>', a['corp']) != re.findall(r'<[^>]+>', x['corp']):
        e(f'articole-en.json: „{s}”: structura textului (titluri, liste, paragrafe) diferă de română')
    if len(a['surse']) != len(x['surse']):
        e(f'articole-en.json: „{s}”: {len(x["surse"])} surse, în română sunt {len(a["surse"])}')
    for f in (f'{s}-card-en.webp', f'{s}-en.jpg'):
        if not (R / 'assets/articole' / f).exists():
            e(f'articole-en.json: lipsește assets/articole/{f} (python3 tools/coperte.py --en)')

# ---------- i18n: aceleași chei în en și de ----------
js = (R / 'assets/i18n.js').read_text(encoding='utf-8')


def chei(limba):
    m = re.search(r'\n    ro: \{\n(.*?)\n    \},?\n', js, re.S) if limba == 'ro' else re.search(r' = \{\n(.*)\n\};', (R / f'assets/i18n-{limba}.js').read_text(encoding='utf-8'), re.S)
    if not m:
        e(f'i18n.js: nu găsesc secțiunea {limba}')
        return set()
    return set(re.findall(r"^\s*['\"]([\w.\-]+)['\"]\s*:", m.group(1), re.M))


en, de = chei('en'), chei('de')
for k in sorted(en - de):
    e(f'i18n.js: cheia „{k}” există în en, dar lipsește în de')
for k in sorted(de - en):
    e(f'i18n.js: cheia „{k}” există în de, dar lipsește în en')
# meniul și subsolul: aceeași sursă pe toate paginile (tools/antet_subsol.py)
import subprocess as _sp
_as = _sp.run([sys.executable, str(R / 'tools/antet_subsol.py'), '--verifica'], capture_output=True, text=True)
if _as.returncode:
    e((_as.stderr or _as.stdout).strip())
for f in sorted(R.glob('*.html')):
    m = re.search(r'data-titlu-cheie="([^"]+)"', f.read_text(encoding='utf-8'))
    if m:
        for suf in ('.title', '.desc'):
            if m.group(1) + suf not in en:
                e(f'{f.name}: data-titlu-cheie="{m.group(1)}" dar lipsește {m.group(1)}{suf} în en/de')

ro_js = chei('ro')
for k in sorted(ro_js - en):
    e(f'i18n.js: cheia „{k}” există în ro, dar lipsește în en/de')

# ---------- linkuri interne: fiecare href/src local duce la un fișier existent ----------
from urllib.parse import urlsplit, unquote
import posixpath


# Datele de plată: content/plati.json este sursa unică; orice altă valoare din site oprește publicarea
def iban_ok(x):
    return int(''.join(str(int(c, 36)) for c in x[4:] + x[:4])) % 97 == 1


_pl = json.loads((R / 'content' / 'plati.json').read_text(encoding='utf-8'))
for _m, _i in _pl['iban'].items():
    if not iban_ok(_i):
        e(f'plati.json: IBAN-ul {_m} are cifra de control greșită')
for _f in [*sorted(R.glob('*.html')), *sorted(R.glob('articole/*.html')), *sorted(R.glob('content/*.json')), R / 'assets/i18n.js', R / 'assets/i18n-en.js', R / 'assets/i18n-de.js', R / 'assets/contract.js', R / 'assets/proiecte.js', R / 'assets/sponsor.js']:
    _t = _f.read_text(encoding='utf-8')
    for _x in re.findall(r'\bRO\d{2}(?:(?: |&nbsp;)?[A-Z0-9]{4}){5}\b', _t):
        # RO49AAAA1B31007593840000 e IBAN-ul-model din standard, folosit ca exemplu în formularul firmelor
        if re.sub(r' |&nbsp;', '', _x) not in (*_pl['iban'].values(), 'RO49AAAA1B31007593840000'):
            e(f'{_f.name}: IBAN necunoscut „{_x}” (vezi content/plati.json)')
    for _x in re.findall(r'https://(?:donate|buy)\.stripe\.com/[A-Za-z0-9]+', _t):
        if _x not in _pl['stripe'].values():
            e(f'{_f.name}: link Stripe necunoscut {_x} (vezi content/plati.json)')
    for _x in re.findall(r'\bBTRLRO[A-Z0-9]{2,5}\b', _t):
        if _x != _pl['swift']:
            e(f'{_f.name}: SWIFT necunoscut {_x}')
# Strângerea de fonduri e în pauză (decizia asociației, în vigoare din 1 ianuarie 2027; revenirea: tools/STRANGERE-FONDURI.md).
# Datele de plată rămân în content/plati.json, care nu se publică pe site (exclus în pages.yml), iar paginile publice nu mai au linkuri Stripe, IBAN-urile în euro și dolari
# sau butoane „Donează”. IBAN-ul în lei rămâne doar acolo unde e contul sponsorizărilor și al Formularului 230.
_IBAN_LEI_PERMIS = {'sponsorizare-firme.html', 'redirectioneaza-3-5.html', 'contract.js', 'i18n-en.js', 'i18n-de.js'}
_publice = [*sorted(R.glob('*.html')), *sorted(R.glob('articole/*.html')), *sorted(R.glob('assets/*.js')),
            *[f for f in sorted(R.glob('content/*.json')) if f.name != 'plati.json']]  # plati.json nu ajunge pe site: pages.yml îl exclude
if "--exclude='content/plati.json'" not in (R / '.github/workflows/pages.yml').read_text(encoding='utf-8'):
    e('pages.yml: content/plati.json nu se publică pe site')
for _f in _publice:
    if _f.name.endswith('.min.js'):
        continue
    _t = _f.read_text(encoding='utf-8')
    _fara = re.sub(r' |&nbsp;', '', _t)
    if re.search(r'https://(?:donate|buy)\.stripe\.com/', _t):
        e(f'{_f.relative_to(R)}: link de plată Stripe; donațiile directe sunt în pauză')
    for _m in ('eur', 'usd'):
        if _pl['iban'][_m] in _fara:
            e(f'{_f.relative_to(R)}: IBAN-ul de donații în {_m}; donațiile directe sunt în pauză')
    if _pl['iban']['ron'] in _fara and _f.name not in _IBAN_LEI_PERMIS:
        e(f'{_f.relative_to(R)}: IBAN-ul în lei apare în afara paginilor de sponsorizare și 3,5%')
    if _f.suffix == '.html' and re.search(r'data-i18n="(?:nav|foot)\.donate"|class="donate-bara"|class="mobile-donate"|>Donează<', _t):
        e(f'{_f.relative_to(R)}: buton sau link „Donează”; donațiile directe sunt în pauză')
for _f in ('sponsorizare-firme.html', 'assets/contract.js'):
    if _pl['iban']['ron'] not in re.sub(r' |&nbsp;', '', (R / _f).read_text(encoding='utf-8')):
        e(f'{_f}: lipsește IBAN-ul în lei pentru sponsorizări (content/plati.json)')
_h = (R / 'index.html').read_text(encoding='utf-8')
_meniu = re.search(r'<nav class="main-nav".*?</nav>', _h, re.S).group(0)
_ordine = [x for x in re.findall(r'data-i18n="(nav\.[a-z]+)"', _meniu)]
if _ordine[:5] != ['nav.patients', 'nav.about', 'nav.transparency', 'nav.articles', 'nav.newsletter']:
    e(f'index.html: meniul principal trebuie să fie Pentru pacienți · Despre noi · Transparență · Articole · Newsletter (acum: {_ordine})')
if not re.search(r'<a href="newsletter"[^>]*data-i18n="nav\.newsletter"', _meniu):
    e('index.html: „Newsletter” din meniu trebuie să ducă la /newsletter')


def exista(cale):
    cale = re.sub(r'^/en/articole/', '/articole/', cale)  # paginile /en/ se generează la publicare
    c = (R / cale.lstrip('/')).resolve()
    if not str(c).startswith(str(R)):
        return False
    return c.is_file() or c.with_name(c.name + '.html').is_file() or (c / 'index.html').is_file()


_pagini = sorted(R.glob('*.html')) + sorted((R / 'articole').glob('*.html'))
for f in _pagini:
    html_ = f.read_text(encoding='utf-8')
    baza = f.parent.relative_to(R).as_posix()
    for atr, val in re.findall(r'\s(href|src|data-i18n-link)="([^"]*)"', html_):
        if atr == 'data-i18n-link':
            val = val if val.startswith('./') else ('/' + val)
        u = urlsplit(val)
        if u.scheme or u.netloc or not u.path or val.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:')):
            continue
        cale = unquote(u.path)
        if not cale.startswith('/'):
            cale = (baza + '/' + cale) if baza != '.' else cale
        cale = posixpath.normpath('/' + cale.lstrip('/')) + ('/' if cale.endswith('/') else '')
        if cale in ('/', '') or cale.endswith('/') and exista(cale + 'index.html'):
            continue
        if not exista(cale):
            e(f'{f.relative_to(R)}: linkul „{val}” ({atr}) nu duce la niciun fișier')

# ---------- căutarea: textele sunt la zi (tools/cautare.py) ----------
for l in ('ro', 'en', 'de'):
    cx = json.loads((R / f'content/cautare-{l}.json').read_text(encoding='utf-8'))
    art = [a for a in json.loads((R / 'content/articole.json').read_text(encoding='utf-8'))]
    if l != 'ro':
        trad = json.loads((R / 'content/articole-en.json').read_text(encoding='utf-8'))
        art = [a for a in art if a['slug'] in trad]
    if {x['url'] for x in cx if x['tip'] == 'articol'} != {'/articole/' + a['slug'] for a in art}:
        e(f'content/cautare-{l}.json: articolele nu sunt la zi. Rulați python3 tools/pregateste.py')
    lk = json.loads((R / 'content/linkuri.json').read_text(encoding='utf-8'))[l]['linkuri']
    if {(x['url'], x['titlu'], x['rezumat']) for x in cx if x['tip'] == 'resursa'} != {(x['url'], x['titlu'], x['descriere']) for x in lk}:
        e(f'content/cautare-{l}.json: resursele nu sunt la zi. Rulați python3 tools/pregateste.py')

# ---------- CSP: fiecare script inline are hash-ul în politica paginii ----------
import subprocess
r = subprocess.run([sys.executable, str(R / 'tools/csp.py'), '--check'], capture_output=True, text=True)
if r.returncode:
    e(r.stdout.strip())

# ---------- ghidurile interne sunt publice: fără date personale, chei sau conturi ----------
import hashlib
CONTURI = {'568a139903ea9470', 'f64179b747da2c47'}  # amprentele conturilor personale care au ajuns odată într-un ghid
for f in sorted(p for p in R.rglob('*.md') if not {'.git', 'node_modules'} & set(p.parts)):
    t = f.read_text(encoding='utf-8')
    for nume, r in (('un CNP', r'\b[1-8]\d{12}\b'), ('un IBAN', r'\bRO\d{2} ?[A-Z]{4} ?\w{4}'), ('un număr de telefon', r'(?<![\d/.])(?:\+40|0)7\d{2}[ .]?\d{3}[ .]?\d{3}\b'),
                    ('o cheie sau un token', r'\b(?:sk|rk)_live_\w|\bgh[pousr]_\w{20}|github_pat_\w|xkeysib-\w|BEGIN [A-Z ]*PRIVATE KEY'),
                    ('o adresă de email personală', r'[\w.+-]+@(?!brateprietene\.ro\b|anthropic\.com\b|users\.noreply\.github\.com\b)[\w-]+\.[a-z]{2,}')):
        if re.search(r, t):
            e(f'{f.relative_to(R)}: conține {nume}. Repository-ul e public.')
    if any(hashlib.sha256(c.encode()).hexdigest()[:16] in CONTURI for c in set(re.findall(r'[a-z0-9_.]{5,30}', t.lower()))):
        e(f'{f.relative_to(R)}: conține un cont personal. Se scrie numai în Buffer.')

for a in avert:
    print('AVERTISMENT:', a)
for x in erori:
    print('EROARE:', x)
print(f'{len(erori)} erori, {len(avert)} avertismente')
sys.exit(1 if erori else 0)
