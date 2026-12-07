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
})();
