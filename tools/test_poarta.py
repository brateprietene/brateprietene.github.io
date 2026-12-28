#!/usr/bin/env python3
"""Testele porții de publicare (tools/poarta.py, risc.py, review_codex.py, publica.py, pr_automat.py).

    python3 tools/test_poarta.py

Nu folosesc rețeaua și nici Codex: repository-ul, cheia și răspunsurile sunt făcute pe loc.
"""
import json, pathlib, re, subprocess, tempfile, unittest

import poarta, pr_automat, publica, review_codex, risc

RAD = pathlib.Path(__file__).resolve().parent.parent
A, B = 'a' * 40, 'b' * 40
PAG = '<html lang="ro"><head><link href="a.css?v=1"><meta http-equiv="Content-Security-Policy" content="script-src \'self\' \'sha256-x=\'"></head>' \
      '<body><p>Operația este de obicei primul pas.</p><a href="https://donate.stripe.com/abc">Donează</a><!--ARTICOLE-START--><i>x</i><!--ARTICOLE-END--></body></html>'
ACC = {l: {'text': t} for l, t in (('ro', 'Lipsa fuziunii nu exclude ACC.'), ('en', 'Its absence does not rule out ACC.'), ('de', 'Fehlt sie, ist ACC nicht ausgeschlossen.'))}
ANAF = {'verificat': '2026-12-21', 'cui': 1, 'in_registru': True, 'inscris_din': '2026-05-08'}
ART = [{'slug': 'unu', 'titlu': 'Unu', 'corp': '<p>Text</p>', 'postari_buffer': ['p1']}]
BAZA = {
    'index.html': PAG, 'acc.html': PAG, 'content/acc.json': json.dumps(ACC), 'content/anaf.json': json.dumps(ANAF),
    'content/transparenta.json': json.dumps({'surse': {'donatii': 1000}}), 'content/plati.json': json.dumps({'iban': {'ron': 'RO03BTRL'}}),
    'content/articole.json': json.dumps(ART), 'content/articole-en.json': json.dumps({'unu': {'titlu': 'One'}}), 'articole/unu.html': PAG, 'sitemap.xml': '<urlset></urlset>',
    'assets/site.css': 'p { color: red; }', 'assets/ui.js': 'const n = 1;\nconst m = "Mulțumim pentru sprijin";\n', 'assets/i18n-en.js': '{\n"a": "Donate",\n}\n',
    'assets/contract.js': 'const MODEL = 1;\n', 'tools/dimensiuni.py': 'print(1)\n', 'CLAUDE.md': '# Reguli\n', '.github/workflows/x.yml': 'name: x\n', 'subsol.html':
    '<p>Verificat automat în Registrul entităților/unităților de cult al ANAF la 21 decembrie 2026: înscrisă în registru.</p>'}


class Repo:
    def __init__(self, d):
        self.d = pathlib.Path(d)
        self.g('init', '-q', '-b', 'main')
        self.scrie(BAZA)
        self.baza = self.commit()

    def g(self, *a):
        return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *a], cwd=self.d, check=True, capture_output=True, text=True).stdout.strip()

    def scrie(self, fis):
        for k, v in fis.items():
            p = self.d / k
            if v is None:
                p.unlink()
                continue
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(v if isinstance(v, bytes) else v.encode())

    def commit(self):
        self.g('add', '-A')
        self.g('commit', '-q', '--allow-empty', '-m', 'x')
        return self.g('rev-parse', 'HEAD')

    def schimba(self, fis):
        self.g('checkout', '-q', '-B', 'pr', self.baza)
        self.scrie(fis)
        return risc.analizeaza(self.baza, self.commit(), rad=self.d)


class Risc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.r = Repo(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def cere(self, fis, eticheta=None):
        rez, a = self.r.schimba(fis)
        self.assertIsNotNone(a, f'{list(fis)} ar trebui să ceară aprobare')
        if eticheta:
            self.assertIn(eticheta, [k for x in rez for k in x['categorii']])
        return a

    def tehnic(self, fis):
        rez, a = self.r.schimba(fis)
        self.assertIsNone(a, risc.raport(rez, a))
        return rez

    def test_medical(self):
        self.cere({'content/acc.json': json.dumps({**ACC, 'ro': {'text': 'Lipsa fuziunii exclude ACC.'}})}, 'medical')
        self.cere({'acc.html': PAG.replace('de obicei', 'mereu')}, 'medical')

    def test_traducere_medicala(self):
        for l, t in (('en', 'Its absence rules out ACC.'), ('de', 'Fehlt sie, ist ACC ausgeschlossen.')):
            self.cere({'content/acc.json': json.dumps({**ACC, l: {'text': t}})}, 'medical')
        self.cere({'content/articole-en.json': json.dumps({'unu': {'titlu': 'Two'}})}, 'medical')
        self.cere({'assets/i18n-en.js': '{\n"a": "Give",\n}\n'})

    def test_financiar_si_juridic(self):
        self.cere({'content/transparenta.json': json.dumps({'surse': {'donatii': 1001}})}, 'financiar')
        self.cere({'content/plati.json': json.dumps({'iban': {'ron': 'RO04BTRL'}})}, 'financiar')
        self.cere({'index.html': PAG.replace('/abc', '/abd')}, 'financiar')
        self.cere({'assets/contract.js': 'const MODEL = 2;\n'}, 'juridic')
        self.cere({'content/anaf.json': json.dumps({**ANAF, 'in_registru': False})}, 'juridic')

    def test_nu_numele_fisierului(self):
        """Text nou într-un fișier „tehnic” cere aprobare; un fișier „sensibil” fără schimbare de conținut, nu."""
        self.cere({'assets/ui.js': 'const n = 1;\nconst m = "Tratamentul vindecă boala";\n'}, 'medical')
        self.cere({'assets/ui.js': 'const n = 1;\nconst m = "Mulțumim pentru sprijin";\nfetch("/x")\n'})
        self.cere({'assets/site.css': 'p::after { content: "Vindecare garantată"; }'})
        self.tehnic({'content/transparenta.json': json.dumps({'surse': {'donatii': 1000}}, indent=4)})
        self.tehnic({'acc.html': PAG.replace('a.css?v=1', 'a.css?v=2').replace('sha256-x', 'sha256-y').replace('<p>', '<p class="z">')})

    def test_tehnic(self):
        self.tehnic({'assets/site.css': 'p { color: blue; }', 'assets/ui.js': 'const n = 2;\nconst m = "Mulțumim pentru sprijin";\n', 'tools/dimensiuni.py': 'print(2)\n'})
        self.tehnic({'index.html': PAG.replace('Operația', 'Operatia').replace('primul pas', 'primul   pas')})

    def test_reguli_si_necunoscut(self):
        self.cere({'CLAUDE.md': '# Alte reguli\n'}, 'automatizări și reguli')
        self.cere({'.github/workflows/x.yml': 'name: y\n'}, 'automatizări și reguli')
        self.cere({'ceva.bin': b'\xff\x00'}, 'neclasificat')
        self.cere({'poza.jpg': b'\xff\xd8'}, 'imagine')
        self.cere({'acc.html': None}, 'medical')

    def test_aprobari_permanente(self):
        self.tehnic({'content/anaf.json': json.dumps({**ANAF, 'verificat': '2026-12-28'}), 'subsol.html': BAZA['subsol.html'].replace('21 dec', '28 dec')})
        self.cere({'content/anaf.json': json.dumps({**ANAF, 'verificat': '2026-12-28'}), 'subsol.html': BAZA['subsol.html'].replace('21 dec', '28 dec'),
                   'acc.html': PAG.replace('primul', 'ultimul')}, 'medical')
        nou = {'slug': 'doi', 'titlu': 'Doi', 'corp': '<p>Nou</p>', 'postari_buffer': ['p2']}
        pag = {'articole/doi.html': PAG, 'articole/unu.html': PAG.replace('primul', 'al doilea'), 'sitemap.xml': '<urlset>doi</urlset>',
               'index.html': PAG.replace('<i>x</i>', '<i>doi</i>'), 'assets/articole/doi.jpg': b'\xff\xd8'}
        self.tehnic({'content/articole.json': json.dumps([nou] + ART), **pag})
        self.cere({'content/articole.json': json.dumps([{**nou, 'postari_buffer': []}] + ART), **pag}, 'medical')
        self.cere({'content/articole.json': json.dumps([nou, {**ART[0], 'corp': '<p>Altul</p>'}]), **pag}, 'medical')
        self.cere({'content/articole.json': json.dumps([nou] + ART), **pag, 'index.html': PAG.replace('Donează', 'Plătește')})
        self.cere({'content/articole.json': json.dumps([nou] + ART), **pag, 'assets/articole/doi-altul.jpg': b'\xff\xd8'}, 'imagine')
        self.cere({'content/articole.json': json.dumps([nou] + ART), **pag, 'tools/articole.py': 'print("text nou aici")\n'})

    def test_amprenta(self):
        a = {'content/acc.json': json.dumps({**ACC, 'ro': {'text': 'Altceva despre tumori.'}})}
        x = self.cere(a)
        self.assertEqual(x, self.cere({**a, 'assets/site.css': 'p { color: blue; }'}), 'o corectură tehnică nu anulează aprobarea')
        self.assertNotEqual(x, self.cere({'content/acc.json': json.dumps({**ACC, 'ro': {'text': 'Altceva despre tumora.'}})}))


class FaraCodex(unittest.TestCase):
    """Când nu mai e nevoie de un review: ghiduri, data ANAF și ramura în care s-a adus doar main."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Repo(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def scutit(self, fis):
        self.r.schimba(fis)
        return risc.fara_codex(self.r.baza, 'pr', rad=self.r.d)

    def test_ghiduri(self):
        self.assertTrue(self.scutit({'CLAUDE.md': '# Alte reguli\n', 'tools/x/GHID.md': 'nou\n'}))
        for f in ({'CLAUDE.md': '# Alte reguli\n', 'tools/dimensiuni.py': 'print(2)\n'}, {'assets/site.css': 'p { color: blue; }'}, {'CLAUDE.md.py': 'x\n'}, {'.github/workflows/x.yml': 'name: y\n'},
                  {'content/acc.json': json.dumps({**ACC, 'ro': {'text': 'Altul.'}})}):
            self.assertIsNone(self.scutit(f), f)
        self.r.g('checkout', '-q', '-B', 'pr', self.r.baza)
        (self.r.d / 'LEGATURA.md').symlink_to('index.html')
        self.r.commit()
        self.assertIsNone(risc.fara_codex(self.r.baza, 'pr', rad=self.r.d), 'legătură simbolică')
        self.assertIsNone(risc.fara_codex(self.r.baza, self.r.baza, rad=self.r.d), 'nicio modificare')

    def test_anaf(self):
        data, subsol = json.dumps({**ANAF, 'verificat': '2026-12-28'}), BAZA['subsol.html'].replace('21 dec', '28 dec')
        self.assertTrue(self.scutit({'content/anaf.json': data, 'subsol.html': subsol}))
        for f in ({'content/anaf.json': json.dumps({**ANAF, 'in_registru': False}), 'subsol.html': subsol}, {'content/anaf.json': data, 'subsol.html': subsol + '<script>x()</script>'},
                  {'content/anaf.json': data, 'assets/ui.js': 'const n = 2;\n'}, {'content/anaf.json': data, 'index.html': PAG.replace('v=1', 'v=2')}, {'content/anaf.json': data, 'nou.html': PAG},
                  {'subsol.html': subsol}):
            self.assertIsNone(self.scutit(f), f)

    def test_fara_browser(self):
        def rapid(fis):
            self.r.schimba(fis)
            return risc.fara_browser(self.r.baza, 'pr', rad=self.r.d)
        self.assertTrue(rapid({'CLAUDE.md': '# Alte reguli\n', 'tools/poarta.py': 'x = 1\n'}))
        for f in ({'CLAUDE.md': '# Alte reguli\n', 'index.html': PAG.replace('v=1', 'v=2')}, {'assets/site.css': 'p { color: blue; }'}, {'tools/dimensiuni.py': 'print(2)\n'}, {'tools/validate.py': 'x\n'},
                  {'.github/workflows/x.yml': 'name: y\n'}, {'content/transparenta.json': '{}'}, {'tools/poarta.py.html': 'x'}, {'altceva/tools/poarta.py': 'x'}):
            self.assertFalse(rapid(f), f)
        self.assertFalse(risc.fara_browser(self.r.baza, self.r.baza, rad=self.r.d), 'nicio modificare: rulează tot')
        self.r.g('checkout', '-q', '-B', 'pr', self.r.baza)
        (self.r.d / 'LEGATURA.md').symlink_to('index.html')
        self.assertFalse(risc.fara_browser(self.r.baza, self.r.commit(), rad=self.r.d), 'legătură simbolică')

    def test_verificarea_ramane_obligatorie(self):
        """Traseul rapid scurtează verificarea, nu o sare: validarea și testele porții rulează mereu, iar jobul nu are condiție."""
        t = (RAD / '.github/workflows/pr-checks.yml').read_text(encoding='utf-8')
        pasi = {m[1]: m[0] for m in re.finditer(r'(?ms)^      - name: ([^\n]+)\n.*?(?=^      - |\Z)', t)}
        self.assertNotRegex(t, r'(?m)^    if:|continue-on-error|paths')
        self.assertIn('git show HEAD^1:tools/risc.py', t, 'un PR nu hotărăște singur ce teste i se fac')
        for n in ('Validarea datelor și a ghidurilor', 'Testele porții de publicare'):
            self.assertNotIn('if:', pasi[n], n)
        for n in ('Pregătește browserul', 'Validare completă, generare limbi și teste end-to-end', 'Fișierele generate din commit sunt la zi'):
            self.assertIn("if: steps.fel.outputs.rapid != 'da'", pasi[n], n)

    def test_doar_main_adus(self):
        g, r = self.r.g, self.r
        lung = '\n'.join(f'a{i} = {i}' for i in range(40)) + '\n'
        g('checkout', '-q', 'main'); r.scrie({'lung.py': lung}); r.commit()
        g('checkout', '-q', '-b', 'lucru'); r.scrie({'lung.py': lung.replace('a30 = 30', 'a30 = 31')}); vechi = r.commit()
        la_fel = lambda a, b: risc.aceeasi_modificare(a, b, 'main', r.d)
        g('checkout', '-q', 'main'); r.scrie({'lung.py': '# nou\n' + lung, 'altul.py': 'x = 1\n'}); r.commit()
        g('checkout', '-q', 'lucru'); g('merge', '-q', '--no-edit', 'main'); adus = g('rev-parse', 'HEAD')
        self.assertTrue(la_fel(vechi, adus))
        self.assertTrue(la_fel(vechi, vechi))
        self.assertFalse(la_fel(adus, vechi), 'commitul verificat trebuie să fie în ramură')
        r.scrie({'altul.py': 'x = 2\n'}); strecurat = r.commit()
        self.assertFalse(la_fel(vechi, strecurat), 'o schimbare nouă, după merge')
        g('checkout', '-q', '-b', 'spatii', adus); r.scrie({'lung.py': '# nou\n' + lung.replace('a30 = 30', ' a30 = 31')})
        self.assertFalse(la_fel(vechi, r.commit()), 'în Python și un spațiu contează')
        g('checkout', '-q', 'main'); r.scrie({'lung.py': '# nou\n' + lung.replace('a29 = 29', 'a29 = 0')}); r.commit()
        g('checkout', '-q', 'lucru'); g('reset', '-q', '--hard', adus)
        r.scrie({'lung.py': '# nou\n' + lung.replace('a29 = 29', 'a29 = 0').replace('a30 = 30', 'a30 = 31')}); r.commit()
        g('merge', '-q', '--no-edit', '-X', 'ours', 'main')
        self.assertFalse(la_fel(vechi, g('rev-parse', 'HEAD')), 'main a schimbat chiar rândurile vecine')
        self.assertFalse(la_fel('f' * 40, adus))
        self.assertFalse(la_fel('--help', adus))


class Codex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = pathlib.Path(cls.tmp.name)
        for n in ('mac', 'altul'):
            subprocess.run(['ssh-keygen', '-q', '-t', 'ed25519', '-N', '', '-f', str(d / n)], check=True)
        cls.d, cls.sem = d, d / 'semnatari'
        cls.sem.write_text('# comentariu\n' + f'codex namespaces="{poarta.SPATIU}" ' + ' '.join((d / 'mac.pub').read_text().split()[:2]) + '\n')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def com(self, sha=A, verdict='PASS', pr=7, cheie='mac', data='2026-12-28T10:00:00+00:00'):
        r = {'v': 1, 'repo': poarta.REPO, 'pr': pr, 'sha': sha, 'baza': B, 'verdict': verdict, 'grave': int(verdict == 'FAIL'), 'medii': 0, 'mici': 0,
             'neverificat': 0, 'codex': 'x', 'data': data}
        return {'body': poarta.semneaza(r, self.d / cheie) + '\ntext'}

    def stare(self, *c, sha=A):
        return poarta.stare_codex(list(c), 7, sha, self.sem)[0]

    def test_nu_a_rulat(self):
        self.assertEqual(self.stare(), 'pending')
        self.assertEqual(self.stare({'body': 'Review Codex: PASS pentru ' + A}, {'body': None}), 'pending')

    def test_fail(self):
        self.assertEqual(self.stare(self.com(verdict='FAIL')), 'failure')
        self.assertEqual(self.stare(self.com(), self.com(verdict='FAIL', data='2026-12-28T11:00:00+00:00')), 'failure')

    def test_pass(self):
        self.assertEqual(self.stare(self.com()), 'success')

    def test_pass_pe_sha_vechi(self):
        stare, text = poarta.stare_codex([self.com(sha=B)], 7, A, self.sem)
        self.assertEqual(stare, 'pending')
        self.assertIn('mai vechi', text)

    def test_falsuri(self):
        self.assertEqual(self.stare(self.com(cheie='altul')), 'pending', 'altă cheie')
        self.assertEqual(self.stare(self.com(pr=8)), 'pending', 'alt PR')
        import base64
        date, semn = poarta.RECORD.search(self.com(verdict='FAIL')['body']).groups()
        fals = base64.b64encode(base64.b64decode(date).replace(b'"FAIL"', b'"PASS"').replace(b'"grave": 1', b'"grave": 0')).decode()
        self.assertEqual(self.stare({'body': f'<!-- review-codex:v1:{fals}:{semn} -->'}), 'pending', 'verdict schimbat după semnare')

    def test_fara_cheie_configurata(self):
        gol = self.d / 'gol'
        gol.write_text('# nimic\n')
        self.assertEqual(poarta.stare_codex([self.com()], 7, A, gol)[0], 'pending')
        self.assertEqual(poarta.stare_codex([self.com()], 7, A, self.d / 'lipsa')[0], 'pending')

    # Codex în GitHub
    def bot(self, sha=A, login='chatgpt-codex-connector[bot]', tip='Bot', inainte='', **k):
        r = {'commit_sha': sha, 'has_any_findings': False, 'has_unresolved_findings': False, 'status': 'completed', **k}
        return {'node_id': 'x', 'user': {'login': login, 'type': tip},
                'body': f'<!-- codex-pull-request-review-summary -->\n## Codex Review Summary\n{inainte}<!-- codex-review-state:v1\n' + json.dumps({'code_review': r}, indent=2) + '\n-->'}

    def github(self, *c, neatins=True, obs=(), rev=()):
        return poarta.stare_codex(list(c), 7, A, self.sem, lambda _: neatins, obs, rev)[0]

    CX = {'login': 'chatgpt-codex-connector[bot]', 'type': 'Bot'}

    def obs(self, p, line=5, orig=A, **k):
        return {'user': self.CX, 'line': line, 'original_commit_id': orig, 'subject_type': 'line',
                'body': f'**<sub><sub>![P{p} Badge](https://img.shields.io/badge/P{p}-yellow?style=flat)</sub></sub>  Titlu**\n\nText.\n\n<!-- codex-code-review-finding:v1 -->', **k}

    def test_github(self):
        self.assertEqual(self.github(self.bot()), 'success')
        self.assertEqual(self.github(self.bot(has_any_findings=True, has_unresolved_findings=True)), 'pending', 'observațiile nu se văd încă')
        for k in (dict(sha=B), dict(sha=A[:10]), dict(status='running'), dict(status=None), dict(has_any_findings=None), dict(has_any_findings='false'), dict(has_unresolved_findings=True)):
            self.assertEqual(self.github(self.bot(**k)), 'pending', k)

    def test_github_format_real(self):
        """Comentariul scris de Codex la PR 103, prima probă reală."""
        def c(gasite):
            g = str(gasite).lower()
            return {**self.bot(), 'body': '<!-- codex-pull-request-review-summary -->\n<!-- codex-review-state:v1 {"code_review":{"commit_sha":"' + A + f'","has_any_findings":{g},'
                    f'"has_unresolved_findings":{g},"status":"completed"}},"security_review":{{"commit_sha":null,"has_any_findings":null,"has_unresolved_findings":null,"status":null}}}} -->\n\n<details>'}
        self.assertEqual((self.github(c(True)), self.github(c(False))), ('pending', 'success'))

    def test_github_gravitate(self):
        da, rev = self.bot(has_any_findings=True, has_unresolved_findings=True), [{'user': self.CX, 'commit_id': A}]
        g = lambda *o, rev=rev, c=(), **k: self.github(da, *c, obs=o, rev=rev, **k)
        self.assertEqual(g(self.obs(2), self.obs(3)), 'success')
        for p in (0, 1):
            self.assertEqual(g(self.obs(p)), 'failure')
            self.assertEqual(g(self.obs(3), self.obs(p)), 'failure')
        self.assertEqual(g(self.obs(1, orig=B)), 'failure', 'P1 dintr-un review mai vechi, cu rândul neschimbat')
        self.assertEqual(g(self.obs(1, line=None, orig=B), self.obs(2)), 'success', 'P1 veche, cu rândul schimbat, iar review-ul nou nu o mai ridică')
        self.assertEqual(g(self.obs(1, line=None)), 'failure', 'P1 din review-ul acestui commit')
        self.assertEqual(g(self.obs(1, line=None, orig=B, subject_type='file')), 'failure', 'P1 pe tot fișierul: nu are rând')
        self.assertEqual(g(self.obs(1, in_reply_to_id=4), self.obs(2)), 'success', 'răspunsurile nu sunt observații')
        # review-ul acestui commit nu a ajuns încă în PR
        self.assertEqual(g(self.obs(2, orig=B), rev=[{'user': self.CX, 'commit_id': B}]), 'pending')
        self.assertEqual(g(self.obs(2, orig=B), rev=[{'user': {'login': 'brateprietene', 'type': 'User'}, 'commit_id': A}]), 'pending')
        curat = {'user': self.CX, 'body': f'<!-- codex-review-receipt:v1 -->\n\nCodex Review\n\n**Reviewed commit:** `{A[:10]}`'}
        self.assertEqual(g(self.obs(2, orig=B), rev=[], c=[curat]), 'success')
        self.assertEqual(g(rev=rev), 'pending', 'observație anunțată, dar niciuna vizibilă')

    def test_github_gravitate_necitibila(self):
        da, rev = self.bot(has_any_findings=True), [{'user': self.CX, 'commit_id': A}]
        for corp in ('', 'P3', '<!-- codex-code-review-finding:v1 -->', self.obs(3)['body'].replace('badge/P3', 'badge/P1'), self.obs(3)['body'].replace('finding:v1', 'finding:v2'),
                     'Vezi ' + self.obs(3)['body'], self.obs(3)['body'].replace('P3', 'P7')):
            self.assertEqual(self.github(da, obs=[self.obs(3), {**self.obs(3), 'body': corp}], rev=rev), 'failure', corp)
        om = {'login': 'brateprietene', 'type': 'User'}
        self.assertEqual(self.github(da, obs=[{**self.obs(3), 'user': om}], rev=rev), 'pending', 'observație scrisă de altcineva')
        editat = lambda c: 'badge/P3' not in (c.get('body') or '')
        self.assertEqual(poarta.stare_codex([da], 7, A, self.sem, editat, [self.obs(3)], rev)[0], 'failure', 'observația a fost editată')

    def test_github_falsuri(self):
        for k in (dict(login='brateprietene', tip='User'), dict(login='chatgpt-codex-connector', tip='User'), dict(login='altceva[bot]')):
            self.assertEqual(self.github(self.bot(**k)), 'pending', k)
        self.assertEqual(self.github(self.bot(), neatins=False), 'pending', 'comentariul a fost editat de altcineva')
        dublu = '<!-- codex-review-state:v1 {"code_review": {}} -->'
        self.assertEqual(self.github(self.bot(inainte=dublu)), 'pending', 'două stări în același comentariu')
        for corp in (None, "Codex Review: Didn't find any major issues. Reviewed commit: " + A[:10], '<!-- codex-review-state:v1 {stricat} -->',
                     '<!-- codex-review-state:v1 {"code_review": null} -->', '<!-- codex-review-state:v1 {"security_review": {"status": "completed"}} -->'):
            self.assertEqual(self.github({**self.bot(), 'body': corp}), 'pending', corp)

    def test_github_si_mac(self):
        """O problemă găsită într-un loc nu e acoperită de un PASS din altul; un rezultat lipsă nu îl blochează pe celălalt."""
        self.assertEqual(self.github(self.bot(has_any_findings=True), self.com(), obs=[self.obs(1)], rev=[{'user': self.CX, 'commit_id': A}]), 'failure')
        self.assertEqual(self.github(self.bot(), self.com(verdict='FAIL')), 'failure')
        self.assertEqual(self.github(self.bot(status='running'), self.com()), 'success')
        self.assertEqual(self.github(self.bot(), self.com(), neatins=False), 'success')

    def test_review_pe_commit_echivalent(self):
        da, nu = (lambda v, n: v == n or (v, n) == (B, A)), (lambda v, n: v == n)
        st = lambda *c, la_fel, **k: poarta.stare_codex(list(c), 7, A, self.sem, lambda _: True, la_fel=la_fel, **k)[0]
        self.assertEqual((st(self.com(sha=B), la_fel=da), st(self.com(sha=B), la_fel=nu)), ('success', 'pending'))
        self.assertEqual((st(self.bot(sha=B), la_fel=da), st(self.bot(sha=B), la_fel=nu)), ('success', 'pending'))
        self.assertEqual(st(self.com(sha=B, verdict='FAIL'), la_fel=da), 'failure', 'și un FAIL rămâne valabil')
        self.assertEqual(st(self.com(sha=B), self.com(sha=A, verdict='FAIL', data='2026-12-28T11:00:00+00:00'), la_fel=da), 'failure')
        self.assertEqual(st(self.bot(sha=B, has_any_findings=True), la_fel=da, observatii=[self.obs(1, orig=B)], reviewuri=[{'user': self.CX, 'commit_id': B}]), 'failure')

    def test_scutire(self):
        lipsa, fail, bun = ('pending', 'Lipsește'), ('failure', 'grav'), ('success', 'PASS')
        self.assertEqual(poarta.cu_scutire(lipsa, 'doar ghiduri')[0], 'success')
        self.assertEqual(poarta.cu_scutire(lipsa, None), lipsa)
        self.assertEqual(poarta.cu_scutire(fail, 'doar ghiduri'), fail, 'scutirea nu acoperă o problemă găsită')
        self.assertEqual(poarta.cu_scutire(bun, 'doar ghiduri'), bun)

    def test_limita_de_doua(self):
        def incearca(corpuri, acord=None):
            vechi, scrise = (poarta.toate, poarta.gh), []
            poarta.toate, poarta.gh = lambda *a: [{'body': c} for c in corpuri], lambda *a: scrise.append(a)
            try:
                review_codex.peste_limita(7, acord)
            finally:
                poarta.toate, poarta.gh = vechi
            return len(scrise)
        doua = [self.com()['body'], '@codex review\n\n<!-- cere-codex -->', 'alt comentariu', None]
        self.assertEqual(incearca(doua[1:]), 0)
        for acord in (None, '', '  '):
            with self.assertRaises(SystemExit):
                incearca(doua, acord)
        self.assertEqual(incearca(doua, 'da, încă unul'), 1, 'acordul rămâne scris în PR')

    def test_cine_a_editat(self):
        codex, om = {'login': 'chatgpt-codex-connector', '__typename': 'Bot'}, {'login': 'brateprietene', '__typename': 'User'}
        def nod(editori, ultim, **k):
            return {'body': 'b', 'author': codex, 'lastEditedAt': 'azi' if editori else None, 'editor': ultim,
                    'userContentEdits': {'totalCount': len(editori), 'pageInfo': {'hasNextPage': False}, 'nodes': [{'editor': e} for e in editori]}, **k}
        def verifica(n, cod=0):
            vechi = poarta.subprocess.run
            poarta.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, cod, json.dumps({'data': {'node': n}}), '')
            try:
                return poarta.editat_doar_de_codex({'node_id': 'x', 'body': 'b'})
            finally:
                poarta.subprocess.run = vechi
        self.assertTrue(verifica(nod([], None)))
        self.assertTrue(verifica(nod([codex, codex], codex)))
        self.assertFalse(verifica(nod([codex, om, codex], codex)), 'editat de altcineva și apoi de Codex')
        self.assertFalse(verifica(nod([codex, om], om)))
        self.assertFalse(verifica(nod([codex, None], codex)))
        self.assertFalse(verifica(nod([], None, author=om)))
        self.assertFalse(verifica(nod([], None, body='altul')))
        self.assertFalse(verifica(nod([], None), cod=1))
        self.assertFalse(verifica(None))
        x = nod([codex], codex)
        self.assertFalse(verifica({**x, 'userContentEdits': {**x['userContentEdits'], 'pageInfo': {'hasNextPage': True}}}))
        self.assertFalse(verifica({**x, 'userContentEdits': {**x['userContentEdits'], 'totalCount': 0, 'nodes': []}}))

    def test_raspuns_codex(self):
        p = dict(gravitate='GRAVĂ', adusa_de_modificare=True, fisier='x', linie=1, descriere='d', corectura='c', siguranta='mare')
        r = lambda v, *l, cod='k', **k: json.dumps({'cod_control': cod, 'verdict': v, 'probleme': list(l), 'neverificat': [], **k})
        self.assertEqual(review_codex.interpreteaza(r('PASS'), 'k')[0], 'PASS')
        self.assertEqual(review_codex.interpreteaza(r('PASS', {**p, 'adusa_de_modificare': False}), 'k')[0], 'PASS')
        self.assertEqual(review_codex.interpreteaza(r('FAIL', p), 'k')[0], 'FAIL')
        for rau in ('PASS', '', r('PASS', p), r('FAIL'), r('PASS', cod='altul'), r('OK'), r('PASS', altceva=1), r('PASS', {'gravitate': 'MICĂ'})):
            with self.assertRaises(ValueError, msg=rau):
                review_codex.interpreteaza(rau, 'k')


class Aprobare(unittest.TestCase):
    REZ = [{'aprobare': True, 'categorii': ['medical']}]

    def stare(self, corp, login='brateprietene', rol='OWNER'):
        return poarta.stare_aprobare(self.REZ, '0123456789ab', [{'body': corp, 'user': {'login': login}, 'author_association': rol}])[0]

    def test_aprobare(self):
        self.assertEqual(poarta.stare_aprobare([], None, [])[0], 'success')
        self.assertEqual(poarta.stare_aprobare(self.REZ, '0123456789ab', [])[0], 'pending')
        self.assertEqual(self.stare('Aprob 0123456789ab\n\nConsemnat'), 'success')
        for corp in ('Aprob', 'da', 'Aprob ffffffffffff', 'Nu Aprob 0123456789ab', 'Text\nAprob 0123456789ab'):
            self.assertEqual(self.stare(corp), 'pending', corp)
        self.assertEqual(self.stare('Aprob 0123456789ab', 'altcineva', 'NONE'), 'pending')


class Merge(unittest.TestCase):
    def stari(self, statusuri, rulari=(('success', 'github-actions'),)):
        def gh(cale, *a):
            if 'check-runs' in cale:
                return {'check_runs': [{'id': i, 'status': 'completed', 'conclusion': c, 'app': {'slug': s}} for i, (c, s) in enumerate(rulari)]}
            return [{'context': c, 'state': s, 'description': '', 'creator': {'login': l}} for c, s, l in statusuri]
        vechi = publica.gh, poarta.gh
        publica.gh = poarta.gh = gh
        try:
            return publica.verificari(A)
        finally:
            publica.gh, poarta.gh = vechi

    def test_toate_trei(self):
        bune = [(poarta.CODEX, 'success', poarta.BOT), (poarta.APROBARE, 'success', poarta.BOT)]
        self.assertTrue(publica.poate_merge(self.stari(bune)))
        self.assertFalse(publica.poate_merge(self.stari([])))
        self.assertFalse(publica.poate_merge(self.stari(bune[:1])))
        self.assertFalse(publica.poate_merge(self.stari(bune[1:])))
        self.assertFalse(publica.poate_merge(self.stari(bune, rulari=[('failure', 'github-actions')])))
        self.assertFalse(publica.poate_merge(self.stari(bune, rulari=[('success', 'altă-aplicație')])))
        self.assertFalse(publica.poate_merge(self.stari([(poarta.CODEX, 'success', 'brateprietene'), bune[1]])), 'status scris de un agent, nu de GitHub Actions')
        self.assertFalse(publica.poate_merge(self.stari([(poarta.CODEX, 'pending', poarta.BOT), *bune])), 'contează cel mai nou')


class Automatizari(unittest.TestCase):
    FISIERE = {f.name: f.read_text(encoding='utf-8') for f in (RAD / '.github/workflows').glob('*.yml')}

    def test_nu_scriu_in_main(self):
        for r in ('main', 'refs/heads/main', 'automat/../main', 'automat/anaf', 'alta', 'automat/anaf-20261228-101010\nmain'):
            self.assertFalse(pr_automat.ramura_permisa(r), r)
            with self.assertRaises(SystemExit):
                pr_automat.trimite(r)
        self.assertTrue(pr_automat.ramura_permisa('automat/anaf-20261228-101010'))
        for nume, t in self.FISIERE.items():
            cod = re.sub(r'(?m)(^|\s)#.*$', '', t)
            self.assertIn('permissions:', cod, nume)
            self.assertNotRegex(cod, r'git\s+(push|commit)|gh\s+pr\s+merge|write-all|/merge\b', nume)
            if re.search(r'contents:\s*write', cod):
                self.assertIn('tools/pr_automat.py', cod, nume)

    def test_poarta_nu_executa_codul_din_pr(self):
        t = self.FISIERE['poarta.yml']
        self.assertEqual(re.findall(r'ref: (.*)', t), ['main'])
        self.assertNotRegex(t, r'ref:.*(head|merge)|pip install|npm|run:.*\$\{\{')
        self.assertIn(re.search(r'(?m)^name: (.*)', self.FISIERE['pr-checks.yml'])[1], re.search(r'workflows: \[(.*)\]', t)[1], 'numele workflow-ului urmărit')
        for nume, f in self.FISIERE.items():
            self.assertNotRegex(f, r'(?m)^\s*pull_request_target:', f'{nume}: blocat de GitHub la repository-urile publice')

    def test_pr_inchis(self):
        """Un PR deja închis nu e o eroare; un PR deschis către altă ramură, da. În niciun caz nu se ajunge la verdict."""
        vechi = poarta.gh
        try:
            for stare, baza, cod in (('closed', 'main', 0), ('open', 'alta', 1)):
                poarta.gh = lambda *a: {'head': {'sha': A}, 'base': {'ref': baza}, 'state': stare}
                with self.assertRaises(SystemExit) as c:
                    poarta.evalueaza(5)
                self.assertEqual(c.exception.code, cod)
        finally:
            poarta.gh = vechi

    def test_versiuni_fixate(self):
        for l in (RAD / 'tools/requirements-ci.txt').read_text(encoding='utf-8').splitlines():
            self.assertRegex(l, r'^(#.*|[a-z0-9-]+==[0-9.]+)$')
        for nume, t in self.FISIERE.items():
            for comanda in re.findall(r'pip install (.*)', t):
                self.assertTrue(comanda == '-r tools/requirements-ci.txt' or re.fullmatch(r'--no-deps( [a-z]+==[0-9.]+)+', comanda), f'{nume}: {comanda}')

    def test_descrierea_spune_ca_e_claude(self):
        t = publica.descriere('Titlu\n', {'CLAUDECODE': '1'})
        self.assertEqual(t, 'Titlu\n\n' + publica.NOTA_AI)
        self.assertEqual(publica.descriere(t, {'CLAUDECODE': '1'}), t, 'nota apare o singură dată')
        self.assertEqual(publica.descriere('Titlu\n', {}), 'Titlu', 'rulat de un om: fără notă')

    def test_pr_pentru_sha(self):
        vechi, poarta.gh = poarta.gh, lambda *a: [{'number': 5, 'head': {'sha': B}}, {'number': 9, 'head': {'sha': A}}]
        try:
            self.assertEqual((poarta.pr_pentru(A), poarta.pr_pentru('c' * 40)), (9, 0))
        finally:
            poarta.gh = vechi
        with self.assertRaises(SystemExit):
            poarta.pr_pentru('')

    def test_ruleset(self):
        r = json.loads((RAD / '.github/ruleset-main.json').read_text(encoding='utf-8'))
        cer = next(x for x in r['rules'] if x['type'] == 'required_status_checks')['parameters']['required_status_checks']
        self.assertEqual({x['context'] for x in cer}, {publica.VALIDARE, poarta.CODEX, poarta.APROBARE})
        self.assertEqual(r['bypass_actors'], [])
        self.assertIn(f'name: {publica.VALIDARE}', self.FISIERE['pr-checks.yml'])


if __name__ == '__main__':
    unittest.main()
