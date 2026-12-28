#!/usr/bin/env python3
"""Ce schimbă de fapt un PR și ce are nevoie de aprobarea lui Alex.

    python3 tools/risc.py                 ramura curentă față de origin/main
    python3 tools/risc.py BAZA SHA        două commituri
    python3 tools/risc.py --fara-browser BAZA SHA    „da” dacă ajung testele rapide, fără browser

Regula: o modificare trece fără aprobare numai dacă scriptul poate dovedi că e tehnică. Nu contează numele fișierului,
ci ce se schimbă în el: cuvintele, cifrele, linkurile, imaginile. Un text identic, rearanjat în alt marcaj, e tehnic;
un cuvânt schimbat într-o traducere cere aprobare la fel ca în română. Scriptul nu înțelege sensul unei fraze, deci
orice text schimbat cere aprobare, în afară de spații, ghilimele, litere mari și diacritice.
Ce nu recunoaște cere aprobare. Categoriile (medical, financiar…) sunt doar etichete pentru Alex, nu decid nimic.

Amprenta (12 caractere) e calculată din părțile care cer aprobare. Aprobarea e valabilă pentru amprenta ei: o corectură
tehnică făcută după aprobare nu o anulează, orice cuvânt sau cifră schimbată, da.
"""
import collections, difflib, hashlib, html.parser, json, pathlib, re, subprocess, sys, unicodedata

RAD = pathlib.Path(__file__).resolve().parent.parent

# Fișiere care hotărăsc cine poate publica și după ce reguli
REGULI = re.compile(r'^(\.github/|\.claude/|CNAME$|robots\.txt$|\.gitignore$|tools/(poarta|risc|publica|review_codex|pr_automat|derivate|test_poarta'
                    r'|pregateste|validate|csp|anaf|verifica_live)\.py$)|\.md$')
# Unelte care scriu text pe site sau în newsletter: textele din ele se verifică la fel ca în JavaScript
GENERATOARE = re.compile(r'^tools/(articole|limbi|newsletter|antet_subsol|date_statice|prerender|coperte|social/.*)\.py$')
TOT = re.compile(r'^assets/(contract|i18n(-\w+)?)\.js$')  # contractul și dicționarele: orice linie schimbată contează

CATEGORII = [
    ('medical', r'cancer|tumor|tumoră|metasta|chimioter|chemother|radioter|radiother|imunoter|immunother|strahlenther|tratament|treatment|behandlung'
                r'|medic(?!al team)|doctor|\barzt|medicament|\bdrug|\bdoz[aăe]|\bdose|diagnos|biops|screening|simptom|symptom|studi[iu] clinic|clinical trial'
                r'|klinische stud|carcinom|karzinom|\bacc\b|vaccin|\brisc|\brisk|risiko|supravie|surviv|überleben'),
    ('financiar', r'\blei\b|\beur\b|\busd\b|\bron\b|€|\$|\biban\b|dona[tțr]|spend|\bsold\b|cheltuiel|transparen|3[,.]5 ?%|impozit|sponsor|stripe|btrl'),
    ('juridic', r'contract|\bcif\b|\bcui\b|gdpr|date(lor)? (cu caracter )?personal|personal data|personenbezogen|confiden[tț]ial|privacy|datenschutz'
                r'|statut|registru|\banaf\b|\blege|regulament|deducer|deductib|clauz'),
    ('beneficiari', r'\balex\b|beneficiar|poveste|georgiana|\bcopi(l|ii)\b|pacient(ul|a) '),
]
DUPA_CALE = [('medical', r'^(content/(acc|articole|articole-en)\.json|acc\.html|articole/)'),
             ('financiar', r'^(content/(transparenta|plati|sponsori)\.json|transparenta\.html|donatii\.html|sponsorizare-firme\.html|assets/(transfer|sponsor)\.js)'),
             ('juridic', r'^(assets/contract\.js|confidentialitate\.html|disclaimer\.html|content/anaf\.json|redirectioneaza-3-5\.html)'),
             ('beneficiari', r'^(content/proiecte\.json|povestea-lui-alex\.html|cere-sprijin\.html|proiect\.html|assets/proiecte)')]
PROPOZITIE_ANAF = re.compile(r'Verificat automat în Registrul entităților/unităților de cult al ANAF la \d{1,2} \w+ \d{4}: înscrisă')


def git(*a, gol=False, brut=False, rad=RAD):
    x = subprocess.run(['git', *a], cwd=rad, capture_output=True)
    if x.returncode and not gol:
        sys.exit(f'✗ git {a[0]}: {x.stderr.decode("utf-8", "replace").strip()}')
    return x.stdout if brut else x.stdout.decode('utf-8', 'replace')


# ---------- forma comparabilă a unui text ----------
def cuvinte(t):
    """Șirul de cuvinte și cifre, fără diferențe care nu schimbă sensul (spații, ghilimele, litere mari, diacritice)."""
    t = re.sub(r'\?v=\d+', '?v=', t)
    t = re.sub(r'[„”“‟"«»]', '"', t).replace('’', "'").replace('‘', "'")
    t = re.sub(r'[\u00a0\u202f\u2009]', ' ', t).replace('\u00ad', '')
    t = ''.join(c for c in unicodedata.normalize('NFD', t) if not '\u0300' <= c <= '\u036f')
    return re.sub(r'\s+', ' ', t).strip().lower()


class Pagina(html.parser.HTMLParser):
    """Ce vede și ce poate atinge vizitatorul: textul, linkurile, imaginile, datele pentru Google, politica de securitate."""
    BLOC = set('p div section article main header footer nav aside h1 h2 h3 h4 h5 h6 ul ol li dl dt dd table tr td th figure figcaption '
               'details summary form label button option title blockquote br hr script style'.split())
    ATR = {'href', 'src', 'srcset', 'alt', 'title', 'aria-label', 'action', 'content', 'placeholder', 'value', 'data-copy', 'data-src', 'hidden', 'lang'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocuri, self.acum, self.atr, self.scripturi, self.in_script = [], '', [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.BLOC:
            self.gata()
        if tag in ('script', 'style'):
            self.in_script = 'json' if a.get('type') == 'application/ld+json' else tag
        for k, v in attrs:
            if k in self.ATR or k.startswith(('data-track', 'on')):
                v = re.sub(r"'sha256-[^']+'\s*", '', v or '')
                self.atr.append(f'{tag}[{k}] {cuvinte(v)}')

    def handle_endtag(self, tag):
        if tag in self.BLOC:
            self.gata()
        if tag in ('script', 'style'):
            self.in_script = None

    def handle_data(self, d):
        if self.in_script == 'json':
            self.atr.append('ld+json ' + cuvinte(d))
        elif self.in_script:
            self.scripturi.append(d)
        else:
            self.acum += d

    def gata(self):
        if cuvinte(self.acum):
            self.blocuri.append(cuvinte(self.acum))
        self.acum = ''


def frunze(o, cale=''):
    if isinstance(o, dict):
        for k in o:
            yield from frunze(o[k], f'{cale}/{k}')
    elif isinstance(o, list):
        yield f'{cale} ⟨listă de {len(o)}⟩'
        for i, x in enumerate(o):
            yield from frunze(x, f'{cale}/{i}')
    elif isinstance(o, str):
        for rand in o.split('\n'):
            if cuvinte(rand):
                yield f'{cale} {cuvinte(rand)}'
    else:
        yield f'{cale} {json.dumps(o)}'


def linii_cod(t, tot=False):
    """Din cod: liniile cu text pentru oameni, adrese, conturi sau acces la date. Restul e tehnic."""
    semn = re.compile(r'''(["'`])(?:(?!\1).)*[^\W\d_]{2,}[ ,.:;!?]+[^\W\d_]{2,}(?:(?!\1).)*\1|https?:|//[a-z0-9-]+\.[a-z]|\bRO\d\d[A-Z]{4}|stripe|iban|@[a-z-]+\.[a-z]'''
                      r'''|\bfetch\(|XMLHttpRequest|sendBeacon|document\.cookie|(local|session)Storage|\beval\(|new Function''', re.I)
    for l in t.split('\n'):
        l = re.sub(r'\?v=\d+', '?v=', l).strip()
        if l and (tot and not re.match(r'(//|/?\*)', l) or not tot and semn.search(l)):
            yield l


def unitati(cale, date):
    """Părțile care contează dintr-un fișier, sau None dacă tipul lui nu e cunoscut."""
    if date is None:
        return []
    suf = pathlib.PurePosixPath(cale).suffix.lower()
    if suf in ('.jpg', '.jpeg', '.png', '.webp', '.ico', '.gif', '.pdf', '.woff2', '.ttf'):
        return ['binar ' + hashlib.sha256(date).hexdigest()]
    try:
        t = date.decode('utf-8')
    except UnicodeDecodeError:
        return None
    if REGULI.search(cale):
        return [l.strip() for l in t.split('\n') if l.strip()]
    if cale == 'assets/dimensiuni.json':  # lățimea și înălțimea imaginilor, scrise de tools/dimensiuni.py
        return []
    if suf == '.html':
        p = Pagina(); p.feed(t); p.close(); p.gata()
        return p.blocuri + p.atr + list(linii_cod('\n'.join(p.scripturi)))
    if suf == '.json':
        try:
            return list(frunze(json.loads(t)))
        except ValueError:
            return None
    if suf in ('.svg', '.xml'):
        return [cuvinte(x) for x in re.split(r'<[^>]*>', t) if cuvinte(x)] + sorted(re.findall(r'(?:href|src)="[^"]*"', t)) \
            + (['script'] if re.search(r'<script|\son\w+=', t, re.I) else []) + ([] if suf == '.xml' else ['desen ' + hashlib.sha256(date).hexdigest()])
    if suf == '.css':
        return re.findall(r'content:\s*"[^"]*[^\W\d_]{3,}[^"]*"', t) + re.findall(r'url\(["\']?(?:https?:)?//[^)]*\)|@import[^;]*', t)
    if re.search(r'\.(min|umd)\.js$', cale):
        return ['bibliotecă ' + hashlib.sha256(date).hexdigest()]
    if suf == '.js':
        return list(linii_cod(t, tot=bool(TOT.match(cale))))
    if suf == '.py' and cale.startswith('tools/'):
        return list(linii_cod(t)) if GENERATOARE.match(cale) else []
    return None


# ---------- aprobările permanente, dovedite mecanic ----------
def doar_data_anaf(vechi, nou):
    """content/anaf.json: s-a schimbat doar data verificării, iar asociația e în continuare în registru."""
    try:
        a, b = json.loads(vechi), json.loads(nou)
    except (TypeError, ValueError):
        return False
    return a.pop('verificat', None) is not None and bool(re.fullmatch(r'\d{4}-\d\d-\d\d', str(b.pop('verificat', '')))) and a == b and b.get('in_registru') is True


def doar_articole_noi(citeste, fisiere):
    """Alex a aprobat permanent articolele făcute din postări deja publicate. Se aplică numai dacă articolele vechi și
    generatoarele sunt neatinse, iar cele noi au ID-ul postării. Întoarce fișierele acoperite."""
    if any(f.startswith(('tools/', 'assets/')) and not f.startswith(('assets/articole/', 'assets/dimensiuni.json')) for f in fisiere) or 'content/articole.json' not in fisiere:
        return set()
    try:
        (a, b), (ea, eb) = [[json.loads(x) for x in citeste(f)] for f in ('content/articole.json', 'content/articole-en.json')]
    except (TypeError, ValueError):
        return set()
    vechi = {x['slug']: x for x in a}
    noi = [x for x in b if x['slug'] not in vechi]
    if not noi or [x for x in b if x['slug'] in vechi] != a or not all(x.get('postari_buffer') for x in noi):
        return set()
    if any(eb.get(k) != v for k, v in ea.items()) or not set(eb) - set(ea) <= {x['slug'] for x in noi}:
        return set()
    # paginile sunt generate din JSON: tools/derivate.py verifică în GitHub că nu au fost scrise de mână
    imagini = re.compile('assets/articole/(' + '|'.join(re.escape(x['slug']) for x in noi) + r')(-640|-card|-en)*\.(jpg|webp|png)')
    return {f for f in fisiere if f in ('content/articole.json', 'content/articole-en.json', 'sitemap.xml', 'index.html')
            or f.startswith('articole/') or imagini.fullmatch(f)}


def fara_articole(t):
    return re.sub(rb'<!--ARTICOLE-START-->.*?<!--ARTICOLE-END-->', b'', t, flags=re.S) if t else t


# ---------- analiza ----------
def analizeaza(baza, sha, rad=RAD):
    """[{fisier, aprobare, categorii, motiv, scos, pus}], amprenta (None dacă nu e nimic de aprobat)."""
    baza = git('merge-base', baza, sha, rad=rad).strip()
    brut = git('diff', '--raw', '-z', '--no-renames', '--abbrev=40', baza, sha, rad=rad).split('\0')
    schimbari = {}
    for meta, cale in zip(brut[::2], brut[1::2]):
        mod_a, mod_b, *_ = meta.lstrip(':').split()
        schimbari[cale] = (mod_a, mod_b)

    def citeste(cale):
        return tuple(git('show', f'{r}:{cale}', gol=True, brut=True, rad=rad) if git('cat-file', '-t', f'{r}:{cale}', gol=True, rad=rad).strip() == 'blob'
                     else None for r in (baza, sha))

    anaf = 'content/anaf.json' in schimbari and doar_data_anaf(*citeste('content/anaf.json'))
    articole = doar_articole_noi(citeste, schimbari)
    rez = []
    for cale, moduri in sorted(schimbari.items()):
        a, b = citeste(cale)
        x = {'fisier': cale, 'aprobare': False, 'categorii': [], 'motiv': 'tehnic: textul, cifrele și linkurile sunt aceleași', 'scos': [], 'pus': []}
        rez.append(x)
        permanent = None
        if anaf and cale == 'content/anaf.json':
            x['motiv'] = 'aprobare permanentă: doar data verificării ANAF'
            continue
        if cale in articole:
            permanent = 'aprobare permanentă: articol nou dintr-o postare publicată'
            if cale != 'index.html':
                x['motiv'] = permanent
                continue
            a, b = fara_articole(a), fara_articole(b)
        if anaf and cale.endswith('.html'):
            a, b = [re.sub(PROPOZITIE_ANAF, 'ANAF: înscrisă', t.decode('utf-8', 'replace')).encode() if t else t for t in (a, b)]
            permanent = 'aprobare permanentă: doar data verificării ANAF'
        ciudat = any(m not in ('000000', '100644', '100755') for m in moduri)
        ua, ub = (None, None) if ciudat else (unitati(cale, a), unitati(cale, b))
        if ua is None or ub is None:
            x.update(aprobare=True, categorii=['neclasificat'], motiv='tip de fișier necunoscut sau ilizibil', scos=[hashlib.sha256(a or b'').hexdigest()],
                     pus=[hashlib.sha256(b or b'').hexdigest()])
            continue
        if REGULI.search(cale) and a != b:
            fel = ['automatizări și reguli']
        elif ua == ub or cale.endswith('.html') and ' '.join(ua) == ' '.join(ub):
            if permanent:
                x['motiv'] = permanent
            continue
        else:
            fel = []
        ca, cb = collections.Counter(ua), collections.Counter(ub)
        x['scos'], x['pus'] = sorted((ca - cb).elements()), sorted((cb - ca).elements())
        if not x['scos'] and not x['pus']:  # aceleași părți, altă ordine
            d = [l for l in difflib.ndiff(ua, ub) if l[0] in '+-']
            x['scos'], x['pus'] = [l[2:] for l in d if l[0] == '-'], [l[2:] for l in d if l[0] == '+']
        tot = cuvinte(' '.join(x['scos'] + x['pus']))
        if not fel:
            fel = [n for n, r in CATEGORII if re.search(r, tot)]
            fel += [n for n, r in DUPA_CALE if re.search(r, cale) and n not in fel]
            if tot.startswith('binar') or 'desen ' in tot:
                fel.append('imagine')
        x.update(aprobare=True, categorii=fel or ['conținut'], motiv='se schimbă ce citește sau folosește vizitatorul' if fel[:1] != ['automatizări și reguli']
                 else 'se schimbă cine și cum poate publica')
    cer = [[x['fisier'], x['scos'], x['pus']] for x in rez if x['aprobare']]
    return rez, hashlib.sha256(json.dumps(cer, ensure_ascii=False).encode()).hexdigest()[:12] if cer else None


def schimbari_brute(baza, sha, rad=RAD):
    """{cale: (mod vechi, mod nou)} între baza comună și sha."""
    brut = git('diff', '--raw', '-z', '--no-renames', '--abbrev=40', baza, sha, rad=rad).split('\0')
    return {cale: tuple(meta.lstrip(':').split()[:2]) for meta, cale in zip(brut[::2], brut[1::2])}


def fara_codex(baza, sha, rad=RAD):
    """De ce modificarea nu are nevoie de review Codex (regula lui Alex, 28 decembrie 2026) sau None, dacă are.

    Numai două situații, dovedite pe conținut: doar ghiduri interne (.md) sau doar data verificării ANAF.
    """
    baza = git('merge-base', baza, sha, rad=rad).strip()
    s = schimbari_brute(baza, sha, rad)
    if not s or any(m not in ('000000', '100644') for moduri in s.values() for m in moduri):
        return None
    if all(c.endswith('.md') for c in s):
        return 'doar ghiduri interne (.md)'
    cit = lambda cale: [git('show', f'{r}:{cale}', gol=True, brut=True, rad=rad) for r in (baza, sha)]
    if 'content/anaf.json' not in s or not doar_data_anaf(*cit('content/anaf.json')):
        return None
    for cale in set(s) - {'content/anaf.json'}:
        a, b = (re.sub(PROPOZITIE_ANAF, 'ANAF', t.decode('utf-8', 'replace')) for t in cit(cale))
        if not cale.endswith('.html') or '000000' in s[cale] or a != b:  # orice alt caracter schimbat cere review
            return None
    return 'doar data verificării ANAF'


# Unelte care nu ating site-ul: hotărăsc cum se publică și au testele lor (tools/test_poarta.py)
UNELTE_POARTA = {f'tools/{n}.py' for n in ('poarta', 'publica', 'risc', 'review_codex', 'pr_automat', 'test_poarta')}


def fara_browser(baza, sha, rad=RAD):
    """Adevărat dacă modificarea nu poate schimba site-ul: numai ghiduri .md și uneltele porții. Atunci testele de browser nu se rulează.

    Orice alt fișier, oricât de mic, cere suita completă.
    """
    s = schimbari_brute(git('merge-base', baza, sha, rad=rad).strip(), sha, rad)
    return bool(s) and all((c.endswith('.md') or c in UNELTE_POARTA) and all(m in ('000000', '100644', '100755') for m in moduri) for c, moduri in s.items())


def aceeasi_modificare(vechi, nou, baza='origin/main', rad=RAD):
    """Adevărat dacă nou conține commitul vechi și PR-ul aduce exact aceeași modificare, adică între ele s-a adus doar main."""
    if vechi == nou:
        return True
    if not re.fullmatch(r'[0-9a-f]{40}', vechi) or subprocess.run(['git', 'merge-base', '--is-ancestor', vechi, nou], cwd=rad, capture_output=True).returncode:
        return False

    def dif(sha):
        d = git('diff', '--binary', '--full-index', '--no-renames', '--no-ext-diff', '--no-textconv', git('merge-base', baza, sha, rad=rad).strip(), sha, brut=True, rad=rad)
        # numărul rândului și identificatorul fișierului se schimbă când main s-a mișcat; rândurile din jur și cele modificate, nu
        return re.sub(rb'(?m)^(@@ )-[\d,]+ \+[\d,]+( @@).*$|^index [0-9a-f]+\.\.[0-9a-f]+( \d+)?$', rb'\1\2\3', d)
    a = dif(vechi)
    return bool(a) and a == dif(nou)


def raport(rez, amprenta, scurt=6):
    out = []
    for x in rez:
        if x['aprobare']:
            out.append(f'- **{x["fisier"]}** ({", ".join(x["categorii"])}): {x["motiv"]}')
            for semn, l in (('−', x['scos']), ('+', x['pus'])):
                out += [f'    {semn} {p[:200]}' for p in l[:scurt]] + ([f'    {semn} … încă {len(l) - scurt}'] if len(l) > scurt else [])
    if not out:
        return 'Modificare tehnică: nu cere aprobarea lui Alex.'
    return '\n'.join(['Cere aprobarea lui Alex:', *out, '', f'Amprenta: {amprenta}. Aprobarea se scrie în PR, pe primul rând: Aprob {amprenta}'])


if __name__ == '__main__':
    if sys.argv[1:2] == ['--fara-browser'] and len(sys.argv) == 4:  # pentru pr-checks.yml
        print('da' if fara_browser(*sys.argv[2:]) else 'nu')
        sys.exit(0)
    a = sys.argv[1:] or ['origin/main', 'HEAD']
    if a[0] in ('-h', '--help'):
        print(__doc__)
        sys.exit(0)
    if len(a) != 2 or a[0].startswith('-'):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    print(raport(*analizeaza(*a)))
