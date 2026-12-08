/*
 * Detalii de interfață: antetul care se micșorează la derulare și apariția lină a secțiunilor.
 * Dacă utilizatorul a cerut mai puțină mișcare în setările sistemului, animațiile sunt oprite.
 */
(function () {
  'use strict';
  const faraMiscare = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = document.querySelector('header');

  // Antetul: mai compact și cu umbră după primii pixeli derulați
  let ultim = null;
  function antet() {
    const sus = window.scrollY > 12;
    if (sus !== ultim && header) { header.classList.toggle('scrolled', sus); ultim = sus; }
  }
  window.addEventListener('scroll', antet, { passive: true });
  antet();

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
