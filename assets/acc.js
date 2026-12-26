/* Pagina despre ACC: textul din content/acc.json, în limba aleasă (româna e deja în HTML) */
(function () {
  const I = window.I18N || { lang: 'ro', onChange() {} };
  let date = null;
  const wrapTabele = (el) => el.querySelectorAll('table').forEach((t) => {
    if (t.parentElement.classList.contains('table-wrap')) return;
    const w = document.createElement('div'); w.className = 'table-wrap';
    t.parentNode.insertBefore(w, t); w.appendChild(t);
  });
  const pliaza = (t, titlu, id) => {
    const h = [...t.querySelectorAll('h2')].find((x) => titlu.test(x.textContent.trim()));
    const l = h && h.nextElementSibling;
    if (!l || l.tagName !== 'UL') return;
    const d = document.createElement('details'); d.className = 'acc-pliat'; d.id = id;
    const s = document.createElement('summary');
    h.removeAttribute('id'); h.before(d); s.append(h); d.append(s, l);
    h.insertAdjacentHTML('beforeend', ` <span class="acc-nr">(${l.children.length})</span>`);
    if (location.hash === '#' + id) d.open = true;
  };
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href="#surse"], a[href="#glosar"]');
    const d = a && document.getElementById(a.hash.slice(1));
    if (d && d.tagName === 'DETAILS') d.open = true;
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
      // Glosarul și sursele stau în secțiuni care se deschid; #surse rămâne ancora blocului de informații de sus
      pliaza(t, /^(Glosar|Glossary|Glossar)$/i, 'glosar');
      pliaza(t, /^(Surse|Sources|Quellen)$/i, 'surse');
      const act = document.getElementById('acc-actualizat');
      if (act && v.actualizat) { act.setAttribute('datetime', v.actualizat); act.textContent = new Date(v.actualizat + 'T12:00:00').toLocaleDateString({ ro: 'ro-RO', en: 'en-GB', de: 'de-DE', zh: 'zh-CN' }[I.lang] || 'ro-RO', { day: 'numeric', month: 'long', year: 'numeric' }); }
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
