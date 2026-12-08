/* Butoanele „Copiază” de la transferul bancar */
(function () {
  'use strict';
  const I = window.I18N || { t: (k) => ({ 'bank.copy': 'Copiază', 'bank.copied': 'Copiat' }[k]) };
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
    if (!ok) return;
    b.textContent = I.t('bank.copied');
    b.classList.add('done');
    clearTimeout(b._t);
    b._t = setTimeout(() => { b.textContent = I.t('bank.copy'); b.classList.remove('done'); }, 1800);
  });

  // Zelle: numărul de telefon apare doar după clic
  const zBtn = document.getElementById('zelle-show');
  if (zBtn) {
    zBtn.addEventListener('click', () => {
      const p = ['943', '238', '3530'];
      const tel = document.getElementById('zelle-tel');
      tel.textContent = '+1 (' + p[0] + ') ' + p[1] + '-' + p[2];
      document.getElementById('zelle-copy').setAttribute('data-copy', '+1' + p.join(''));
      document.getElementById('zelle-number').hidden = false;
      zBtn.hidden = true;
    });
  }

  // Donația cu cardul: moneda evidențiată după limba paginii (română → lei, engleză/germană → euro)
  function evidentiaza() {
    const lang = (window.I18N && window.I18N.lang) || 'ro';
    const cur = lang === 'ro' ? 'ron' : 'eur';
    document.querySelectorAll('.currency-pick a[data-cur]').forEach((a) => {
      a.classList.toggle('outline', a.dataset.cur !== cur);
    });
  }
  evidentiaza();
  if (window.I18N) window.I18N.onChange(evidentiaza);
})();
