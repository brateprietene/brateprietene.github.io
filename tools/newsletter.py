#!/usr/bin/env python3
"""Construiește HTML-ul newsletterului lunar Brațe Prietene pentru Brevo.

Folosire:
  python3 tools/newsletter.py 2026-12            # ediția despre decembrie 2026
  python3 tools/newsletter.py 2026-12 --test     # aceeași, cu banda „EMAIL DE TEST”

Date folosite (nimic nu se inventează aici):
  content/articole.json         articolele publicate în luna respectivă
                                (categoria „Noutăți” merge la secțiunea Noutăți)
  content/transparenta.json     cifrele din raportul de transparență, cu data lui
  content/newsletter/AAAA-LL.json (opțional) {"intro": "...", "noutati": [
        {"titlu": "...", "text": "...", "link": "https://..."}], "campanii": [la fel]}

Rezultatul: tools/newsletter/out/newsletter-AAAA-LL.html (nu se publică pe site).
Pașii lunari sunt în tools/NEWSLETTER.md.
"""
import html, json, os, re, sys, datetime

RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://brateprietene.ro'
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie',
        'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']
ALBASTRU, ARAMIU, TEXT, GRI, FOND = '#15456F', '#A8693A', '#2F3A45', '#5A6470', '#F6F3EE'
NUANTA = '#EEF3F8'  # fond pentru secțiunile alternante (diferit de fondul paginii)


def e(s):
    return html.escape(str(s), quote=True)


def data_ro(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {LUNI[d.month - 1]} {d.year}'


def lei(x):
    return f'{round(x):,}'.replace(',', '.') + ' lei'


def p(text, stil=''):
    return (f'<p style="margin:0 0 14px;font-family:Arial,Helvetica,sans-serif;font-size:16px;'
            f'line-height:1.6;color:{TEXT};{stil}">{text}</p>')


def h2(text):
    return (f'<h2 style="margin:0 0 14px;font-family:Georgia,\'Times New Roman\',serif;font-size:22px;'
            f'line-height:1.3;color:{ALBASTRU};font-weight:bold;">{text}</h2>')


def rand(continut, fond='#FFFFFF', sus=28, jos=12):
    return (f'<tr><td style="padding:{sus}px 40px {jos}px 40px;background-color:{fond};">'
            f'{continut}</td></tr>')


def buton(text, url):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:6px 0 18px;">'
            f'<tr><td style="background-color:{ALBASTRU};border-radius:8px;">'
            f'<a href="{e(url)}" style="display:inline-block;padding:13px 24px;font-family:Arial,Helvetica,sans-serif;'
            f'font-size:16px;font-weight:bold;color:#FFFFFF;text-decoration:none;">'
            f'<span style="color:#FFFFFF;">{text}</span></a></td></tr></table>')


def element(titlu, text, link):
    t = f'<a href="{e(link)}" style="color:{ALBASTRU};text-decoration:underline;">{e(titlu)}</a>' if link else e(titlu)
    return (f'<p style="margin:0 0 4px;font-family:Arial,Helvetica,sans-serif;font-size:17px;line-height:1.4;'
            f'color:{ALBASTRU};font-weight:bold;">{t}</p>'
            + p(e(text), f'color:{GRI};font-size:15px;margin:0 0 18px;'))


CU_POZA = 8   # câte articole apar cu imagine; restul, doar ca listă de linkuri (altfel emailul devine prea lung)


def scurt(text, maxim=150):
    """Primul enunț din rezumat; emailul trimite la articol, nu îl înlocuiește."""
    text = ' '.join(str(text).split())
    prima = re.split(r'(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ])', text)[0]
    if len(prima) <= maxim:
        return prima
    return prima[:maxim].rsplit(' ', 1)[0].rstrip(',;:–') + '…'


def card_poza(a):
    url = f"{SITE}/articole/{a['slug']}"
    poza = ''
    if os.path.exists(os.path.join(RAD, 'assets/articole', a['slug'] + '.jpg')):
        poza = (f'<a href="{e(url)}" style="text-decoration:none;"><img src="{SITE}/assets/articole/{a["slug"]}.jpg" '
                f'alt="{e(a.get("imagine_alt") or a["titlu"])}" width="250" style="width:100%;max-width:250px;height:auto;display:block;border:0;border-radius:10px;"></a>')
    return ('<!--[if mso]><td width="260" valign="top"><![endif]-->'
            '<div style="display:inline-block;width:100%;max-width:259px;vertical-align:top;">'
            f'<div style="padding:0 4px 26px;">{poza}'
            f'<p style="margin:12px 0 4px;font-family:Arial,Helvetica,sans-serif;font-size:17px;line-height:1.35;font-weight:bold;">'
            f'<a href="{e(url)}" style="color:{ALBASTRU};text-decoration:none;">{e(a["titlu"])}</a></p>'
            f'<p style="margin:0 0 6px;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:{GRI};">{e(scurt(a.get("rezumat", "")))}</p>'
            f'<p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;">'
            f'<a href="{e(url)}" style="color:{ALBASTRU};text-decoration:underline;font-weight:bold;">Citește pe site</a></p>'
            '</div></div><!--[if mso]></td><![endif]-->')


def grila(lista):
    r = ''
    for i in range(0, len(lista), 2):
        r += ('<!--[if mso]><table role="presentation" width="520" cellpadding="0" cellspacing="0"><tr><![endif]-->'
              + ''.join(card_poza(a) for a in lista[i:i + 2]) + '<!--[if mso]></tr></table><![endif]-->')
    return f'<div style="font-size:0;margin:0 -4px;">{r}</div>'


def construieste(luna, test=False):
    an, ll = map(int, luna.split('-'))
    nume_luna = f'{LUNI[ll - 1]} {an}'
    trimitere = datetime.date(an + (ll == 12), ll % 12 + 1, 1)  # luna în care pleacă emailul
    art = json.load(open(os.path.join(RAD, 'content/articole.json')))
    art = sorted([a for a in art if a['data'].startswith(luna)], key=lambda a: a['data'])
    noutati_art = [a for a in art if a.get('categorie') == 'Noutăți']
    articole = [a for a in art if a.get('categorie') != 'Noutăți']
    extra_f = os.path.join(RAD, 'content/newsletter', f'{luna}.json')
    extra = json.load(open(extra_f)) if os.path.exists(extra_f) else {}
    tr = json.load(open(os.path.join(RAD, 'content/transparenta.json')))
    avertizari = [f'Articolul „{a["titlu"]}” nu are imagine.' for a in art
                  if not os.path.exists(os.path.join(RAD, 'assets/articole', a['slug'] + '.jpg'))]

    r = []
    # „Vezi în browser”
    r.append(f'<tr><td style="padding:14px 40px 6px;text-align:center;background-color:{FOND};">'
             f'<p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:16px;line-height:1.6;color:{TEXT};text-align:center;">'
             f'<a href="{{{{ mirror }}}}" style="color:{ALBASTRU};text-decoration:underline;">'
             f'<span style="font-size:12px;color:{GRI};">Vezi emailul în browser</span></a></p></td></tr>')
    if test:
        r.append(f'<tr><td style="padding:12px 40px;background-color:{ARAMIU};text-align:center;">'
                 f'<p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:#FFFFFF;'
                 f'font-weight:bold;text-align:center;">EMAIL DE TEST, trimis doar listei de test. '
                 f'Apasă „Dezabonare” din subsol ca să verifici dezabonarea.</p></td></tr>')
    # Antet
    r.append(f'<tr><td style="padding:30px 40px 10px;background-color:#FFFFFF;text-align:center;">'
             f'<img src="{SITE}/logo.png" alt="Asociația Brațe Prietene" width="90" style="width:90px;height:auto;display:block;margin:0 auto 12px;border:0;">'
             f'<p style="margin:0;font-family:Georgia,\'Times New Roman\',serif;font-size:28px;line-height:1.25;color:{ALBASTRU};font-weight:bold;text-align:center;">'
             f'Newsletterul <span style="color:{ARAMIU};font-style:italic;">Brațe Prietene</span></p>'
             f'<p style="margin:8px 0 0;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:{GRI};text-align:center;">'
             f'Ce s-a întâmplat în {e(nume_luna)}</p></td></tr>')
    intro = extra.get('intro') or (
        f'Bună! Acesta este rezumatul lunii {e(nume_luna)}: articolele publicate, noutățile asociației '
        f'și situația banilor strânși. Îți mulțumim că ești aproape de noi.')
    r.append(rand(p(intro), sus=18))

    if articole:
        articole = articole[::-1]  # cele mai noi primele
        c = h2('Articolele lunii') + grila(articole[:CU_POZA])
        if articole[CU_POZA:]:
            c += p('Și încă:', f'color:{GRI};font-size:15px;margin:0 0 6px;') + ''.join(
                p(f'<a href="{SITE}/articole/{a["slug"]}" style="color:{ALBASTRU};text-decoration:underline;">{e(a["titlu"])}</a>',
                  'font-size:15px;margin:0 0 8px;') for a in articole[CU_POZA:])
        c += p(f'<a href="{SITE}/articole/" style="color:{ALBASTRU};text-decoration:underline;">Toate articolele</a>',
               'font-size:15px;')
        r.append(rand(c))
    else:
        avertizari.append('Nu e niciun articol publicat în luna aceasta în content/articole.json.')

    nout = [(n['titlu'], n.get('text', ''), n.get('link')) for n in extra.get('noutati', [])]
    if nout or noutati_art:
        r.append(rand(h2('Noutăți și proiecte') + ''.join(element(*n) for n in nout) + (grila(noutati_art) if noutati_art else ''), fond=NUANTA))
    else:
        avertizari.append('Secțiunea „Noutăți și proiecte” e goală: cere-i lui Alex noutățile lunii.')

    if extra.get('campanii'):
        r.append(rand(h2('Campanii în curs') + ''.join(
            element(n['titlu'], n.get('text', ''), n.get('link')) for n in extra['campanii'])))

    # Transparență: aceleași etichete și cifre ca pe pagina /transparenta
    s, u = tr['surse'], tr['utilizari']
    alti = sum(abs(x['cheltuieli'].get('destinatie_speciala') or 0) for x in tr['reconciliere']['perioade'])
    if tr['actualizat'] < f'{luna}-01':
        avertizari.append(f"Raportul de transparență e din {tr['actualizat']}, mai vechi decât luna {luna}: actualizează-l întâi.")
    linii = [('Total strâns de asociație', sum(s.values()) + alti),
             ('din care pentru Alex', sum(s.values())),
             ('Transferate pentru tratamentul lui Alex', u['alex']),
             ('Plăți către alți beneficiari, conform contractelor de sponsorizare', alti),
             ('Sold: în conturile bancare și la Stripe (încă nevirat)', u['disponibil'])]
    tab = ''.join(
        f'<tr><td style="padding:9px 0;border-bottom:1px solid #E4E1DA;font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.4;color:{TEXT};">{e(t)}</td>'
        f'<td style="padding:9px 0 9px 12px;border-bottom:1px solid #E4E1DA;font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.4;color:{ALBASTRU};font-weight:bold;text-align:right;white-space:nowrap;">{lei(v)}</td></tr>'
        for t, v in linii if v)
    c = (h2('Transparență: unde merg banii')
         + p(f"Situația la {data_ro(tr['actualizat'])}, din extrasele de cont și raportul Stripe:", 'font-size:15px;')
         + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px;">{tab}</table>'
         + buton('Vezi raportul complet', f'{SITE}/transparenta'))
    r.append(rand(c))

    if 1 <= trimitere.month <= 5:
        c = (h2('Redirecționează 3,5% din impozit')
             + p(f'Dacă ai avut în {trimitere.year - 1} venituri din salarii sau asimilate salariilor, în România, '
                 f'poți redirecționa 3,5% din impozit către Asociația Brațe Prietene prin Formularul 230. '
                 f'Nu plătești nimic în plus: completezi și semnezi formularul online, iar asociația îl depune. '
                 f'Termenul este 25 mai {trimitere.year}.')
             + p('Ai alte venituri, de exemplu din activități independente sau din chirii? Pe pagină găsești și varianta pentru tine.',
                 f'color:{GRI};font-size:15px;')
             + buton('Completează formularul', f'{SITE}/redirectioneaza-3-5'))
        r.append(rand(c, fond=NUANTA))

    # Invitația merge cu linkul de abonare, nu cu „redirecționează emailul”: în el e dezabonarea personală a abonatului
    r.append(rand(h2('Cunoști pe cineva căruia i-ar folosi?')
                  + p('Poate un prieten care nu stă pe Facebook sau o mamă care are doar email. Trimite-i linkul de abonare: '
                      f'<a href="{SITE}/newsletter" style="color:{ALBASTRU};text-decoration:underline;">brateprietene.ro/newsletter</a>. '
                      'De regulă, un email pe lună, gratuit.')))

    r.append(rand(p('Mulțumim că ne citești. Dacă ai o întrebare sau o idee, răspunde la acest email sau scrie-ne la '
                    f'<a href="mailto:contact@brateprietene.ro" style="color:{ALBASTRU};text-decoration:underline;">contact@brateprietene.ro</a>.')
                  + p(f'Cu drag,<br><strong style="color:{ALBASTRU};">Echipa Brațe Prietene</strong>'), jos=24))
    # Subsol
    r.append(f'<tr><td style="padding:26px 40px 30px;background-color:#EFEBE4;text-align:center;">'
             f'<p style="margin:0 0 8px;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.6;color:#555555;text-align:center;">'
             f'Primești acest email pentru că te-ai abonat la newsletter pe brateprietene.ro.</p>'
             f'<p style="margin:0 0 8px;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.6;color:#555555;text-align:center;">'
             f'Asociația Brațe Prietene · CIF 54572354 · Cluj-Napoca, România</p>'
             f'<p style="margin:0;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.6;color:#555555;text-align:center;">'
             f'<a href="{{{{ unsubscribe }}}}" style="text-decoration:none;"><span style="color:#555555;text-decoration:underline;">Dezabonare</span></a>'
             f' &nbsp;|&nbsp; <a href="{SITE}/confidentialitate" style="text-decoration:none;"><span style="color:#555555;text-decoration:underline;">Politica de confidențialitate</span></a></p>'
             f'</td></tr>')

    pre = (f'Articolele lunii {nume_luna}, noutățile asociației și unde au mers banii.')
    doc = (f'<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>Newsletter Brațe Prietene – {e(nume_luna)}</title></head>'
           f'<body style="margin:0;padding:0;background-color:{FOND};">'
           f'<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{e(pre)}</div>'
           f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{FOND};">'
           f'<tr><td align="center" style="padding:0 10px;">'
           f'<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;">'
           + ''.join(r) + '</table></td></tr></table></body></html>')
    return doc, pre, nume_luna, avertizari


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    luna, test = sys.argv[1], '--test' in sys.argv
    doc, pre, nume, avert = construieste(luna, test)
    out = os.path.join(RAD, 'tools/newsletter/out')
    os.makedirs(out, exist_ok=True)
    f = os.path.join(out, f"newsletter-{luna}{'-test' if test else ''}.html")
    open(f, 'w').write(doc)
    print(f)
    print('Subiect propus:', f'Newsletter Brațe Prietene – {nume}')
    print('Text de previzualizare:', pre)
    for a in avert:
        print('ATENȚIE:', a)
