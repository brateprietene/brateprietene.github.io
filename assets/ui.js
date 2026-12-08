/*
 * Detalii de interfață: antetul care se micșorează la derulare și apariția lină a secțiunilor.
 * Dacă utilizatorul a cerut mai puțină mișcare în setările sistemului, animațiile sunt oprite.
 */
(function () {
  'use strict';
  const faraMiscare = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = document.querySelector('header');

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
    document.body.style.paddingTop = h + 'px';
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
  const SELECTOR = '.feat, .mission .wrap, .support h2, .way, .firms-cta, #contact h2, #contact .item, .toc, .prose > h2, .tl-item, .tl-divider, .cta-box, .support-cta, .thanks-card';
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
