/*
 * Afișează proiectele asociației din content/proiecte.json (editat din /admin).
 *
 * Fișierul are câte o secțiune pentru fiecare limbă: { "ro": { "proiecte": [...] }, "en": {...}, "de": {...} }.
 * Româna e versiunea de bază: de acolo se iau proiectele publicate, adresele, imaginile și tipurile.
 * Pentru engleză și germană se iau textele traduse, iar ce lipsește se afișează în română.
 */
(function () {
  'use strict';

  const I = window.I18N || { lang: 'ro', t: () => '', link: (h) => h, onChange() {} };
  const esc = (s) => String(s || '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const img = (src) => (src ? esc(src.replace(/^\//, '')) : '');

  let date = null;
  async function incarca() {
    if (!date) {
      const r = await fetch('content/proiecte.json', { cache: 'no-cache' });
      if (!r.ok) throw new Error('content/proiecte.json: ' + r.status);
      date = await r.json();
    }
    return date;
  }

  const TEXTE = ['titlu', 'rezumat', 'imagine_descriere', 'text'];
  const TEXTE_ETAPA = ['data', 'titlu', 'rezumat', 'detalii', 'separator'];
  const plin = (v) => typeof v === 'string' ? v.trim() !== '' : v != null;

  // Proiectele publicate, cu textele în limba curentă. Fiecare are `_tradus` (false = afișat în română).
  function proiecte(d) {
    const baza = ((d.ro && d.ro.proiecte) || d.proiecte || []);
    const tr = (d[I.lang] && d[I.lang].proiecte) || [];
    return baza.map((p, i) => {
      if (!p || !p.publicat || !p.slug) return null;
      if (I.lang === 'ro') return { ...p, _tradus: true };
      const t = tr.find((x) => x && x.slug === p.slug) || tr[i];
      if (!t || !plin(t.titlu)) return { ...p, _tradus: false };
      const m = { ...p, _tradus: true };
      TEXTE.forEach((k) => { if (plin(t[k])) m[k] = t[k]; });
      m.cronologie = (p.cronologie || []).map((c, j) => {
        const tc = (t.cronologie || [])[j] || {};
        const r = { ...c };
        TEXTE_ETAPA.forEach((k) => { if (plin(tc[k])) r[k] = tc[k]; });
        return r;
      });
      m.galerie = (p.galerie || []).map((g, j) => {
        const tg = (t.galerie || [])[j] || {};
        return { ...g, descriere: plin(tg.descriere) ? tg.descriere : g.descriere };
      });
      return m;
    }).filter(Boolean);
  }

  // Pagina principală: lista de proiecte
  async function lista() {
    const section = document.getElementById('proiecte');
    const grid = document.getElementById('proiecte-lista');
    if (!section || !grid) return;
    try {
      const lst = proiecte(await incarca());
      if (!lst.length) return;
      grid.innerHTML = lst.map((p) => `
        <a class="project-card" href="${esc(I.link('proiect.html?p=' + encodeURIComponent(p.slug)))}"${p._tradus ? '' : ' lang="ro"'}>
          ${p.imagine ? `<img src="${img(p.imagine)}" alt="${esc(p.imagine_descriere || p.titlu)}" loading="lazy">` : ''}
          <div class="pc-body">
            <h3>${esc(p.titlu)}</h3>
            <p>${esc(p.rezumat)}</p>
            <span class="more" lang="${esc(I.lang)}">${esc(I.t('js.readStory'))}</span>
          </div>
        </a>`).join('');
      section.hidden = false;
    } catch (e) {
      console.error(e);
    }
  }

  // Cronologie
  const TIPURI = {
    'Istoric medical': 'history', 'Sport': 'sport', 'Familie': 'family', 'Tratament': 'treat', 'Consult': 'consult', 'Studiu clinic': 'trial', 'Investigație': 'scan', 'Etapă importantă': 'trial'
  };
  const numeTip = (tip) => (I.lang === 'ro' ? tip : (I.t('tip.' + tip) || tip));

  function cronologie(items) {
    const list = (items || []).filter((x) => x && x.titlu);
    if (!list.length) return '';
    const folosite = [...new Set(list.map((x) => x.tip).filter((t) => TIPURI[t]))];
    const legenda = folosite.length > 1
      ? `<ul class="tl-legend">${folosite.map((t) => `<li class="tl-${TIPURI[t]}"><span class="dot"></span>${esc(numeTip(t))}</li>`).join('')}</ul>`
      : '';
    let dupa = false; // după un separator, linia cronologiei se schimbă
    return `${legenda}<ol class="timeline">${list.map((x) => {
      const cls = TIPURI[x.tip] || 'consult';
      const det = (x.detalii || '').trim();
      const sep = (x.separator || '').trim();
      let inainte = '';
      if (sep) { inainte = `<li class="tl-divider" role="separator"><span>${esc(sep)}</span></li>`; dupa = true; }
      return `${inainte}<li class="tl-item tl-${cls}${dupa ? ' tl-after' : ''}">
        <span class="dot" aria-hidden="true"></span>
        <div class="tl-card">
          <div class="tl-date">${esc(x.data)}${x.in_curs ? ` <span class="tl-live">${esc(I.t('js.ongoing'))}</span>` : ''}</div>
          <h3>${esc(x.titlu)}</h3>
          ${x.rezumat ? `<p class="tl-sum">${esc(x.rezumat)}</p>` : ''}
          ${det ? `<details><summary>${esc(I.t('js.details'))}</summary><div class="tl-more">${window.marked.parse(det)}</div></details>` : ''}
        </div>
      </li>`;
    }).join('')}</ol>`;
  }

  // Pagina unui proiect
  async function pagina() {
    const el = document.getElementById('proiect');
    if (!el) return;
    const slug = new URLSearchParams(location.search).get('p');
    try {
      const p = proiecte(await incarca()).find((x) => x.slug === slug);
      if (!p) { el.innerHTML = `<p class="lead">${I.t('js.notFound')}</p>`; return; }
      document.title = `${p.titlu} – ${I.t('meta.title')}`;
      const galerie = (p.galerie || []).filter((g) => g && g.imagine);
      const deschise = new Set([...el.querySelectorAll('details[open]')].map((d) => d.closest('.tl-item')).map((li) => [...li.parentNode.children].indexOf(li)));
      el.innerHTML = `
        ${p._tradus ? '' : `<p class="untranslated">${esc(I.t('js.untranslated'))}</p>`}
        <div${p._tradus ? '' : ' lang="ro"'}>
        <h1>${esc(p.titlu)}</h1>
        ${p.rezumat ? `<p class="lead">${esc(p.rezumat)}</p>` : ''}
        ${p.imagine ? `<figure class="cover"><img src="${img(p.imagine)}" alt="${esc(p.imagine_descriere || p.titlu)}">${p.imagine_descriere ? `<figcaption>${esc(p.imagine_descriere)}</figcaption>` : ''}</figure>` : ''}
        <div class="prose">${window.marked.parse(p.text || '').replace(/<p>\s*\[cronologie\]\s*<\/p>/i, () => cronologie(p.cronologie))}</div>
        ${galerie.length ? `<h2>${esc(I.t('js.gallery'))}</h2><div class="gallery">${galerie.map((g) => `<figure><a href="${img(g.imagine)}" target="_blank" rel="noopener"><img src="${img(g.imagine)}" alt="${esc(g.descriere)}" loading="lazy"></a>${g.descriere ? `<figcaption>${esc(g.descriere)}</figcaption>` : ''}</figure>`).join('')}</div>` : ''}
        </div>
        <div class="support-cta">
          <p>${esc(I.t('js.ctaText'))}</p>
          <a class="btn" href="${esc(I.link('./#sustine'))}">${esc(I.t('js.ctaButton'))}</a>
        </div>`;
      // La schimbarea limbii, etapele deschise rămân deschise
      el.querySelectorAll('.timeline > .tl-item').forEach((li, i) => {
        if (deschise.has(i)) { const d = li.querySelector('details'); if (d) d.open = true; }
      });
    } catch (e) {
      console.error(e);
      el.innerHTML = `<p class="lead">${esc(I.t('js.loadError'))}</p>`;
    }
  }

  lista();
  pagina();
  I.onChange(() => { lista(); pagina(); });
})();
