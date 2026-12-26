/* Pagina /articole: linie a timpului (cele mai noi primele), încărcare treptată la derulare,
   căutare „inteligentă” (fără diacritice, rădăcini de cuvinte, sinonime, toleranță la greșeli de tastare)
   și filtrare pe subiecte. Fără JavaScript, toate articolele rămân vizibile în ordine cronologică. */
(function () {
  const lista = document.getElementById('at-timeline');
  const dateEl = document.getElementById('art-index');
  if (!lista || !dateEl) return;
  const PAS = 3;
  const t = (k, implicit) => (window.I18N && window.I18N.t(k)) || implicit;

  let articole;
  try { articole = JSON.parse(dateEl.textContent); } catch (e) { return; }
  const elemente = new Map([...lista.querySelectorAll('.at-item')].map((li) => [li.dataset.slug, li]));
  const ordineCronologica = articole.map((a) => a.slug);

  const tools = document.querySelector('.at-tools');
  const input = document.getElementById('at-q');
  const sterge = document.querySelector('.at-clear');
  const status = document.getElementById('at-status');
  const maiMult = document.getElementById('at-more');
  const subiecte = [...document.querySelectorAll('.at-topic')];
  tools.hidden = false;

  // ---- Normalizare și rădăcini ----
  const EN = dateEl.dataset.lang === 'en'; // pagina /en/articole/ caută în textele englezești
  const STOP = new Set((EN ? 'the of and in on to for a an is are was were it its that this with from by as at or be can what when how about do does not' : 'de la si in cu pe despre ce cum din pentru a al ale o un una care este sunt sau mai fi nu se sa ca prin dupa catre').split(' '));
  const SUFIXE = EN ? ['ings', 'ing', 'ies', 'ers', 'er', 'ed', 'es', 's', 'e', 'y'] : ['urilor', 'ului', 'ilor', 'elor', 'iile', 'lor', 'ele', 'ile', 'ul', 'le', 'ii', 'ea', 'a', 'e', 'i', 'u'];
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const radacina = (w) => {
    if (/^\d+$/.test(w) || w.length <= 4) return w;
    for (const suf of SUFIXE) if (w.endsWith(suf) && w.length - suf.length >= 4) return w.slice(0, -suf.length);
    return w;
  };
  // „cancer” apare în aproape toate articolele, deci nu ajută la căutare
  const cuvinte = (s) => norm(s).split(' ').filter((w) => w && !STOP.has(w));
  const termeniCautare = (s) => [...new Set(cuvinte(s).map(radacina))].filter((w) => w !== 'cancer');

  // Sinonime și termeni înrudiți (în ambele sensuri), ca o căutare să găsească și cuvintele apropiate.
  const GRUPURI = EN ? [
    ['screening', 'detection', 'detect', 'test', 'tests', 'checks'],
    ['hpv', 'papilloma'],
    ['colon', 'colorectal', 'bowel', 'polyps', 'colonoscopy'],
    ['breast', 'mammogram', 'mammography'],
    ['prostate', 'psa'],
    ['lung', 'lungs', 'pulmonary'],
    ['smoking', 'smoke', 'tobacco', 'cigarettes', 'nicotine', 'smokers'],
    ['alcohol', 'drinking', 'drinks'],
    ['nutrition', 'diet', 'food', 'eating'],
    ['fibre', 'fiber', 'microbiome', 'bacteria', 'gut'],
    ['statistics', 'figures', 'data', 'incidence', 'mortality', 'cases', 'deaths'],
    ['prevention', 'prevent', 'risk'],
    ['treatment', 'treatments', 'therapy', 'therapies'],
    ['exercise', 'sport', 'activity', 'fitness'],
  ] : [
    ['screening', 'depistare', 'depistat', 'test', 'teste', 'analize', 'controale'],
    ['hpv', 'papiloma'],
    ['colon', 'colorectal', 'intestin', 'polipi', 'colonoscopie'],
    ['san', 'mamar', 'mamografie', 'sani'],
    ['prostata', 'psa'],
    ['plaman', 'pulmonar', 'plamani'],
    ['fumat', 'tutun', 'tigari', 'nicotina', 'fumatori'],
    ['alcool', 'bauturi'],
    ['alimentatie', 'nutritie', 'dieta', 'mancare', 'hrana', 'alimente'],
    ['fibre', 'fibra', 'microbiom', 'bacterii', 'intestinal'],
    ['statistici', 'cifre', 'date', 'incidenta', 'mortalitate', 'cazuri', 'decese'],
    ['prevenire', 'preventie', 'prevenit', 'previne', 'risc'],
    ['tratament', 'tratamente', 'terapie', 'terapii'],
    ['miscare', 'sport', 'exercitiu', 'activitate'],
  ];
  const sinonime = new Map();
  GRUPURI.forEach((g) => {
    const r = g.map(radacina);
    r.forEach((w) => sinonime.set(w, new Set([...(sinonime.get(w) || []), ...r.filter((x) => x !== w)])));
  });

  function distanta(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev = Array.from({ length: b.length + 1 }, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i];
      let minRand = i;
      for (let j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (cur[j] < minRand) minRand = cur[j];
      }
      if (minRand > max) return max + 1;
      prev = cur;
    }
    return prev[b.length];
  }

  // Indexul fiecărui articol: rădăcinile cuvintelor din fiecare câmp, cu ponderi diferite.
  const CAMPURI = [['titlu', 6], ['categorie', 4], ['rezumat', 3], ['text', 1]];
  const index = articole.map((a) => {
    const campuri = {};
    CAMPURI.forEach(([c]) => { campuri[c] = cuvinte(a[c] || '').map(radacina); });
    return { a, campuri, toate: new Set(Object.values(campuri).flat()) };
  });

  function potrivire(qr, w) {
    if (w === qr) return 1;
    if (qr.length >= 4 && w.startsWith(qr)) return 0.6;
    if ((sinonime.get(qr) || new Set()).has(w)) return 0.5;
    const max = qr.length >= 8 ? 2 : qr.length >= 5 ? 1 : 0;
    if (max && distanta(qr, w, max) <= max) return 0.4;
    return 0;
  }

  function scor(doc, termeni) {
    let total = 0, gasite = 0;
    const potriviri = new Set();
    termeni.forEach((qr) => {
      let best = 0, pentruTermen = 0;
      CAMPURI.forEach(([c, pondere]) => {
        let n = 0;
        doc.campuri[c].forEach((w) => {
          const p = potrivire(qr, w);
          if (p) { n += p; potriviri.add(w); if (p > best) best = p; }
        });
        pentruTermen += Math.min(n, 5) * pondere;
      });
      if (best) gasite++;
      total += pentruTermen;
    });
    return { total, gasite, potriviri };
  }

  // ---- Afișare ----
  function evidentiaza(text, potriviri) {
    const frag = document.createDocumentFragment();
    text.split(/(\s+)/).forEach((bucata) => {
      const r = radacina(norm(bucata).replace(/\s+/g, ''));
      if (r && potriviri.has(r)) { const m = document.createElement('mark'); m.textContent = bucata; frag.appendChild(m); }
      else frag.appendChild(document.createTextNode(bucata));
    });
    return frag;
  }

  function fragmentDinText(a, potriviri) {
    const fraze = a.text.split(/(?<=[.!?])\s+/);
    const f = fraze.find((fr) => cuvinte(fr).some((w) => potriviri.has(radacina(w))));
    if (!f) return '';
    return f.length > 220 ? f.slice(0, 217).replace(/\s+\S*$/, '') + '…' : f;
  }

  function reseteazaCard(li, a) {
    li.querySelector('.at-title').textContent = a.titlu;
    li.querySelector('.at-sum').textContent = a.rezumat;
    const sn = li.querySelector('.at-snippet');
    sn.hidden = true; sn.textContent = '';
  }

  let ordine = ordineCronologica.slice();
  let afisate = 0;

  function aplicaVizibilitate() {
    const set = new Set(ordine.slice(0, afisate));
    elemente.forEach((li, slug) => { li.hidden = !set.has(slug); });
    maiMult.hidden = afisate >= ordine.length;
  }

  function arataMaiMult() {
    const inainte = afisate;
    afisate = Math.min(ordine.length, afisate + PAS);
    ordine.slice(inainte, afisate).forEach((slug) => elemente.get(slug).classList.add('at-in'));
    aplicaVizibilitate();
  }

  function actualizeaza(dinUtilizator) {
    const q = input.value;
    const cat = (subiecte.find((b) => b.getAttribute('aria-pressed') === 'true') || {}).dataset?.cat || '';
    sterge.hidden = !q;
    const termeni = termeniCautare(q);
    let rezultate = index.filter((d) => !cat || d.a.categorie === cat);
    let partial = false;

    articole.forEach((a) => reseteazaCard(elemente.get(a.slug), a));

    if (termeni.length) {
      let scoruri = rezultate.map((d) => ({ d, ...scor(d, termeni) })).filter((x) => x.gasite > 0);
      const complete = scoruri.filter((x) => x.gasite === termeni.length);
      if (complete.length) scoruri = complete; else partial = scoruri.length > 0;
      scoruri.sort((x, y) => (y.gasite - x.gasite) || (y.total - x.total));
      // doar rezultatele relevante: cel puțin 30% din scorul celui mai bun
      if (scoruri.length) { const prag = scoruri[0].total * 0.3; scoruri = scoruri.filter((x) => x.total >= prag); }
      scoruri.forEach(({ d, potriviri }) => {
        const li = elemente.get(d.a.slug);
        li.querySelector('.at-title').replaceChildren(evidentiaza(d.a.titlu, potriviri));
        li.querySelector('.at-sum').replaceChildren(evidentiaza(d.a.rezumat, potriviri));
        const inVizibil = cuvinte(d.a.titlu + ' ' + d.a.rezumat).some((w) => potriviri.has(radacina(w)));
        if (!inVizibil) {
          const fr = fragmentDinText(d.a, potriviri);
          if (fr) { const sn = li.querySelector('.at-snippet'); sn.replaceChildren(evidentiaza(fr, potriviri)); sn.hidden = false; }
        }
      });
      ordine = scoruri.map((x) => x.d.a.slug);
      afisate = ordine.length; // rezultatele căutării se arată toate
    } else {
      ordine = rezultate.map((d) => d.a.slug);
      afisate = 0;
      arataMaiMult();
    }

    // reordonează în DOM (relevanță la căutare, cronologic altfel)
    ordine.forEach((slug) => lista.appendChild(elemente.get(slug)));
    elemente.forEach((li, slug) => { if (!ordine.includes(slug)) lista.appendChild(li); });
    lista.classList.toggle('is-search', termeni.length > 0);
    aplicaVizibilitate();

    const n = ordine.length;
    if (termeni.length || cat) {
      status.textContent = n === 0
        ? t('art.none', 'Niciun articol nu se potrivește. Încercați alt cuvânt sau alegeți „Toate”.')
        : (partial ? t('art.partial', 'Niciun articol nu conține toți termenii. Cele mai apropiate rezultate:') + ' ' + n
          : n + ' ' + (n === 1 ? t('art.one', 'articol găsit') : t('art.many', 'articole găsite')));
    } else status.textContent = '';

    if (dinUtilizator) {
      const u = new URL(location.href);
      q ? u.searchParams.set('q', q) : u.searchParams.delete('q');
      cat ? u.searchParams.set('subiect', cat) : u.searchParams.delete('subiect');
      history.replaceState(null, '', u);
    }
  }

  let timer;
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(() => actualizeaza(true), 120); });
  input.addEventListener('keydown', (e) => { if (e.key === 'Escape' && input.value) { input.value = ''; actualizeaza(true); } });
  sterge.addEventListener('click', () => { input.value = ''; actualizeaza(true); input.focus(); });
  subiecte.forEach((b) => b.addEventListener('click', () => {
    subiecte.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    actualizeaza(true);
  }));
  maiMult.addEventListener('click', arataMaiMult);

  // Încărcare treptată: când butonul „mai vechi” ajunge pe ecran, se arată următoarele articole.
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((intrari) => {
      if (intrari.some((i) => i.isIntersecting) && !maiMult.hidden) arataMaiMult();
    }, { rootMargin: '0px 0px 200px 0px' }).observe(maiMult);
  }

  // Starea din adresă (?q=…&subiect=…), ca o căutare să poată fi trimisă cuiva.
  const params = new URLSearchParams(location.search);
  if (params.get('q')) input.value = params.get('q');
  const sp = params.get('subiect');
  if (sp) subiecte.forEach((x) => x.setAttribute('aria-pressed', String((x.dataset.cat || '') === sp)));
  actualizeaza(false);
})();
