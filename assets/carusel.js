/* Caruselul de articole de pe prima pagină: derulare automată lentă, care se oprește când
   vizitatorul interacționează, când secțiunea nu e vizibilă sau când sistemul cere mișcare redusă. */
(function () {
  const track = document.getElementById('art-track');
  if (!track) return;
  const ctrl = document.querySelector('.art-controls');
  const pauseBtn = ctrl && ctrl.querySelector('.art-pause');
  const redus = window.matchMedia('(prefers-reduced-motion: reduce)');
  const INTERVAL = 5000;
  let oprit = redus.matches;      // oprit de vizitator (buton) sau de preferința de mișcare redusă
  let suspendat = false;          // hover, focus, atingere
  let vizibil = false;
  let timer = null;

  const t = (k, implicit) => (window.I18N && window.I18N.t(k)) || implicit;
  // În engleză și germană: titlul și coperta traduse; un articol fără traducere nu apare (la fel face tools/limbi.py pentru /en/ și /de/)
  const carduri = [...track.querySelectorAll('li')].map((li) => {
    const titlu = li.querySelector('.art-card-title'), img = li.querySelector('img');
    return { li, titlu, img, ro: titlu.textContent, src: img && img.getAttribute('src') };
  });
  function limbaCardurilor() {
    const en = !!window.I18N && window.I18N.lang !== 'ro';
    if (!en && track.lang === 'en') return; // pagina /en/ e deja tradusă
    if (!en && track.dataset.limba !== 'en') return;
    track.dataset.limba = track.lang = en ? 'en' : 'ro';
    carduri.forEach(({ li, titlu, img, ro, src }) => {
      li.hidden = en && !li.dataset.en;
      titlu.textContent = (en && li.dataset.en) || ro;
      if (img) img.setAttribute('src', en && li.dataset.en ? src.replace(/-(card|640)\.webp$/, '-card-en.webp') : src);
    });
  }
  limbaCardurilor();
  if (window.I18N) window.I18N.onChange(limbaCardurilor);
  const pas = () => {
    const card = track.querySelector('li');
    if (!card) return track.clientWidth;
    const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
    return card.getBoundingClientRect().width + gap;
  };
  const laFinal = () => track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
  const comportament = () => (redus.matches ? 'auto' : 'smooth');

  function mergi(dir) {
    if (dir > 0 && laFinal()) track.scrollTo({ left: 0, behavior: comportament() });
    else if (dir < 0 && track.scrollLeft <= 4) track.scrollTo({ left: track.scrollWidth, behavior: comportament() });
    else track.scrollBy({ left: dir * pas(), behavior: comportament() });
  }

  function actualizeaza() {
    clearInterval(timer);
    timer = null;
    if (!oprit && !suspendat && vizibil && !document.hidden && track.scrollWidth > track.clientWidth + 4) {
      timer = setInterval(() => mergi(1), INTERVAL);
    }
    if (pauseBtn) {
      pauseBtn.setAttribute('aria-pressed', String(oprit));
      pauseBtn.setAttribute('aria-label', oprit ? t('art.play', 'Pornește derularea automată') : t('art.pause', 'Oprește derularea automată'));
      pauseBtn.classList.toggle('is-paused', oprit);
    }
  }

  if (ctrl) {
    ctrl.hidden = false;
    ctrl.addEventListener('click', (e) => {
      const b = e.target.closest('button');
      if (!b) return;
      if (b === pauseBtn) { oprit = !oprit; actualizeaza(); return; }
      mergi(Number(b.dataset.dir));
      actualizeaza(); // repornește intervalul după un pas manual
    });
  }

  const zona = track.closest('.art-carousel');
  zona.addEventListener('mouseenter', () => { suspendat = true; actualizeaza(); });
  zona.addEventListener('mouseleave', () => { suspendat = false; actualizeaza(); });
  zona.addEventListener('focusin', () => { suspendat = true; actualizeaza(); });
  zona.addEventListener('focusout', (e) => { if (!zona.contains(e.relatedTarget)) { suspendat = false; actualizeaza(); } });
  // La atingere (mobil) vizitatorul preia controlul: derularea automată se oprește definitiv.
  track.addEventListener('touchstart', () => { oprit = true; actualizeaza(); }, { passive: true });
  track.addEventListener('wheel', (e) => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { oprit = true; actualizeaza(); } }, { passive: true });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver((intrari) => { vizibil = intrari[0].isIntersecting; actualizeaza(); }, { threshold: 0.4 }).observe(track);
  } else { vizibil = true; }
  document.addEventListener('visibilitychange', actualizeaza);
  redus.addEventListener && redus.addEventListener('change', () => { if (redus.matches) oprit = true; actualizeaza(); });
  if (window.I18N && window.I18N.onChange) window.I18N.onChange(actualizeaza);
  actualizeaza();
})();
