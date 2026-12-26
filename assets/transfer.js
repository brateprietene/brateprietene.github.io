/* Butoanele „Copiază” de la transferul bancar */
(function () {
  'use strict';
  const I = window.I18N || { t: (k) => ({ 'bank.copy': 'Copiază', 'bank.copied': 'Copiat' }[k]) };
  // Cititoarele de ecran: butoanele au aria-label, deci schimbarea textului în „Copiat” nu se aude; o anunțăm separat
  const anunt = document.createElement('p');
  anunt.id = 'copy-status'; anunt.className = 'sr-only'; anunt.setAttribute('role', 'status');
  document.body.appendChild(anunt);
  const spune = (t) => { anunt.textContent = ''; setTimeout(() => { anunt.textContent = t; }, 50); };
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('button.copy[data-copy]');
    if (!b) return;
    const text = b.getAttribute('data-copy');
    let ok = false;
    try { await navigator.clipboard.writeText(text); ok = true; } catch (err) {
      const ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
      ta.remove();
    }
    if (!ok) {
      // Copierea a fost blocată de browser: selectăm textul, ca vizitatorul să-l poată copia manual
      const code = b.parentElement && b.parentElement.querySelector('code');
      if (code) { const r = document.createRange(); r.selectNodeContents(code); const s = window.getSelection(); s.removeAllRanges(); s.addRange(r); }
      b.textContent = I.t('bank.copyManual') || 'Selectat: Ctrl+C';
      spune(b.textContent);
      clearTimeout(b._t);
      b._t = setTimeout(() => { b.textContent = I.t(b.dataset.i18n || 'bank.copy'); }, 3000);
      return;
    }
    // Numele evenimentului vine din cheia etichetei (copy.ibanRon → copy_iban_ron); se trimite doar dacă există un instrument de analiză
    const k = ((b.getAttribute('data-i18n-attr') || '').match(/aria-label:copy\.(\w+)/) || [])[1];
    const ev = b.dataset.trackCopy || (k ? 'copy_' + k.replace(/[A-Z]/g, (c) => '_' + c.toLowerCase()) : 'copy');
    if (window.UI && window.UI.track) window.UI.track(ev);
    b.textContent = I.t('bank.copied');
    spune(b.textContent);
    b.classList.add('done');
    clearTimeout(b._t);
    b._t = setTimeout(() => { b.textContent = I.t(b.dataset.i18n || 'bank.copy'); b.classList.remove('done'); }, 1800);
  });

  // Donația cu cardul: moneda evidențiată după limba paginii (română → lei, engleză și chineză → dolari, germană → euro)
  function evidentiaza() {
    const lang = (window.I18N && window.I18N.lang) || 'ro';
    const cur = { ro: 'ron', en: 'usd', de: 'eur', zh: 'usd' }[lang] || 'ron';
    document.querySelectorAll('.currency-pick a[data-cur]').forEach((a) => {
      a.classList.toggle('outline', a.dataset.cur !== cur);
    });
  }
  evidentiaza();
  if (window.I18N) window.I18N.onChange(evidentiaza);

  // Formularul 230: termenul potrivit pentru data de azi (1 ianuarie – 25 mai: anul trecut; altfel: anul în curs, depus anul viitor)
  function termen230() {
    const el = document.getElementById('tax-when');
    if (!el || !window.I18N) return;
    const azi = new Date();
    const an = azi.getFullYear();
    const deschis = azi.getMonth() < 4 || (azi.getMonth() === 4 && azi.getDate() <= 25);
    const t = window.I18N.t(deschis ? 'tax.whenOpen' : 'tax.whenClosed');
    el.textContent = t.replace('{an}', an).replace('{prec}', an - 1).replace('{urm}', an + 1);
  }
  termen230();
  if (window.I18N) window.I18N.onChange(termen230);
})();
