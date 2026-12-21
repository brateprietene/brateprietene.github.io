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
      if (!date) { const r = await fetch('/content/acc.json', { cache: 'no-cache' }); if (!r.ok) return; date = await r.json(); }
      const v = { ...(date.ro || {}) };
      const tr = date[I.lang] || {};
      Object.keys(tr).forEach((k) => { if (tr[k]) v[k] = tr[k]; });
      document.getElementById('acc-titlu').textContent = v.titlu || '';
      document.getElementById('acc-rezumat').textContent = v.rezumat || '';
      const t = document.getElementById('acc-text');
      t.innerHTML = window.marked.parse(v.text || '');
      // imaginile din text au căi relative (assets/…): le facem absolute, ca să meargă și din /en/ și /de/
      t.querySelectorAll('img[src^="assets/"]').forEach((i) => { i.setAttribute('src', '/' + i.getAttribute('src')); });
      t.querySelectorAll('a[href^="assets/"]').forEach((x) => { x.setAttribute('href', '/' + x.getAttribute('href')); });
      t.querySelectorAll('a[href^="http"]').forEach((a) => { a.target = '_blank'; a.rel = 'noopener'; });
      t.querySelectorAll('a[href^="./"]').forEach((a) => { if (I.link) a.href = I.link(a.getAttribute('href')); });
      wrapTabele(t);
      // ancora pentru „Surse” din blocul de informații de sus
      const hs = [...t.querySelectorAll('h2')].find((h) => /^(Surse|Sources|Quellen)$/i.test(h.textContent.trim()));
      if (hs) hs.id = 'surse';
      const act = document.getElementById('acc-actualizat');
      if (act && v.actualizat) { act.setAttribute('datetime', v.actualizat); act.textContent = new Date(v.actualizat + 'T12:00:00').toLocaleDateString({ ro: 'ro-RO', en: 'en-GB', de: 'de-DE' }[I.lang] || 'ro-RO', { day: 'numeric', month: 'long', year: 'numeric' }); }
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
