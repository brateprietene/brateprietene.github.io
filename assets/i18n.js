/*
 * Traducerea site-ului: română (implicit), engleză, germană, chineză simplificată.
 *
 * Textul românesc stă direct în HTML. Elementele traductibile au:
 *   data-i18n="cheie"                    → conținutul (HTML) e înlocuit cu traducerea
 *   data-i18n-attr="placeholder:cheie"   → atribute (mai multe, separate prin virgulă)
 * Pentru română se refolosește conținutul original din HTML.
 * Textele din JavaScript se iau cu window.I18N.t('cheie').
 * Traducerile stau în assets/i18n-en.js, i18n-de.js și i18n-zh.js: se descarcă doar limba afișată.
 * În /en/, /de/ și /zh/, tools/limbi.py pune fișierul limbii înaintea acestuia.
 */
(function () {
  'use strict';

  const LIMBI = ['ro', 'en', 'de', 'zh'];
  const HTML_LANG = { zh: 'zh-CN' }; // <html lang>, când diferă de codul din adresă (chineză simplificată)

  // versiunea din adresa acestui fișier (?v=…), aceeași pentru fișierele cu traduceri
  const VERSIUNE = ((document.currentScript && document.currentScript.src) || '').split('?')[1] || '';
  const DICT = {


    // Textele românești din JavaScript (cele din HTML se iau direct din pagină)
    ro: {
      "meta.about": "Despre această pagină",
      "trt.asoc": "Total strâns de asociație",
      "trt.asocNote": "intrate în conturile asociației și la Stripe",
      "trt.useAsoc": "Transferate pentru tratamentul lui Alex",
      'trt.disp': 'Rămași: în conturile bancare și la Stripe',
      "trt.dispNote": "pentru tratamentul lui Alex; soldul real; include dobânda, comisioanele și diferențele de curs (vezi reconcilierea)",
      "trt.total": "Total strâns pentru Alex",
      "rc.title": "Reconciliere pe trimestre",
      "rc.q": "T",
      "rc.toDate": "până la",
      "rc.from": "de la",
      "rc.total": "Total",
      "rc.open": "Sold de deschidere",
      "rc.in": "Intrări",
      "rc.i.persoane": "Donații prin transfer bancar",
      "rc.i.impozit": "Redirecționare 3,5% (Formularul 230)",
      "rc.i.firme_contracte": "Sponsorizări prin contract",
      "rc.i.firme_177": "Sponsorizări din impozitul pe profit (Formularul 177)",
      "rc.i.card": "Plăți cu cardul (Stripe), sume brute",
      "rc.i.dobanda": "Dobândă la depozitul bancar",
      "rc.i.destinatie_speciala": "Sponsorizări cu destinație specială (pentru alți beneficiari)",
      "rc.fees": "Comisioane bancare și Stripe",
      "rc.out": "Cheltuieli",
      "rc.o.alex": "Tratamentul lui Alex (transferuri în contul lui)",
      "rc.o.destinatie_speciala": "Plăți către alți beneficiari, conform contractelor de sponsorizare",
      "rc.fx": "Diferențe de curs valutar",
      "rc.close": "Sold de închidere",
      "rc.balTitle": "Soldul pe conturi la",
      "rc.b.bt_lei": "Banca Transilvania, cont în lei",
      "rc.b.bt_eur": "Banca Transilvania, cont în euro",
      "rc.b.bt_usd": "Banca Transilvania, cont în dolari",
      "rc.b.stripe": "Stripe: plăți cu cardul încasate, încă nevirate în bancă",
      "rc.b.bank": "Total în conturile bancare",
      "rc.b.total": "Total în conturile bancare și la Stripe",
      "bank.copyManual": "Selectat: Ctrl+C",
      "copy.cif": "Copiază CIF-ul asociației",
      "trust.cif": "CIF",
      "anaf.ok": "Verificat automat în Registrul entităților/unităților de cult al ANAF la {data}: înscrisă în registru{din}.",
      "anaf.din": " din {data}",
      'art.searchLabel': 'Caută în articole',
      'art.searchPh': 'Caută: screening, fibre, HPV, fumat…',
      'art.clear': 'Șterge căutarea',
      'art.topics': 'Subiecte',
      'art.allTopics': 'Toate',
      'art.older': 'Arată articole mai vechi',
      'art.none': 'Niciun articol nu se potrivește. Încercați alt cuvânt sau alegeți „Toate”.',
      'art.partial': 'Niciun articol nu conține toți termenii. Cele mai apropiate rezultate:',
      'art.one': 'articol găsit',
      'art.many': 'articole găsite',
      'links.page': 'Pagina de resurse',
      'art.homeTitle': 'Articole recente',
      'art.all': 'Toate articolele',
      'art.carousel': 'carusel',
      'art.prev': 'Articolul anterior',
      'art.next': 'Articolul următor',
      'art.pause': 'Oprește derularea automată',
      'art.play': 'Pornește derularea automată',
      'nav.articles': 'Articole',
      'art.title': 'Articole',
      'art.lead': 'Informații despre sănătate pe înțelesul tuturor: prevenție, depistare, tratamente și nutriție, cu surse citate.',
      'art.onlyRo': '',
      'art.readEn': '',
      'art.crumbs': 'Ești aici',
      'art.home': 'Acasă',
      'art.more': 'Alte articole',
      'r230.easy': '<strong>Tu doar completezi și semnezi formularul online.</strong> Restul îl face asociația: îl depunem noi la ANAF, în numele tău. Nu mai trebuie să tipărești, să trimiți sau să depui nimic.',
      'trk.outNote': '{a} pentru Alex, {b} pentru alți {n} beneficiari',
      'trk.outNote1': '{a} pentru Alex, {b} pentru alt beneficiar',
      'trk.outNote0': 'pentru Alex',
      'trw.out': 'Ajutor acordat',
      'trw.fee': 'Comisioane bancare și Stripe',
      'trw.av': 'Rămași pentru Alex',
      'trw.under': 'sub 1%',
      'trw.note': 'Din {t}: banii primiți, plus {d} dobândă și {c} diferențe de curs.',
      'trw.noteNeg': 'Din {t}: banii primiți, plus {d} dobândă, minus {c} diferențe de curs.',
      'trd.notes': '{n} note',
      'trp.note': 'Diferența de {x} față de strâns minus transferat vine din comisioane ({c}), dobândă ({d}) și diferențe de curs ({f}). Sumele din paranteze sunt rotunjite la leu.',
      'trp.per': 'Strâns și plătit: {p}. Solduri: {d}.',
      'trk.at': 'la {d}',
      'trt.caption': 'Sumele strânse și folosite',
      'trs.updated': 'Actualizat la',
      'projects.title': 'Alte proiecte ale asociației',
      'tr.asof': 'Situația conturilor la',
      'tr.corrected': 'corectat la',
      'tr.checked': 'verificat la',
      'co.accountant': 'Dacă și cât puteți deduce depinde de situația firmei: confirmați cu contabilul firmei.',
      'trs.asof': 'Situația la',
      'trs.total': 'total strâns de asociație',
      'trs.pAlex': 'Alex',
      'trs.pOther': 'Alți beneficiari',
      'trs.pTotal': 'Total',
      'trs.diff': 'Diferența de {x} față de strâns minus plătit vine din comisioane ({c}), dobândă ({d}) și diferențe de curs ({f}). Sumele din paranteze sunt rotunjite la leu.',
      'trt.alex': 'Strâns pentru Alex',
      'trt.other': 'Strâns pentru alți beneficiari',
      'trt.otherNote': 'sponsorizări date de firme pentru anumiți beneficiari',
      'trt.otherPaid': 'Plătite acelor beneficiari, integral',
      'tr.s.alte_cauze': 'Sponsorizări pentru alți beneficiari',
      'br.title': 'De la totalul strâns la sold (în lei)',
      'br.total': 'Total strâns pentru Alex',
      'br.used': 'Folosit pentru tratamentul lui Alex (transferuri ale asociației)',
      'br.int': 'Dobândă la depozitul bancar',
      'br.fees': 'Comisioane bancare și Stripe',
      'br.fx': 'Diferențe de curs valutar',
      'br.bal': 'Sold: în conturile bancare și la Stripe',
      'br.round': 'Sumele sunt rotunjite la leu, așa că rândurile pot diferi de sold cu 1 leu. Calculul la ban: {calc}.',
      'br.special': 'Separat de acest total: {x} din sponsorizări cu destinație specială pentru alți beneficiari, plătite integral acestora (vezi reconcilierea).',
      'rc.b.stripeAv': 'din care disponibil pentru virare în bancă',
      'rc.b.stripePe': 'din care în curs de decontare',
      'trs.spent': 'Cheltuieli',
      'disclaimer.note': '',
      'tr.rates': 'Cursuri BNR din',
      'privacy.note': '',
      'nl.title': 'Primește noutățile pe email',
      'nl.dialogTitle': 'Abonează-te la newsletter',
      'nl.close': 'Închide',
      'nl.note': 'După ce trimiți formularul, caută emailul de confirmare de la contact@brateprietene.ro, și în Spam. Dacă e acolo, marchează-l „Nu este spam”, ca să primești și newsletterul.',
      'nl.frame': 'Formular de abonare la newsletter',
      'tr.updated': 'Transparență · actualizat la',
      'tr.lei': 'lei',
      'tr.s.firme': 'Firme și organizații',
      'tr.s.persoane': 'Transferuri bancare',
      'tr.s.impozit': '3,5% din impozit',
      'tr.s.card': 'Card (Stripe)',
      'tr.u.alex': 'Pentru tratamentul lui Alex',
      'tr.u.alti_pacienti': 'Pentru alți pacienți',
      'tr.u.disponibil': 'În conturi și la Stripe',
      'tr.u.administrativ': 'Funcționarea asociației',
      'co.copyMail': 'Copiază adresa',
      'tax.whenClosed': 'Pentru impozitul pe veniturile din {an}, formularul se depune din ianuarie până pe 25 mai {urm}.',
      'tax.whenOpen': 'Termen: 25 mai {an}, pentru impozitul pe veniturile din {prec}.',
      'js.toc': 'Pe această pagină',
      'js.donate': 'Donează',
      'js.share': 'Distribuie povestea',
      'js.copied': 'Link copiat',
      'js.boxTitle': 'Poți ajuta',
      'js.boxText': 'Prin transfer bancar sau cu cardul, în lei, euro sau dolari. Orice sumă contează, la fel și fiecare distribuire.',
      'bank.copy': 'Copiază',
      'bank.copied': 'Copiat',
      'thanks.title': 'Mulțumim pentru donație!',
      'newsok.title': 'Abonare confirmată',
      'meta.title': 'Asociația Brațe Prietene',
      'lang.label': 'Limba',
      'lang.nota': '', // nota de sub meniu, pentru o limbă cu traducere neverificată (acum: chineza)
      'firms.show': 'Sponsorizare pentru firme',
      'firms.hide': 'Ascunde sponsorizarea pentru firme',
      'js.readStory': 'Citește povestea →',
      'js.loading': 'Se încarcă…',
      'js.ongoing': 'în curs',
      'js.now': 'Aici sunt acum',
      'r230.load': 'Se deschide formularul…',
      'r230.err': 'Formularul nu s-a putut încărca. Încearcă din nou sau scrie-ne la contact@brateprietene.ro.',
      'js.short': 'Pe scurt',
      'js.steps': '{n} etape',
      'trk.split': 'Din cei {t}, {b} erau în bancă și {s} la Stripe. Din suma de la Stripe, {p} erau în curs de decontare.',
      'js.details': 'Detalii',
      'js.gallery': 'Galerie',
      'js.ctaText': 'Poți sprijini acest proiect printr-o donație în contul asociației.',
      'js.ctaButton': 'Susține proiectul',
      'js.notFound': 'Proiectul nu a fost găsit. <a href="./">Înapoi la pagina principală</a>',
      'js.notFoundTitle': 'Proiect negăsit',
      'js.loadError': 'Conținutul nu a putut fi încărcat. Reîncărcați pagina.',
      "meta.discPoveste": "Aceasta este experiența personală a lui Alex, nu un sfat medical. Evoluția bolii și rezultatele tratamentului diferă de la un pacient la altul. Medicamentele din studiile clinice sunt experimentale, iar eligibilitatea o stabilește echipa fiecărui studiu. Orice decizie despre tratament se ia împreună cu medicul. Textul nu a fost revizuit de un medic.",
      "meta.updated": "Ultima actualizare",
      'js.untranslated': '',
      'nav.skip': "Sari la conținut",
      'nav.patientsSub': "Pagini pentru pacienți",
      'js.req': "Completați acest câmp.",
      'js.badEmail': "Adresa de email nu este completă. Exemplu: nume@firma.ro",
      'js.badSum': "Scrieți o sumă de cel puțin 1 leu, cu cel mult două zecimale.",
      'js.badDate': "Data nu este completă.",
      'js.fixFields': "Câmpuri de verificat: ",
      'js.badIban': 'IBAN-ul nu este valid: cifrele de control nu se potrivesc. Verificați dacă nu e o greșeală de tastare.',
      'js.badCui': 'CUI-ul nu este valid: cifra de control nu se potrivește. Verificați dacă nu e o greșeală de tastare.',
      'js.generating': 'Se generează contractul…',
      'js.generated': 'Contractul a fost descărcat. După ce îl semnați, continuați cu pasul 2.',
      'js.genError': 'Contractul nu a putut fi generat. Reîncărcați pagina și încercați din nou, sau scrieți-ne la ',
      'js.mailOpened': 'S-a deschis aplicația de email. Nu uitați să atașați contractul semnat înainte să trimiteți.'
    }
  };

  const NUME = { ro: 'Română', en: 'English', de: 'Deutsch', zh: '中文' };
  const COD = { zh: '中文' }; // pe buton; pentru celelalte limbi, codul din două litere
  // Steaguri desenate (emoji-urile cu steaguri nu apar pe Windows)
  const STEAG = {
    ro: '<svg class="flag" viewBox="0 0 3 2" aria-hidden="true"><rect width="1" height="2" fill="#002B7F"/><rect x="1" width="1" height="2" fill="#FCD116"/><rect x="2" width="1" height="2" fill="#CE1126"/></svg>',
    en: '<svg class="flag" viewBox="0 0 60 30" aria-hidden="true"><clipPath id="fuk"><path d="M0,0 v30 h60 v-30 z"/></clipPath><clipPath id="fuk2"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z"/></clipPath><g clip-path="url(#fuk)"><path d="M0,0 v30 h60 v-30 z" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/><path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#fuk2)" stroke="#C8102E" stroke-width="4"/><path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/><path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>',
    de: '<svg class="flag" viewBox="0 0 5 3" aria-hidden="true"><rect width="5" height="1" fill="#000"/><rect y="1" width="5" height="1" fill="#DD0000"/><rect y="2" width="5" height="1" fill="#FFCE00"/></svg>',
    zh: '<svg class="flag" viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#EE1C25"/><g fill="#FFFF00"><path d="M5 2l.67 2.07h2.18L6.09 5.35l.67 2.08L5 6.15 3.24 7.43l.67-2.08L2.15 4.07h2.18z"/><circle cx="10" cy="2" r=".8"/><circle cx="12" cy="4" r=".8"/><circle cx="12" cy="7" r=".8"/><circle cx="10" cy="9" r=".8"/></g></svg>'
  };
  const original = new Map(); // element → { html, attrs }
  const ascultatori = [];

  function stocare(cheie, valoare) {
    try {
      if (valoare === undefined) return localStorage.getItem(cheie);
      localStorage.setItem(cheie, valoare);
    } catch (e) { /* stocare indisponibilă */ }
    return null;
  }

  // Paginile traduse au și versiuni statice la /en/, /de/ și /zh/<pagină> (generate de tools/limbi.py la publicare)
  const STATICE = ['', 'povestea-lui-alex', 'despre-noi', 'transparenta', 'cere-sprijin', 'acc', 'resurse', 'faq',
    'redirectioneaza-3-5', 'sponsorizare-firme', 'feedback'];
  const pagina = (p) => String(p || '/').replace(/^\/(en|de|zh)(?=\/|$)/, '').replace(/^\//, '').replace(/(index)?\.html$/, '').replace(/\/$/, '');
  // Articolele au versiune statică doar în engleză (/en/articole/…); cele netraduse sunt redirecționate de acolo la română
  const eArticol = (p) => /^articole(\/|$)/.test(p);
  const arEn = () => document.querySelector('head link[rel="alternate"][hreflang="en"]');
  const dinCale = (location.pathname.match(/^\/(en|de|zh)(?:\/|$)/) || [])[1];

  // Ordinea: /en/ sau /de/ din cale → ?lang= din adresă → alegerea salvată → limba browserului → română
  function detecteaza() {
    if (dinCale) { stocare('lang', dinCale); return dinCale; }
    const dinUrl = new URLSearchParams(location.search).get('lang');
    if (LIMBI.includes(dinUrl)) { stocare('lang', dinUrl); return dinUrl; } // limba din link rămâne aleasă și pe paginile următoare
    const salvata = stocare('lang');
    if (LIMBI.includes(salvata)) return salvata;
    // roboții de căutare (Googlebot randează cu browser în engleză) primesc versiunea implicită, română,
    // ca adresa canonică să fie indexată în română; versiunile ?lang=en/de sunt declarate prin hreflang pe paginile traduse
    if (/bot|crawl|spider|slurp|facebookexternalhit|bingpreview/i.test(navigator.userAgent || '')) return 'ro';
    const pref = (navigator.languages || [navigator.language || 'ro']).map((l) => String(l).slice(0, 2).toLowerCase());
    if (pref.includes('ro')) return 'ro'; // românii din diaspora au adesea browserul în altă limbă
    if (pref[0] === 'de') return 'de';
    if (pref[0] === 'zh') return 'zh';
    if (pref[0] === 'en') return 'en';
    return 'ro';
  }

  let limba = detecteaza();

  const dict = (l) => (l === 'ro' ? DICT.ro : (window.I18N_DICT || {})[l]) || {};
  const incarcat = (l) => l === 'ro' || !!(window.I18N_DICT || {})[l];
  const adresaDict = (l) => `/assets/i18n-${l}.js${VERSIUNE ? '?' + VERSIUNE : ''}`;
  function anunta() {
    aplica();
    ascultatori.forEach((fn) => { try { fn(limba); } catch (e) { console.error(e); } });
  }
  // Descarcă traducerea (dacă lipsește), apoi reafișează textele. Fără ea, pagina rămâne în română.
  function incarcaDict(l) {
    if (incarcat(l)) { anunta(); return; }
    const sc = document.createElement('script');
    sc.src = adresaDict(l);
    sc.onload = () => { if (limba === l) anunta(); };
    sc.onerror = () => console.error('traducerea nu s-a încărcat: ' + l);
    document.head.appendChild(sc);
  }

  function t(cheie) {
    const d = dict(limba);
    if (cheie in d) return d[cheie];
    return (DICT.ro && DICT.ro[cheie]) || '';
  }

  function salveazaOriginal(el) {
    if (original.has(el)) return;
    const attrs = {};
    (el.getAttribute('data-i18n-attr') || '').split(',').forEach((p) => {
      const [a] = p.split(':').map((s) => s.trim());
      if (a) attrs[a] = el.getAttribute(a);
    });
    original.set(el, { html: el.innerHTML, attrs });
  }

  function notaLimba() {
    const text = limba === 'ro' || eArticol(pagina(location.pathname)) ? '' : dict(limba)['lang.nota'];
    const main = document.querySelector('main');
    let nota = document.querySelector('.nota-limba');
    if (!text || !main) { if (nota) nota.remove(); return; }
    if (!nota) {
      nota = document.createElement('aside');
      nota.className = 'nota-limba';
      nota.setAttribute('aria-label', dict(limba)['lang.label']);
      main.before(nota);
    }
    if (nota.textContent !== text) nota.textContent = text;
  }

  function aplica(radacina) {
    const root = radacina || document;
    root.querySelectorAll('[data-i18n], [data-i18n-attr]').forEach((el) => {
      salveazaOriginal(el);
      const orig = original.get(el);
      const cheie = el.getAttribute('data-i18n');
      if (cheie) {
        const val = limba === 'ro' ? orig.html : dict(limba)[cheie];
        if (val !== undefined && el.innerHTML !== val) el.innerHTML = val;
      }
      (el.getAttribute('data-i18n-attr') || '').split(',').forEach((p) => {
        const [a, k] = p.split(':').map((s) => s.trim());
        if (!a || !k) return;
        const val = limba === 'ro' ? orig.attrs[a] : dict(limba)[k];
        if (val === null || val === undefined) el.removeAttribute(a); else el.setAttribute(a, val);
      });
    });

    if (!radacina) {
      document.documentElement.lang = HTML_LANG[limba] || limba;
      notaLimba();
      // Pe paginile traduse, adresa canonică pentru ?lang=en/de este versiunea statică /en/ sau /de/ (din hreflang)
      const can = document.querySelector('link[rel="canonical"]');
      const alt = document.querySelector(`link[rel="alternate"][hreflang="${limba}"]`);
      if (can && alt && !dinCale && new URLSearchParams(location.search).get('lang') === limba) can.href = alt.href;
      // Paginile cu titlu propriu: <body data-titlu-cheie="page.x"> → titlul din page.x.title, descrierea din page.x.desc
      const cheiePag = document.body && document.body.dataset.titluCheie;
      if (cheiePag) {
        if (!document.body.dataset.titluRo) document.body.dataset.titluRo = document.title;
        document.title = limba === 'ro' ? document.body.dataset.titluRo : (t(cheiePag + '.title') || document.body.dataset.titluRo);
      }
      // Fără cheie: titlul static din HTML rămâne (paginile de articol)
      const desc = document.querySelector('meta[name="description"]');
      if (desc) {
        if (!desc.dataset.ro) desc.dataset.ro = desc.content;
        // Descrierea unui articol rămâne a lui, nu cea generală a site-ului
        const articol = /\/articole\/[^/]+$/.test(location.pathname);
        desc.content = limba === 'ro' || articol ? desc.dataset.ro : ((cheiePag && t(cheiePag + '.desc')) || t('meta.description'));
      }
      document.querySelectorAll('.lang-switch button').forEach((b) => {
        b.setAttribute('aria-pressed', String(b.dataset.lang === limba));
      });
      const nav = document.querySelector('.lang-switch');
      if (nav) nav.setAttribute('aria-label', t('lang.label'));
      // Linkurile interne păstrează limba aleasă
      document.querySelectorAll('a[data-i18n-link]').forEach((a) => { a.href = link(a.getAttribute('data-i18n-link')); });
    }
  }

  // Link intern în limba aleasă: /en/<pagină> sau /de/<pagină> pentru paginile traduse, altfel ?lang=
  function link(href) {
    const u = new URL(href, location.href);
    if (u.origin === location.origin) {
      const p = pagina(u.pathname);
      u.searchParams.delete('lang');
      if (STATICE.includes(p)) {
        u.pathname = (limba === 'ro' ? '/' : `/${limba}/`) + p;
        return u.pathname + u.search + u.hash;
      }
      u.pathname = (limba === 'en' && eArticol(p) ? '/en/' : '/') + p + (p === 'articole' ? '/' : '');
      if (u.pathname.startsWith('/en/')) return u.pathname + u.search + u.hash;
    }
    if (limba === 'ro') u.searchParams.delete('lang'); else u.searchParams.set('lang', limba);
    // cale absolută, ca linkurile să funcționeze și din subfoldere (de ex. /articole/)
    return (u.origin === location.origin ? u.pathname : u.href.split(/[?#]/)[0]) + u.search + u.hash;
  }

  function seteaza(noua) {
    if (!LIMBI.includes(noua) || noua === limba) return;
    stocare('lang', noua);
    // Pe paginile care au versiuni statice în fiecare limbă, schimbarea limbii deschide versiunea respectivă
    const p = pagina(location.pathname);
    if (STATICE.includes(p) && (dinCale || noua !== 'ro')) {
      location.assign((noua === 'ro' ? '/' : `/${noua}/`) + p + location.hash);
      return;
    }
    limba = noua;
    if (eArticol(p) && (dinCale || (noua === 'en' && arEn()))) { location.assign(link(location.pathname + location.hash)); return; }
    const u = new URL(location.href);
    if (noua === 'ro') u.searchParams.delete('lang'); else u.searchParams.set('lang', noua);
    history.replaceState(null, '', u.pathname + u.search + u.hash);
    incarcaDict(noua);
  }

  function comutator() {
    const loc = document.querySelector('header .lang-slot') || document.querySelector('header .wrap');
    if (!loc || loc.querySelector('.lang-switch')) return;
    const nav = document.createElement('nav');
    nav.className = 'lang-switch';
    nav.innerHTML = LIMBI.map((l) => `<button type="button" data-lang="${l}" lang="${HTML_LANG[l] || l}" title="${NUME[l]}" aria-label="${NUME[l]}" aria-pressed="false">${STEAG[l]}<span>${COD[l] || l.toUpperCase()}</span></button>`).join('');
    nav.addEventListener('click', (e) => {
      const b = e.target.closest('button[data-lang]');
      if (b) seteaza(b.dataset.lang);
    });
    loc.appendChild(nav);
  }

  window.I18N = {
    get lang() { return limba; },
    limbi: LIMBI,
    t,
    link,
    aplica,
    seteaza,
    onChange(fn) { ascultatori.push(fn); }
  };

  // ?lang=en pe un articol tradus duce la versiunea lui în engleză
  if (!dinCale && limba === 'en' && eArticol(pagina(location.pathname)) && arEn() && new URLSearchParams(location.search).get('lang') === 'en') {
    location.replace(link(location.pathname + location.search + location.hash));
    return;
  }

  function init() { comutator(); if (incarcat(limba)) aplica(); else incarcaDict(limba); }
  // Scriptul e încărcat la finalul paginii, deci conținutul există deja: traducem imediat, fără să
  // apară o clipă textul românesc.
  if (document.querySelector('footer')) init(); else document.addEventListener('DOMContentLoaded', init);
})();
