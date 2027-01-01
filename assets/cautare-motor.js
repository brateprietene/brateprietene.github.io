/* Motorul de căutare al site-ului, folosit de pagina Articole (articole-cautare.js) și de căutarea generală (cautare.js).
   Fără diacritice, rădăcini de cuvinte, sinonime, toleranță la greșeli de tastare. Rulează în browser; nu trimite nimic.
   window.MOTOR(limba, { singur }): singur = „cancer” scris singur e o căutare, nu un cuvânt ignorat. */
window.MOTOR = function (limba, { singur = false } = {}) {
  const LIMBI = {
    ro: { stop: 'de la si in cu pe despre ce cum din pentru a al ale o un una care este sunt sau mai fi nu se sa ca prin dupa catre am eu imi mi pot unde cine cat', sufixe: ['urilor', 'ului', 'ilor', 'elor', 'iile', 'lor', 'ele', 'ile', 'ul', 'le', 'ii', 'ea', 'a', 'e', 'i', 'u'], grupuri: [
    ['screening', 'depistare', 'depistat', 'test', 'teste', 'analize', 'controale'],
    ['hpv', 'papiloma'],
    ['colon', 'colorectal', 'intestin', 'polipi', 'colonoscopie'],
    ['san', 'sanul', 'sanului', 'mamar', 'mamografie', 'sani'],
    ['prostata', 'psa'],
    ['dona', 'donez', 'donam', 'doneaza', 'donatie', 'donatii', 'donatia'],
    ['pensie', 'pensionare', 'invaliditate'],
    ['neasigurat', 'neasigurati', 'neasigurata', 'asigurare'],
    ['handicap', 'dizabilitate', 'dizabilitati'],
    ['psiholog', 'psihologic', 'consiliere', 'depresie', 'anxietate', 'emotional'],
    ['strainatate', 'afara', 'extern'],
    ['studiu', 'studii', 'experimental', 'experimentale'],
    ['medicament', 'medicamente', 'pastile', 'leac'],
    ['ovar', 'ovarian', 'ovare'],
    ['col', 'uterin', 'cervical'],
    ['acc', 'adenoid', 'chistic', 'salivar', 'salivare'],
    ['plaman', 'pulmonar', 'plamani'],
    ['fumat', 'tutun', 'tigari', 'nicotina', 'fumatori'],
    ['alcool', 'bauturi'],
    ['alimentatie', 'nutritie', 'dieta', 'mancare', 'hrana', 'alimente'],
    ['fibre', 'fibra', 'microbiom', 'bacterii', 'intestinal'],
    ['statistici', 'cifre', 'date', 'incidenta', 'mortalitate', 'cazuri', 'decese'],
    ['prevenire', 'preventie', 'prevenit', 'previne', 'risc'],
    ['tratament', 'tratamente', 'terapie', 'terapii'],
    ['miscare', 'sport', 'exercitiu', 'activitate'],
    ] },
    en: { stop: 'the of and in on to for a an is are was were it its that this with from by as at or be can what when how about do does not no without my me i am get', sufixe: ['ings', 'ing', 'ies', 'ers', 'er', 'ed', 'es', 's', 'e', 'y'], grupuri: [
    ['screening', 'detection', 'detect', 'test', 'tests', 'checks'],
    ['hpv', 'papilloma'],
    ['colon', 'colorectal', 'bowel', 'polyps', 'colonoscopy'],
    ['breast', 'mammogram', 'mammography'],
    ['prostate', 'psa'],
    ['pension', 'disability'],
    ['uninsured', 'insurance', 'insured'],
    ['psychologist', 'psychological', 'counselling', 'counseling', 'depression', 'anxiety', 'emotional'],
    ['trial', 'trials', 'studies', 'experimental'],
    ['medicine', 'medicines', 'medication', 'drug', 'drugs'],
    ['cervical', 'cervix'],
    ['ovarian', 'ovary', 'ovaries'],
    ['acc', 'adenoid', 'cystic', 'salivary'],
    ['lung', 'lungs', 'pulmonary'],
    ['smoking', 'smoke', 'tobacco', 'cigarettes', 'nicotine', 'smokers'],
    ['alcohol', 'drinking', 'drinks'],
    ['nutrition', 'diet', 'food', 'eating'],
    ['fibre', 'fiber', 'microbiome', 'bacteria', 'gut'],
    ['statistics', 'figures', 'data', 'incidence', 'mortality', 'cases', 'deaths'],
    ['prevention', 'prevent', 'risk'],
    ['treatment', 'treatments', 'therapy', 'therapies'],
    ['exercise', 'sport', 'activity', 'fitness'],
    ] },
    de: { stop: 'der die das den dem des ein eine einer und oder in im am an auf fur mit von zu zur zum ist sind wie was wo wer ich nicht bei aus uber the of and to for', sufixe: ['ungen', 'ung', 'en', 'er', 'es', 'e', 'n', 's'], grupuri: [
    // articolele sunt în engleză și în /de/, deci fiecare grup leagă cuvintele germane de cele englezești
    ['fruherkennung', 'vorsorge', 'untersuchung', 'untersuchungen', 'test', 'screening', 'detection'],
    ['hpv', 'papilloma', 'impfung', 'vaccine', 'vaccination'],
    ['darm', 'darmkrebs', 'darmspiegelung', 'colon', 'colorectal', 'bowel', 'colonoscopy'],
    ['brust', 'brustkrebs', 'mammografie', 'mammographie', 'breast', 'mammogram'],
    ['prostata', 'prostate', 'psa'],
    ['lunge', 'lungen', 'lungenkrebs', 'lung'],
    ['rauchen', 'tabak', 'zigaretten', 'nikotin', 'smoking', 'tobacco'],
    ['alkohol', 'trinken', 'alcohol'],
    ['ernahrung', 'essen', 'diat', 'nutrition', 'diet', 'food'],
    ['ballaststoffe', 'mikrobiom', 'fibre', 'microbiome'],
    ['vorbeugung', 'vorbeugen', 'risiko', 'prevention', 'prevent', 'risk'],
    ['behandlung', 'behandlungen', 'therapie', 'treatment', 'therapy'],
    ['bewegung', 'sport', 'exercise', 'activity'],
    ['zweitmeinung', 'opinion'],
    ['rente', 'invaliditat', 'invaliditatsrente'],
    ['nichtversicherte', 'versicherung', 'krankenkasse', 'versicherte'],
    ['behinderung', 'behinderungsgrad', 'behindert'],
    ['psychologe', 'psychologisch', 'psychologische', 'beratung', 'depression', 'angst', 'emotionale'],
    ['studie', 'studien', 'trial', 'trials'],
    ['medikament', 'medikamente', 'arzneimittel', 'medicine'],
    ['gebarmutterhalskrebs', 'gebarmutterhals', 'cervical'],
    ['eierstockkrebs', 'eierstock', 'ovarian'],
    ['acc', 'adenoid', 'zystisches', 'speicheldruse', 'speicheldrusen', 'salivary'],
    ] },
  };
  const L = LIMBI[limba] || LIMBI.ro;
  // ---- Normalizare și rădăcini ----
  const STOP = new Set(L.stop.split(' '));
  const SUFIXE = L.sufixe;
  const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  const radacina = (w) => {
    if (/^\d+$/.test(w) || w.length <= 4) return w;
    for (const suf of SUFIXE) if (w.endsWith(suf) && w.length - suf.length >= 4) return w.slice(0, -suf.length);
    return w;
  };
  // „cancer” apare în aproape toate articolele, deci nu ajută la căutare
  const cuvinte = (s) => norm(s).split(' ').filter((w) => w && !STOP.has(w));
  const termeniCautare = (s) => {
    const r = [...new Set(cuvinte(s).map(radacina))], fara = r.filter((w) => w !== 'cancer' && w !== 'krebs');
    return fara.length ? fara : (singur ? r : []);
  };

  // Sinonime și termeni înrudiți (în ambele sensuri), ca o căutare să găsească și cuvintele apropiate.
  const GRUPURI = L.grupuri;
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

  // Indexul fiecărui text: rădăcinile cuvintelor din fiecare câmp, cu ponderi diferite.
  const CAMPURI = [['titlu', 6], ['cuvinte', 5], ['categorie', 4], ['rezumat', 3], ['text', 1]];
  const indexeaza = (texte) => texte.map((a) => {
    const campuri = {};
    CAMPURI.forEach(([c]) => { campuri[c] = cuvinte(a[c] || '').map(radacina); });
    return { a, campuri, toate: new Set(Object.values(campuri).flat()) };
  });

  function potrivire(qr, w) {
    if (w === qr) return 1;
    if (qr.length >= 4 && w.startsWith(qr)) return 0.6;
    if ((sinonime.get(qr) || new Set()).has(w)) return 0.5;
    const max = qr.length >= 8 ? 2 : qr.length >= 5 ? 1 : 0;
    // greșelile de tastare: aceeași primă literă, altfel „rauch” ar găsi „auch”
    if (max && w[0] === qr[0] && distanta(qr, w, max) <= max) return 0.4;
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

  return { norm, radacina, cuvinte, termeniCautare, indexeaza, scor, evidentiaza, fragmentDinText };
};
