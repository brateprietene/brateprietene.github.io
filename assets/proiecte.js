/* Afișează proiectele asociației din content/proiecte.json (editat din /admin). */
(function () {
  'use strict';

  const esc = (s) => String(s || '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const img = (src) => (src ? esc(src.replace(/^\//, '')) : '');

  async function incarca() {
    const r = await fetch('content/proiecte.json', { cache: 'no-cache' });
    if (!r.ok) throw new Error('content/proiecte.json: ' + r.status);
    const data = await r.json();
    return (data.proiecte || []).filter((p) => p && p.publicat && p.slug);
  }

  // Pagina principală: lista de proiecte
  async function lista() {
    const section = document.getElementById('proiecte');
    const grid = document.getElementById('proiecte-lista');
    if (!section || !grid) return;
    try {
      const proiecte = await incarca();
      if (!proiecte.length) return;
      grid.innerHTML = proiecte.map((p) => `
        <a class="project-card" href="proiect.html?p=${encodeURIComponent(p.slug)}">
          ${p.imagine ? `<img src="${img(p.imagine)}" alt="${esc(p.imagine_descriere || p.titlu)}" loading="lazy">` : ''}
          <div class="pc-body">
            <h3>${esc(p.titlu)}</h3>
            <p>${esc(p.rezumat)}</p>
            <span class="more">Citește povestea →</span>
          </div>
        </a>`).join('');
      section.hidden = false;
    } catch (e) {
      console.error(e);
    }
  }

  // Pagina unui proiect
  async function pagina() {
    const el = document.getElementById('proiect');
    if (!el) return;
    const slug = new URLSearchParams(location.search).get('p');
    try {
      const p = (await incarca()).find((x) => x.slug === slug);
      if (!p) { el.innerHTML = '<p class="lead">Proiectul nu a fost găsit. <a href="./">Înapoi la pagina principală</a></p>'; return; }
      document.title = `${p.titlu} – Asociația Brațe Prietene`;
      const galerie = (p.galerie || []).filter((g) => g && g.imagine);
      el.innerHTML = `
        <h1>${esc(p.titlu)}</h1>
        ${p.rezumat ? `<p class="lead">${esc(p.rezumat)}</p>` : ''}
        ${p.imagine ? `<figure class="cover"><img src="${img(p.imagine)}" alt="${esc(p.imagine_descriere || p.titlu)}">${p.imagine_descriere ? `<figcaption>${esc(p.imagine_descriere)}</figcaption>` : ''}</figure>` : ''}
        <div class="prose">${window.marked.parse(p.text || '')}</div>
        ${galerie.length ? `<h2>Galerie</h2><div class="gallery">${galerie.map((g) => `<figure><a href="${img(g.imagine)}" target="_blank" rel="noopener"><img src="${img(g.imagine)}" alt="${esc(g.descriere)}" loading="lazy"></a>${g.descriere ? `<figcaption>${esc(g.descriere)}</figcaption>` : ''}</figure>`).join('')}</div>` : ''}
        <div class="support-cta">
          <p>Poți sprijini acest proiect printr-o donație în contul asociației.</p>
          <a class="btn" href="./#sustine">Susține proiectul</a>
        </div>`;
    } catch (e) {
      console.error(e);
      el.innerHTML = '<p class="lead">Conținutul nu a putut fi încărcat. Reîncărcați pagina.</p>';
    }
  }

  lista();
  pagina();
})();
