/* Pagina despre ACC: textul din content/acc.json, în limba aleasă (româna e deja în HTML) */
(function () {
  const I = window.I18N || { lang: 'ro', onChange() {} };
  let date = null;
  const wrapTabele = (el) => el.querySelectorAll('table').forEach((t) => {
    if (t.parentElement.classList.contains('table-wrap')) return;
    const w = document.createElement('div'); w.className = 'table-wrap';
    t.parentNode.insertBefore(w, t); w.appendChild(t);
  });
  async function arata() {
    try {
      if (!date) { const r = await fetch('content/acc.json', { cache: 'no-cache' }); if (!r.ok) return; date = await r.json(); }
      const v = { ...(date.ro || {}) };
      const tr = date[I.lang] || {};
      Object.keys(tr).forEach((k) => { if (tr[k]) v[k] = tr[k]; });
      document.getElementById('acc-titlu').textContent = v.titlu || '';
      document.getElementById('acc-rezumat').textContent = v.rezumat || '';
      const t = document.getElementById('acc-text');
      t.innerHTML = window.marked.parse(v.text || '');
      t.querySelectorAll('a[href^="http"]').forEach((a) => { a.target = '_blank'; a.rel = 'noopener'; });
      t.querySelectorAll('a[href^="./"]').forEach((a) => { if (I.link) a.href = I.link(a.getAttribute('href')); });
      wrapTabele(t);
      if (!document.body.dataset.titluRo) document.body.dataset.titluRo = document.title;
      document.title = I.lang === 'ro' ? document.body.dataset.titluRo : (v.titlu || '') + ' | ' + (I.t ? I.t('meta.title') : 'Asociația Brațe Prietene');
      const desc = document.querySelector('meta[name="description"]');
      if (desc && I.lang !== 'ro' && v.rezumat) desc.content = v.rezumat;
    } catch (e) { console.error(e); }
  }
  wrapTabele(document.getElementById('acc-text'));
  arata();
  I.onChange(arata);
})();
