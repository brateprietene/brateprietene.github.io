/*
 * Detalii de interfață: antetul care se micșorează la derulare și apariția lină a secțiunilor.
 * Dacă utilizatorul a cerut mai puțină mișcare în setările sistemului, animațiile sunt oprite.
 */
(function () {
  'use strict';
  const faraMiscare = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = document.querySelector('header');

  // Browserul din aplicațiile de Android (Instagram, Facebook) mărește numai literele, după setarea telefonului,
  // nu și spațiul din jur: numele asociației și titlurile se rupeau la mijloc de cuvânt. Micșorăm pagina întreagă,
  // dar textul rămâne mai mare decât de obicei, ca să ajute cine are nevoie (1,5 devine 1,15; 2 devine 1,3).
  const proba = document.createElement('span');
  proba.style.cssText = 'position:absolute;visibility:hidden;font-size:100px';
  document.body.appendChild(proba);
  const marire = parseFloat(getComputedStyle(proba).fontSize) / 100;
  proba.remove();
  if (marire > 1.05) {
    const z = ((1 + (marire - 1) * 0.3) / marire).toFixed(3);
    document.documentElement.style.zoom = z;
    document.documentElement.style.setProperty('--z', z);   // ferestrele cât ecranul (100vw) rămân cât ecranul
  }

  // Antetul: mai compact și cu umbră după ce începi să derulezi.
  // Spațiul rezervat sus are mereu înălțimea antetului complet, deci pagina nu se mișcă.
  let compact = false;
  function rezerva() {
    if (!header) return;
    header.classList.add('no-anim');
    header.classList.remove('scrolled');
    const h = header.offsetHeight;          // înălțimea antetului complet
    header.classList.toggle('scrolled', compact);
    void header.offsetHeight;
    header.classList.remove('no-anim');
    document.documentElement.style.setProperty('--header-h', h + 'px');
  }
  function antet() {
    if (!header) return;
    const y = window.scrollY;
    // prag dublu, ca să nu comute încontinuu în jurul aceleiași poziții
    const nou = compact ? y > 8 : y > 48;
    if (nou !== compact) { compact = nou; header.classList.toggle('scrolled', compact); }
  }
  window.addEventListener('scroll', antet, { passive: true });
  let t = null;
  window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(rezerva, 120); });
  antet();
  rezerva();
  // după ce se încarcă fonturile și comutatorul de limbă, înălțimea poate varia puțin
  window.addEventListener('load', rezerva);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(rezerva);

  // Apariția lină a elementelor când intră în ecran
  const SELECTOR = '.feat, .mission .wrap, .support h2, .way, .firms-cta, .toc, .prose > h2, .tl-item, .tl-divider, .cta-box, .support-cta, .thanks-card';
  const obs = (!faraMiscare && 'IntersectionObserver' in window)
    ? new IntersectionObserver((ent) => {
      ent.forEach((e) => {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        obs.unobserve(e.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 })
    : null;

  function reveal(root) {
    if (!obs) return;
    (root || document).querySelectorAll(SELECTOR).forEach((el) => {
      if (el.classList.contains('reveal')) return;
      const r = el.getBoundingClientRect();
      if (r.top < window.innerHeight && r.bottom > 0) return; // deja vizibil: fără animație
      el.classList.add('reveal');
      obs.observe(el);
    });
  }

  window.UI = { reveal };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => reveal(document));
  else reveal(document);
})();

/*
 * Meniul de pe telefon, butonul „Donează” fix de jos, anul din subsol și măsurarea clicurilor importante.
 */
(function () {
  'use strict';

  // Meniul: pe ecrane înguste, butonul ☰ deschide lista de linkuri și comutatorul de limbă
  const btn = document.querySelector('.menu-toggle');
  const nav = document.getElementById('main-nav');
  if (btn && nav) {
    const inchide = (focus) => {
      nav.classList.remove('open');
      btn.setAttribute('aria-expanded', 'false');
      if (focus) btn.focus();
    };
    btn.addEventListener('click', () => {
      const deschis = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(deschis));
      if (deschis) { const prim = nav.querySelector('a'); if (prim) prim.focus(); }
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('open')) inchide(true); });
    document.addEventListener('click', (e) => { if (nav.classList.contains('open') && !nav.contains(e.target) && !btn.contains(e.target)) inchide(false); });
    nav.addEventListener('click', (e) => { if (e.target.closest('a')) inchide(false); });
    // pe ecran lat, meniul e mereu vizibil: starea „deschis” nu mai contează
    window.addEventListener('resize', () => { if (window.innerWidth > 1220) inchide(false); });
  }

  // „Pentru pacienți”: pe ecran lat, lista se deschide la clic; pe telefon e mereu desfășurată (CSS)
  document.querySelectorAll('.nav-grup').forEach((g) => {
    const b = g.querySelector('.nav-grup-btn');
    const ingust = window.matchMedia('(max-width: 1220px)');
    const pune = (da) => b.setAttribute('aria-expanded', String(da || ingust.matches));
    const latime = () => { b.disabled = ingust.matches; pune(ingust.matches); }; // pe telefon e doar titlul listei
    ingust.addEventListener('change', latime);
    latime();
    b.addEventListener('click', () => pune(b.getAttribute('aria-expanded') !== 'true'));
    document.addEventListener('click', (e) => { if (!g.contains(e.target) || e.target.closest('.nav-grup a')) pune(false); });
    g.addEventListener('focusout', (e) => { if (e.relatedTarget && !g.contains(e.relatedTarget)) pune(false); });
    g.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !ingust.matches && b.getAttribute('aria-expanded') === 'true') { pune(false); b.focus(); } });
  });

  // Anul din subsol
  const an = document.getElementById('y');
  if (an) an.textContent = new Date().getFullYear();

  // Analiză fără cookie-uri (Umami). INACTIVĂ cât timp `id` e gol. Pentru activare:
  //  1. completați script + id de la cloud.umami.is (regiunea UE);
  //  2. în tools/csp.py, ANALITICA = ['https://<gazda scriptului>'], apoi python3 tools/csp.py;
  //  3. actualizați secțiunea 5 din Politica de confidențialitate (textul e în tools/AUDIT-2026-12.md).
  // Nu se încarcă pe paginile sensibile și nici pentru vizitatorii care cer să nu fie urmăriți (GPC/DNT).
  const ANALITICA = { script: '', id: '' };
  const FARA_ANALIZA = /\/(cere-sprijin|feedback|multumim|acc|resurse|povestea-lui-alex|proiect)(\.html)?\/?$/;
  if (ANALITICA.script && ANALITICA.id && !FARA_ANALIZA.test(location.pathname)
      && navigator.globalPrivacyControl !== true && navigator.doNotTrack !== '1' && window.doNotTrack !== '1') {
    const s = document.createElement('script');
    s.defer = true; s.src = ANALITICA.script;
    s.dataset.websiteId = ANALITICA.id;
    s.dataset.domains = 'brateprietene.ro';   // nu numără testele locale
    s.dataset.excludeSearch = 'true';         // nu înregistrează parametrii din adresă
    s.dataset.doNotTrack = 'true';
    document.head.appendChild(s);
  }

  // Măsurarea clicurilor (fără date personale): trimite doar numele evenimentului, și numai dacă pe site
  // este activ un instrument de analiză (Umami, Plausible, Google Analytics sau Google Tag Manager).
  function trimite(nume) {
    if (FARA_ANALIZA.test(location.pathname)) return;
    try {
      if (window.umami && typeof window.umami.track === 'function') window.umami.track(nume);
      if (typeof window.plausible === 'function') window.plausible(nume);
      if (typeof window.gtag === 'function') window.gtag('event', nume);
      else if (Array.isArray(window.dataLayer)) window.dataLayer.push({ event: nume });
    } catch (e) { /* analiza nu trebuie să strice nimic */ }
  }
  document.addEventListener('click', (e) => {
    const el = e.target.closest('[data-track]');
    if (el) trimite(el.dataset.track);
  });
  const vazute = document.querySelectorAll('[data-track-view]');
  if (vazute.length && 'IntersectionObserver' in window) {
    const o = new IntersectionObserver((ent) => {
      ent.forEach((e) => { if (e.isIntersecting && e.target.offsetHeight) { trimite(e.target.dataset.trackView); o.unobserve(e.target); } });
    }, { threshold: 0.4 });
    vazute.forEach((x) => o.observe(x));
  }
  window.UI = Object.assign(window.UI || {}, { track: trimite });
})();

/*
 * Ancora din adresă (de exemplu ./#sustine din butonul „Donează”): după ce se încarcă tot,
 * pagina revine la ea, în caz că între timp conținutul s-a mișcat. Nu intervine dacă vizitatorul a derulat deja.
 */
(function () {
  'use strict';
  if (location.hash.length < 2) return;
  let atins = false;
  ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach((ev) => window.addEventListener(ev, () => { atins = true; }, { once: true, passive: true }));
  const reia = () => {
    if (atins) return;
    let el = null;
    try { el = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) { return; }
    if (el) el.scrollIntoView({ block: 'start', behavior: 'instant' });
  };
  window.addEventListener('load', () => { reia(); setTimeout(reia, 500); });
})();

/* Tabelele care derulează orizontal: focus cu tastatura și nume accesibil; celulele goale din antet devin celule simple */
(function () {
  const nume = (w) => {
    const cap = w.querySelector('caption');
    if (cap && cap.textContent.trim()) return cap.textContent.trim();
    let el = w.previousElementSibling;
    while (el && !/^H[2-4]$/.test(el.tagName)) el = el.previousElementSibling;
    return el ? el.textContent.trim() : 'Tabel';
  };
  function pregateste(root) {
    const folosite = {};
    (root.querySelectorAll ? root : document).querySelectorAll('.table-wrap').forEach((w) => {
      if (!w.hasAttribute('tabindex')) w.setAttribute('tabindex', '0');
      w.setAttribute('role', 'region');
      const n = nume(w);
      folosite[n] = (folosite[n] || 0) + 1;
      w.setAttribute('aria-label', folosite[n] > 1 ? `${n} (${folosite[n]})` : n);
      w.querySelectorAll('thead th').forEach((th) => {
        if (th.textContent.trim()) return;
        const td = document.createElement('td'); td.className = 'th-empty'; th.replaceWith(td);
      });
    });
    // Butonul fix „Donează” stă într-un <aside>, ca tot conținutul paginii să fie într-o zonă (landmark)
    document.querySelectorAll('.float-donate').forEach((el) => {
      if (el.parentElement.tagName === 'ASIDE') return;
      const a = document.createElement('aside');
      a.setAttribute('aria-label', (window.I18N && window.I18N.t('nav.donate')) || 'Donează');
      el.parentNode.insertBefore(a, el); a.appendChild(el);
    });
  }
  const start = () => {
    pregateste(document);
    new MutationObserver((m) => { if (m.some((x) => x.addedNodes.length)) pregateste(document); })
      .observe(document.body, { childList: true, subtree: true });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

/* Datele din blocurile „Despre această pagină”, în limba aleasă */
(function () {
  const loc = () => ({ ro: 'ro-RO', en: 'en-GB', de: 'de-DE' }[(window.I18N && window.I18N.lang) || 'ro'] || 'ro-RO');
  const aplica = () => document.querySelectorAll('time[data-loc-date]').forEach((t) => {
    const d = t.getAttribute('datetime');
    if (d) t.textContent = new Date(d + 'T12:00:00').toLocaleDateString(loc(), { day: 'numeric', month: 'long', year: 'numeric' });
  });
  const start = () => { aplica(); if (window.I18N && window.I18N.onChange) window.I18N.onChange(aplica); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

// Newsletter: formularul Brevo se încarcă într-o fereastră, doar când vizitatorul îl cere
// (butonul „Newsletter” din antet, subsol sau prima pagină, ori adresa cu #newsletter).
(function () {
  'use strict';
  const FORMULAR = 'https://d568a95a.sibforms.com/v2/serve/MUIFAGimLnDn4fGxoxTpA6mlrDDmlQ5eYfkFzp27iNqHcJbgMYN6ky1d6n6iGLlngCI4WFzBp80nbmdKXET29cu_u7YfesmiWnI-m-wwqWVw7eCeyywM6Z76k8HkcfRLMuuI4UYfg5B2LrOwq7K2BT4jEYZBG7vcxhkyggyhlj3LDUYfmJLDCdeelH9TQ7Syn_v1diKx33c2YvvNCw==';
  const t = (k, implicit) => (window.I18N && window.I18N.t(k)) || implicit;
  let dlg = null;
  function fereastra() {
    if (dlg) return dlg;
    dlg = document.createElement('dialog');
    dlg.className = 'nl-dialog';
    dlg.setAttribute('aria-labelledby', 'nl-dialog-title');
    dlg.innerHTML = '<div class="nl-dialog-head"><h2 id="nl-dialog-title" class="sr-only"></h2><button type="button" class="nl-close" aria-label=""><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button></div><p class="nl-note"></p><iframe class="nl-frame" title="" referrerpolicy="strict-origin-when-cross-origin"></iframe>';
    dlg.querySelector('.nl-close').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', () => { if (location.hash === '#newsletter') history.replaceState(null, '', location.pathname + location.search); });
    document.body.appendChild(dlg);
    return dlg;
  }
  function texte(d) {
    d.querySelector('#nl-dialog-title').textContent = t('nl.dialogTitle', 'Newsletter');
    d.querySelector('.nl-close').setAttribute('aria-label', t('nl.close', 'Închide'));
    d.querySelector('.nl-note').textContent = t('nl.note', '');
    d.querySelector('.nl-frame').title = t('nl.frame', 'Formular de abonare la newsletter');
  }
  // Focusul trebuie să ajungă în fereastră și când pagina s-a deschis direct cu #newsletter (adresa scurtă):
  // atunci browserul mută focusul înapoi pe pagină, după ce fereastra e deja deschisă.
  function laFereastra() {
    if (dlg && dlg.open && !dlg.contains(document.activeElement)) dlg.querySelector('.nl-close').focus();
  }
  function deschide(e) {
    if (e) e.preventDefault();
    const d = fereastra();
    texte(d);
    const f = d.querySelector('.nl-frame');
    if (!f.getAttribute('src')) f.src = FORMULAR;
    if (!d.open) d.showModal();
    laFereastra();
    ascundeInvitatia();
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('[data-newsletter]');
    if (!a) return;
    const nav = document.getElementById('main-nav');
    if (nav && nav.classList.contains('open')) { const b = document.querySelector('.menu-toggle'); if (b) b.click(); }
    deschide(e);
  });
  // Invitația discretă, o singură dată, la prima vizită. Nu identificăm pe nimeni: browserul reține doar
  // „nl-invitatie=da” (localStorage), nimic nu se trimite, iar Brevo se încarcă abia la clic.
  // Apare numai pe paginile de mai jos; niciodată pe Cere sprijin, ACC, Feedback, Mulțumim, 3,5%, firme sau paginile juridice.
  const CU_INVITATIE = /^\/((en|de)\/?)?((index|despre-noi|transparenta|povestea-lui-alex|faq|resurse)(\.html)?|articole(\/.*)?)?$/;
  // Doar în română, pentru că newsletterul e scris în română.
  const inRomana = () => !window.I18N || window.I18N.lang === 'ro';
  const INTARZIERE = 2000;
  let invitatie = null;
  function vazuta() { try { return localStorage.getItem('nl-invitatie') === 'da'; } catch (e) { return true; } } // fără stocare nu insistăm
  function noteaza() { try { localStorage.setItem('nl-invitatie', 'da'); } catch (e) { /* stocare indisponibilă */ } }
  function ascundeInvitatia() { noteaza(); if (invitatie) { invitatie.remove(); invitatie = null; } }
  function texteInvitatie() {
    if (!invitatie) return;
    if (!inRomana()) { invitatie.remove(); invitatie = null; return; }
    invitatie.setAttribute('aria-label', t('nl.dialogTitle', 'Newsletter'));
    invitatie.querySelector('strong').textContent = 'Prima dată aici?';
    invitatie.querySelector('.nl-invite-text').textContent = 'Primește noutățile noastre pe email, de regulă o dată pe lună.';
    invitatie.querySelector('.nl-invite-go').textContent = t('nl.button', 'Abonează-te');
    invitatie.querySelector('.nl-invite-x').setAttribute('aria-label', t('nl.close', 'Închide'));
  }
  function invita() {
    if (vazuta() || invitatie || !inRomana()) return;
    const nav = document.getElementById('main-nav');
    // nu deranjăm: fereastră deschisă, meniu deschis, filă în fundal sau cineva care tocmai scrie
    if (document.hidden || document.querySelector('dialog[open]') || (nav && nav.classList.contains('open'))
      || /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName || '')) { setTimeout(invita, 2000); return; }
    noteaza();
    invitatie = document.createElement('aside');
    invitatie.className = 'nl-invite';
    invitatie.innerHTML = '<button type="button" class="nl-invite-open" data-newsletter><strong></strong><span class="nl-invite-text"></span><span class="nl-invite-go"></span></button>'
      + '<button type="button" class="nl-close nl-invite-x"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/></svg></button>';
    texteInvitatie();
    invitatie.querySelector('.nl-invite-x').addEventListener('click', ascundeInvitatia);
    document.body.appendChild(invitatie);
  }
  // La navigarea cu tastatura, invitația se dă la o parte când ar acoperi elementul pe care se află cursorul
  document.addEventListener('focusin', (e) => {
    if (!invitatie || invitatie.contains(e.target)) return;
    const a = invitatie.getBoundingClientRect(), r = e.target.getBoundingClientRect();
    invitatie.classList.toggle('la-o-parte', r.left < a.right && r.right > a.left && r.top < a.bottom && r.bottom > a.top);
  });
  if (window.I18N && window.I18N.onChange) window.I18N.onChange(texteInvitatie);
  if (CU_INVITATIE.test(location.pathname) && !vazuta()) setTimeout(invita, INTARZIERE);

  if (location.hash === '#newsletter') {
    deschide();
    window.addEventListener('load', () => { laFereastra(); setTimeout(laFereastra, 600); });
  }
  window.addEventListener('hashchange', () => { if (location.hash === '#newsletter') deschide(); });
})();

/* Subsol: înscrierea în Registrul entităților/unităților de cult, verificată automat (content/anaf.json, tools/anaf.py) */
(function () {
  'use strict';
  const el = document.getElementById('anaf-status');
  if (!el) return;
  let date = null;
  const aplica = async () => {
    const I = window.I18N;
    if (!I) return;
    try {
      if (!date) {
        const r = await fetch('/content/anaf.json', { cache: 'no-cache' });
        if (!r.ok) return;
        date = await r.json();
      }
      if (!date || date.in_registru !== true || !date.verificat) { el.hidden = true; return; }
      const loc = { ro: 'ro-RO', en: 'en-US', de: 'de-DE' }[I.lang] || 'ro-RO';
      const zi = (x) => new Date(x + 'T12:00:00').toLocaleDateString(loc, { day: 'numeric', month: 'long', year: 'numeric' });
      const text = I.t('anaf.ok');
      if (!text) return;
      const din = date.inscris_din ? I.t('anaf.din').replace('{data}', zi(date.inscris_din)) : '';
      el.textContent = text.replace('{data}', zi(date.verificat)).replace('{din}', din);
      el.hidden = false;
    } catch (e) { /* rămâne textul scris static */ }
  };
  aplica();
  if (window.I18N && window.I18N.onChange) window.I18N.onChange(aplica);
})();

/* Căutarea din tot site-ul: butoanele cu data-cauta (lupa din meniu, câmpul de pe prima pagină) și tasta „/”.
   Codul și textele se descarcă numai la prima deschidere. */
(function () {
  'use strict';
  const V = ((document.currentScript && document.currentScript.src) || '').split('?')[1] || '';
  let gata = null;
  const script = (nume) => new Promise((da, nu) => {
    const s = document.createElement('script');
    s.src = `/assets/${nume}.js${V ? '?' + V : ''}`;
    s.onload = da;
    s.onerror = () => { s.remove(); nu(new Error(nume)); };
    document.head.appendChild(s);
  });
  const incarca = () => (gata = gata || (window.MOTOR ? Promise.resolve() : script('cautare-motor')).then(() => script('cautare')).catch((e) => { gata = null; throw e; }));
  const deschide = () => incarca().then(() => window.CAUTARE.deschide()).catch((e) => console.error(e));
  document.querySelectorAll('[data-cauta]').forEach((b) => {
    b.addEventListener('click', deschide);
    // descărcarea începe când degetul sau cursorul atinge butonul, ca fereastra să se deschidă imediat
    ['pointerenter', 'pointerdown', 'focus'].forEach((ev) => b.addEventListener(ev, () => incarca().catch(() => {}), { once: true, passive: true }));
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]') || e.target.closest('input, textarea, select, [contenteditable]')) return;
    e.preventDefault();
    deschide();
  });
})();

/* Întrebări frecvente: /faq#i3 (din căutare) deschide a treia întrebare */
(function () {
  'use strict';
  const arata = () => {
    const m = /^#i(\d+)$/.exec(location.hash);
    const d = m && document.querySelectorAll('.faq-list details')[m[1] - 1];
    if (!d) return;
    d.open = true;
    d.querySelector('summary').focus({ preventScroll: true });
    d.scrollIntoView({ block: 'center', behavior: 'instant' });
  };
  window.addEventListener('load', arata);
  window.addEventListener('hashchange', arata);
  if (window.I18N && window.I18N.onChange) window.I18N.onChange(arata);
})();
