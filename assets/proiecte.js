/*
 * Afișează proiectele asociației din content/proiecte.json (texte în content/).
 *
 * Fișierul are câte o secțiune pentru fiecare limbă: { "ro": { "proiecte": [...] }, "en": {...}, "de": {...}, "zh": {...} }.
 * Româna e versiunea de bază: de acolo se iau proiectele publicate, adresele, imaginile și tipurile.
 * Pentru engleză și germană se iau textele traduse, iar ce lipsește se afișează în română.
 */
(function () {
  'use strict';

  const I = window.I18N || { lang: 'ro', t: () => '', link: (h) => h, onChange() {} };
  const esc = (s) => String(s || '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const img = (src) => (src ? esc('/' + src.replace(/^\//, '')) : '');

  let date = null;
  // Dimensiunile pozelor (assets/dimensiuni.json, generat de tools/dimensiuni.py): width/height pe <img>,
  // ca pagina să nu sară când se încarcă pozele. Lipsa fișierului nu strică nimic.
  let DIM = {};
  const dimP = fetch('/assets/dimensiuni.json', { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : {})).then((d) => { DIM = d || {}; }).catch(() => {});
  // coperta: lățime explicită din proporții (max 640px înălțime), ca spațiul să fie rezervat înainte să se încarce
  const coperta = (src) => { const d = DIM[String(src || '').replace(/^\//, '')]; return d ? ` style="width:min(100%,${Math.round(640 * d[0] / d[1])}px)"` : ''; };
  const wh = (src) => { const d = DIM[String(src || '').replace(/^\//, '')]; return d ? ` width="${d[0]}" height="${d[1]}"` : ''; };
  // Variantele mai mici ale pozei (<nume>-480.webp, -960.webp, create de tools/dimensiuni.py), oferite prin srcset;
  // marimi = cât de lată apare poza pe ecran. Fără variante, rămâne doar originalul.
  const srcset = (src, marimi) => {
    const k = String(src || '').replace(/^\//, '');
    const d = DIM[k];
    if (!d || !/\.(webp|jpe?g|png|avif)$/i.test(k)) return '';
    const baza = k.replace(/\.[^.]+$/, '');
    const v = [480, 960].filter((w) => DIM[`${baza}-${w}.webp`]).map((w) => `/${esc(baza)}-${w}.webp ${w}w`);
    return v.length ? ` srcset="${v.join(', ')}, ${img(k)} ${d[0]}w" sizes="${marimi}"` : '';
  };

  async function incarca() {
    await dimP;
    if (!date) {
      const r = await fetch('/content/proiecte.json', { cache: 'no-cache' });
      if (!r.ok) throw new Error('content/proiecte.json: ' + r.status);
      date = await r.json();
    }
    return date;
  }

  const TEXTE = ['titlu', 'rezumat', 'pe_scurt', 'imagine_descriere', 'text'];
  const TEXTE_ETAPA = ['data', 'capitol', 'capitol_perioada', 'titlu', 'rezumat', 'detalii', 'separator'];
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
        r.imagini = (c.imagini || []).map((g, n) => {
          const tg = (tc.imagini || [])[n] || {};
          return { ...g, descriere: plin(tg.descriere) ? tg.descriere : g.descriere };
        });
        return r;
      });
      m.galerie = (p.galerie || []).map((g, j) => {
        const tg = (t.galerie || [])[j] || {};
        return { ...g, descriere: plin(tg.descriere) ? tg.descriere : g.descriere };
      });
      return m;
    }).filter(Boolean);
  }

  // Textele paginii principale (content/acasa.json), pe limbi; ce lipsește se ia din română
  let dateAcasa = null;
  async function acasa() {
    if (!dateAcasa) {
      try {
        const r = await fetch('/content/acasa.json', { cache: 'no-cache' });
        dateAcasa = r.ok ? await r.json() : {};
      } catch (e) { dateAcasa = {}; }
    }
    const ro = dateAcasa.ro || {};
    const tr = dateAcasa[I.lang] || {};
    const out = { ...ro };
    Object.keys(tr).forEach((k) => { if (plin(tr[k])) out[k] = tr[k]; });
    return out;
  }

  // Pagina principală: proiectul curent (primul publicat), misiunea și celelalte proiecte
  async function lista() {
    const section = document.getElementById('proiecte');
    const grid = document.getElementById('proiecte-lista');
    if (!section || !grid) return;
    try {
      const toate = proiecte(await incarca());
      if (!toate.length) return;
      const a = await acasa();
      const cur = toate[0];
      const feat = document.getElementById('proiect-curent');
      if (feat && plin(a.apel)) {
        const md = (t) => (window.marked ? window.marked.parse(t || '') : `<p>${esc(t)}</p>`);
        const card = `
          ${cur.imagine ? `<a class="feat-img-link" href="${esc(I.link(urlProiect(cur.slug)))}" aria-label="${esc(a.buton_poveste || I.t('js.readStory'))}"><img class="feat-img" fetchpriority="high" src="${img(cur.imagine)}"${srcset(cur.imagine, '(max-width: 760px) 100vw, 560px')}${wh(cur.imagine)} alt="${esc(cur.imagine_descriere || cur.titlu)}"></a>` : ''}
          <div class="feat-body">
            ${a.eticheta ? `<p class="eyebrow">${esc(a.eticheta)}</p>` : ''}
            <h2>${esc(a.titlu || cur.titlu)}</h2>
            <div class="feat-text">${md(a.apel)}</div>
            <div class="cta-actions">
              <a class="btn outline" href="${esc(I.link(urlProiect(cur.slug)))}">${esc(a.buton_poveste || I.t('js.readStory'))}</a>
            </div>
          </div>`;
        // Cardul e deja scris în HTML. Poza rămâne pe loc dacă e aceeași (altfel s-ar desena de două ori și pagina s-ar încărca
        // mai greu); se schimbă doar linkul, descrierea și textul, când limba e alta.
        const nou = document.createElement('template');
        nou.innerHTML = card;
        const [l0, l1] = [feat, nou.content].map((x) => x.querySelector('.feat-img-link'));
        const [t0, t1] = [feat, nou.content].map((x) => x.querySelector('.feat-body'));
        const [p0, p1] = [l0, l1].map((x) => x && x.querySelector('img'));
        if (p0 && p1 && t0 && p0.getAttribute('src') === p1.getAttribute('src')) {
          ['href', 'aria-label'].forEach((k) => l0.setAttribute(k, l1.getAttribute(k)));
          p0.alt = p1.alt;
          if (t0.innerHTML.replace(/\s+/g, ' ') !== t1.innerHTML.replace(/\s+/g, ' ')) t0.replaceWith(t1);
        } else feat.innerHTML = card;
        document.getElementById('acum').hidden = false;
        document.getElementById('acum').classList.remove('pending');
        if (window.UI) window.UI.reveal(document);
      }
      // pe pagina principală, cel mult trei proiecte (fără proiectul curent)
      const lst = (feat && plin(a.apel) ? toate.slice(1) : toate).slice(0, 3);
      if (!lst.length) { section.hidden = true; return; }
      grid.innerHTML = lst.map((p) => `
        <a class="project-card" href="${esc(I.link(urlProiect(p.slug)))}"${p._tradus ? '' : ' lang="ro"'}>
          ${p.imagine ? `<img src="${img(p.imagine)}"${srcset(p.imagine, '(max-width: 760px) 100vw, 400px')}${wh(p.imagine)} alt="${esc(p.imagine_descriere || p.titlu)}" loading="lazy">` : ''}
          <div class="pc-body">
            <h3>${esc(p.titlu)}</h3>
            <p>${esc(faraLinkuri(p.rezumat))}</p>
            <span class="more" lang="${esc(I.lang)}">${esc(I.t('js.readStory'))}</span>
          </div>
        </a>`).join('');
      section.hidden = false;
      if (window.UI) window.UI.reveal(document);
    } catch (e) {
      console.error(e);
    } finally {
      // spațiul rezervat la încărcare: secțiunile rămase goale se ascund
      for (const id of ['acum']) {
        const s = document.getElementById(id);
        if (s && s.classList.contains('pending')) { s.classList.remove('pending'); s.hidden = true; }
      }
    }
  }


  // Misiunea (content/acasa.json): pe pagina principală și pe „Despre noi”
  async function misiune() {
    const mis = document.getElementById('misiune-continut');
    if (!mis) return;
    const sec = document.getElementById('misiune');
    try {
      const a = await acasa();
      if (!plin(a.misiune_text)) throw new Error('fără misiune');
      const md = (t) => (window.marked ? window.marked.parse(t || '') : `<p>${esc(t)}</p>`);
      const cuAcc = mis.dataset.faraAcc === undefined && plin(a.buton_acc);
      const titlu = mis.dataset.faraTitlu === undefined ? `<h2>${esc(a.misiune_titlu || '')}</h2>` : '';
      mis.innerHTML = `${titlu}${md(a.misiune_text)}${cuAcc ? `<p class="cta-actions"><a class="btn outline" href="${esc(I.link('acc'))}">${esc(a.buton_acc)}</a></p>` : ''}`;
      if (sec) { sec.hidden = false; sec.classList.remove('pending'); }
      if (window.UI) window.UI.reveal(document);
    } catch (e) {
      if (sec && sec.classList.contains('pending')) { sec.classList.remove('pending'); sec.hidden = true; }
    }
  }

  // „Despre noi”: toate proiectele publicate
  async function toateProiectele() {
    const grid = document.getElementById('proiecte-toate');
    if (!grid) return;
    try {
      const toate = proiecte(await incarca());
      const html = toate.map((p) => `
        <a class="project-card" href="${esc(I.link(urlProiect(p.slug)))}"${p._tradus ? '' : ' lang="ro"'}>
          ${p.imagine ? `<img src="${img(p.imagine)}"${srcset(p.imagine, '(max-width: 760px) 100vw, 400px')}${wh(p.imagine)} alt="${esc(p.imagine_descriere || p.titlu)}" loading="lazy">` : ''}
          <div class="pc-body">
            <h3>${esc(p.titlu)}</h3>
            <p>${esc(faraLinkuri(p.rezumat))}</p>
            <span class="more" lang="${esc(I.lang)}">${esc(I.t('js.readStory'))}</span>
          </div>
        </a>`).join('');
      // Cardurile sunt deja în HTML, în română: se rescriu doar când diferă (altă limbă)
      const nou = document.createElement('template');
      nou.innerHTML = html;
      const simplu = (x) => x.replace(/\s+/g, ' ').trim();
      if (simplu(grid.innerHTML) !== simplu(nou.innerHTML)) grid.replaceChildren(nou.content);
      const sec = document.getElementById('proiecte-sectiune');
      if (sec) sec.hidden = !toate.length;
    } catch (e) { console.error(e); }
  }

  // Cronologie
  const TIPURI = {
    'Istoric medical': 'history', 'Sport': 'sport', 'Familie': 'family', 'Tratament': 'treat', 'Consult': 'consult', 'Studiu clinic': 'trial', 'Investigație': 'scan', 'Etapă importantă': 'trial', 'Ce urmează': 'next'
  };
  const numeTip = (tip) => (I.lang === 'ro' ? tip : (I.t('tip.' + tip) || tip));

  // Pozele unei etape: una mare sau mai multe, una lângă alta
  function poze(lista) {
    const ok = (lista || []).filter((g) => g && g.imagine);
    if (!ok.length) return '';
    const marimiTl = ['(max-width: 600px) calc(100vw - 100px), 440px', '(max-width: 600px) calc(100vw - 100px), 300px', '(max-width: 600px) calc(100vw - 100px), 200px'][Math.min(ok.length, 3) - 1];
    return `<div class="tl-photos n${Math.min(ok.length, 3)}">${ok.map((g) => `<figure>
        <a href="${img(g.imagine)}" target="_blank" rel="noopener"><img src="${img(g.imagine)}"${srcset(g.imagine, marimiTl)}${wh(g.imagine)} alt="${esc(g.descriere || '')}" loading="lazy"></a>
        ${g.descriere ? `<figcaption>${esc(g.descriere)}</figcaption>` : ''}
      </figure>`).join('')}</div>`;
  }

  function cronologie(items) {
    const list = (items || []).filter((x) => x && x.titlu);
    if (!list.length) return '';
    let dupa = false; // după un separator, linia cronologiei se schimbă
    let viitor = false;
    // Capitolele: încep la etapa care are câmpul „capitol”; cel cu etapa în curs e deschis de la început
    const capitole = [];
    list.forEach((x) => { if ((x.capitol || '').trim() || !capitole.length) capitole.push([]); capitole[capitole.length - 1].push(x); });
    const cuCapitole = capitole.length > 1 && capitole.every((c) => (c[0].capitol || '').trim());
    const H = cuCapitole ? 'h4' : 'h3';
    const lista = (etape) => `<ol class="timeline">${etape.map((x) => {
      const cls = TIPURI[x.tip] || 'consult';
      const det = (x.detalii || '').trim();
      const sep = (x.separator || '').trim();
      let inainte = '';
      if (sep) { inainte = `<li class="tl-divider"><span>${esc(sep)}</span></li>`; dupa = true; }
      // Înaintea primei etape viitoare: marcajul „Aici sunt acum”
      if (x.tip === 'Ce urmează' && !viitor) {
        viitor = true;
        inainte += `<li class="tl-now"><span class="now-dot" aria-hidden="true"></span><span class="now-label">${esc(I.t('js.now'))}</span><span class="now-line" aria-hidden="true"></span></li>`;
      }
      return `${inainte}<li class="tl-item tl-${cls}${dupa ? ' tl-after' : ''}">
        <span class="dot" title="${esc(numeTip(x.tip))}" aria-hidden="true"></span>
        <div class="tl-card">
          <span class="sr-only">${esc(numeTip(x.tip))}: </span>
          <div class="tl-date">${esc(x.data)}${x.in_curs ? ` <span class="tl-live">${esc(I.t('js.ongoing'))}</span>` : ''}</div>
          <${H} class="tl-titlu">${esc(x.titlu)}</${H}>
          ${x.rezumat ? `<p class="tl-sum">${esc(x.rezumat)}</p>` : ''}
          ${poze(x.imagini)}
          ${det ? `<details><summary>${esc(I.t('js.details'))}</summary><div class="tl-more">${window.marked.parse(det)}</div></details>` : ''}
        </div>
      </li>`;
    }).join('')}</ol>`;
    if (!cuCapitole) return lista(list);
    return capitole.map((c) => `<details class="tl-cap"${c.some((x) => x.in_curs) ? ' open' : ''}>
      <summary><h3>${esc(c[0].capitol)}</h3><span>${c[0].capitol_perioada ? `${esc(c[0].capitol_perioada)} · ` : ''}${esc(I.t('js.steps').replace('{n}', c.length))}</span></summary>
      ${lista(c)}
    </details>`).join('');
  }

  // Caseta de donație, inserată în text acolo unde apare [donatie]
  function casetaDonatie() {
    return `<aside class="cta-box">
      <h3>${esc(I.t('js.boxTitle'))}</h3>
      <p>${esc(I.t('js.boxText'))}</p>
      <div class="cta-actions">
        <a class="btn donate" href="${esc(I.link('./#sustine'))}" data-track="click_donate">${esc(I.t('js.donate'))}</a>
        <button type="button" class="btn outline js-share">${esc(I.t('js.share'))}</button>
      </div>
    </aside>`;
  }

  // Cuprinsul, din titlurile secțiunilor
  function cuprins(el) {
    const h2 = [...el.querySelectorAll('.prose > h2')];
    if (h2.length < 3) return;
    const slug = (t) => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    h2.forEach((h) => { h.id = slug(h.textContent); });
    const nav = document.createElement('nav');
    nav.className = 'toc';
    nav.setAttribute('aria-label', I.t('js.toc'));
    nav.innerHTML = `<span class="toc-label">${esc(I.t('js.toc'))}</span>` +
      h2.map((h) => `<a href="#${h.id}">${esc(h.textContent)}</a>`).join('');
    const prose = el.querySelector('.prose');
    prose.parentNode.insertBefore(nav, prose);
  }

  // Distribuire: meniul nativ al telefonului sau, pe calculator, copierea linkului
  async function distribuie(btn, titlu) {
    const url = location.href.split('#')[0];
    if (navigator.share) {
      try { await navigator.share({ title: titlu, url }); } catch (e) { /* anulat */ }
      return;
    }
    try { await navigator.clipboard.writeText(url); } catch (e) { return; }
    const vechi = btn.textContent;
    btn.textContent = I.t('js.copied');
    setTimeout(() => { btn.textContent = vechi; }, 2000);
  }

  // Butonul „Donează” care apare la derulare și dispare lângă casetele de donație
  let plutitor = null;
  function butonPlutitor() {
    if (!plutitor) {
      plutitor = document.createElement('a');
      plutitor.className = 'float-donate';
      plutitor.dataset.track = 'click_donate';
      document.body.appendChild(plutitor);
      const vizibile = new Set();
      const actualizeaza = () => {
        const departe = window.scrollY > 700;
        plutitor.classList.toggle('show', departe && vizibile.size === 0);
      };
      plutitor._obs = new IntersectionObserver((ent) => {
        ent.forEach((e) => { if (e.isIntersecting) vizibile.add(e.target); else vizibile.delete(e.target); });
        actualizeaza();
      });
      window.addEventListener('scroll', actualizeaza, { passive: true });
      plutitor._act = actualizeaza;
    }
    plutitor.href = I.link('./#sustine');
    plutitor.textContent = I.t('js.donate');
    plutitor._obs.disconnect();
    document.querySelectorAll('.cta-box, .support-cta').forEach((x) => plutitor._obs.observe(x));
    plutitor._act();
  }

  // Rezumatul poate avea linkuri markdown: în paginile proiectelor le afișăm, în carduri (care sunt deja linkuri) nu
  const faraLinkuri = (t) => String(t || '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1');
  const inline = (t) => (window.marked && window.marked.parseInline ? window.marked.parseInline(String(t || '')) : esc(faraLinkuri(t)));

  // Proiectele cu pagină proprie, cu textul scris direct în HTML (vezi tools/prerender.py)
  const PAGINI = { 'povestea-lui-alex': 'povestea-lui-alex' };
  const urlProiect = (slug) => PAGINI[slug] || ('proiect.html?p=' + encodeURIComponent(slug));

  // Pagina unui proiect
  async function pagina() {
    const el = document.getElementById('proiect');
    if (!el) return;
    const slug = new URLSearchParams(location.search).get('p') || el.dataset.slug;
    try {
      const p = proiecte(await incarca()).find((x) => x.slug === slug);
      if (!p) {
        // Fără proiect (ex. /proiect fără ?p=): titlu H1 și titlu de pagină în limba aleasă
        el.innerHTML = `<h1>${esc(I.t('js.notFoundTitle'))}</h1><p class="lead">${I.t('js.notFound')}</p>`;
        document.title = `${I.t('js.notFoundTitle')} – ${I.t('meta.title')}`;
        return;
      }
      if (!document.body.dataset.titluRo) document.body.dataset.titluRo = document.title;
      document.title = I.lang === 'ro' ? document.body.dataset.titluRo : ((document.body.dataset.titluCheie && I.t(document.body.dataset.titluCheie + '.title')) || `${p.titlu} – ${I.t('meta.title')}`);
      const galerie = (p.galerie || []).filter((g) => g && g.imagine);
      const etape = () => [...el.querySelectorAll('.timeline > .tl-item')];
      const capitoleVechi = [...el.querySelectorAll('.tl-cap')].map((x) => x.open);
      const deschise = new Set(etape().map((li, i) => (li.querySelector('details[open]') ? i : -1)).filter((i) => i >= 0));
      el.innerHTML = `
        ${p._tradus ? '' : `<p class="untranslated">${esc(I.t('js.untranslated'))}</p>`}
        <div${p._tradus ? '' : ' lang="ro"'}>
        <h1>${esc(p.titlu)}</h1>
        ${p.pe_scurt ? `<section class="pe-scurt" aria-label="${esc(I.t('js.short'))}"><h2>${esc(I.t('js.short'))}</h2>${window.marked.parse(p.pe_scurt)}</section>` : (p.rezumat ? `<p class="lead">${inline(p.rezumat)}</p>` : '')}
        ${p.imagine ? `<figure class="cover"><img src="${img(p.imagine)}"${srcset(p.imagine, '(max-width: 800px) 100vw, 800px')}${wh(p.imagine)}${coperta(p.imagine)} fetchpriority="high" alt="${esc(p.imagine_descriere || p.titlu)}">${p.imagine_descriere ? `<figcaption>${esc(p.imagine_descriere)}</figcaption>` : ''}</figure>` : ''}
        <aside class="page-meta" aria-label="${esc(I.t('meta.about'))}">
          ${/^\d{4}-\d{2}-\d{2}$/.test(p.actualizat || '') ? `<dl><div><dt>${esc(I.t('meta.updated'))}</dt><dd><time datetime="${p.actualizat}">${esc(new Date(p.actualizat + 'T12:00:00').toLocaleDateString({ ro: 'ro-RO', en: 'en-GB', de: 'de-DE', zh: 'zh-CN' }[I.lang], { day: 'numeric', month: 'long', year: 'numeric' }))}</time></dd></div></dl>` : ''}
          <p>${esc(I.t('meta.discPoveste'))}</p>
        </aside>
        <div class="prose">${window.marked.parse(p.text || '')
          .replace(/<p>\s*\[cronologie\]\s*<\/p>/i, () => cronologie(p.cronologie))
          .replace(/<p>\s*\[donatie\]\s*<\/p>/i, () => casetaDonatie())
          .replace(/<table>[\s\S]*?<\/table>/g, (m) => `<div class="table-wrap">${m}</div>`)
          .replace(/<p>\s*<img src="([^"]+)" alt="([^"]*)"[^>]*>\s*<\/p>/g, (m, src, alt) => `<figure class="photo"><a href="${'/' + src.replace(/^\//, '')}" target="_blank" rel="noopener"><img src="${'/' + src.replace(/^\//, '')}"${wh(src)} alt="${alt}" loading="lazy"></a>${alt ? `<figcaption>${alt}</figcaption>` : ''}</figure>`)}</div>
        ${galerie.length ? `<h2>${esc(I.t('js.gallery'))}</h2><div class="gallery">${galerie.map((g) => `<figure><a href="${img(g.imagine)}" target="_blank" rel="noopener"><img src="${img(g.imagine)}"${srcset(g.imagine, '(max-width: 600px) 50vw, 260px')}${wh(g.imagine)} alt="${esc(g.descriere)}" loading="lazy"></a>${g.descriere ? `<figcaption>${esc(g.descriere)}</figcaption>` : ''}</figure>`).join('')}</div>` : ''}
        </div>
        ${/\[donatie\]/i.test(p.text || '') ? '' : `<div class="support-cta">
          <p>${esc(I.t('js.ctaText'))}</p>
          <div class="cta-actions">
            <a class="btn donate" href="${esc(I.link('./#sustine'))}" data-track="click_donate">${esc(I.t('js.ctaButton'))}</a>
            <button type="button" class="btn outline js-share">${esc(I.t('js.share'))}</button>
          </div>
        </div>`}`;
      // La schimbarea limbii, etapele deschise rămân deschise
      const capitoleNoi = [...el.querySelectorAll('.tl-cap')];
      if (capitoleVechi.length === capitoleNoi.length) capitoleNoi.forEach((x, i) => { x.open = capitoleVechi[i]; });
      etape().forEach((li, i) => {
        if (deschise.has(i)) { const d = li.querySelector('details'); if (d) d.open = true; }
      });
      stiva(el);
      cuprins(el);
      if (window.UI) window.UI.reveal(el);
      el.querySelectorAll('.js-share').forEach((b) => b.addEventListener('click', () => distribuie(b, p.titlu)));
      butonPlutitor();
      if (location.hash) { const t = document.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) t.scrollIntoView(); }
    } catch (e) {
      console.error(e);
      el.innerHTML = `<p class="lead">${esc(I.t('js.loadError'))}</p>`;
    }
  }

  // Tabelele din poveste, pe telefon: fiecare rând devine o casetă (vezi .tab-stiva în site.css), fără derulare laterală.
  // Rolurile ARIA păstrează structura de tabel pentru cititoarele de ecran, chiar dacă CSS-ul schimbă afișarea.
  function stiva(radacina) {
    radacina.querySelectorAll('.prose .table-wrap > table').forEach((t) => {
      const cap = [...t.querySelectorAll('thead th')].map((x) => x.textContent.trim());
      t.classList.add('tab-stiva');
      if (cap.length > 3) t.classList.add('tab-lat');
      t.setAttribute('role', 'table');
      t.querySelectorAll('thead, tbody').forEach((x) => x.setAttribute('role', 'rowgroup'));
      t.querySelectorAll('tr').forEach((x) => x.setAttribute('role', 'row'));
      t.querySelectorAll('th').forEach((x) => x.setAttribute('role', 'columnheader'));
      t.querySelectorAll('tbody tr').forEach((r) => [...r.children].forEach((c, i) => { c.setAttribute('role', 'cell'); if (cap[i]) c.dataset.eticheta = cap[i]; }));
    });
  }

  // Firmele care ne sprijină prin contracte de sponsorizare (content/sponsori.json)
  async function sponsori() {
    const section = document.getElementById('sponsori');
    const ul = document.getElementById('sponsori-lista');
    if (!section || !ul) return;
    try {
      const r = await fetch('/content/sponsori.json', { cache: 'no-cache' });
      if (!r.ok) return;
      // în ordine alfabetică, indiferent de ordinea din fișier sau din panoul de administrare
      const lista = ((await r.json()).sponsori || []).filter((x) => x && plin(x.nume))
        .sort((x, y) => x.nume.localeCompare(y.nume, 'ro', { sensitivity: 'base' }));
      if (!lista.length) return;
      ul.innerHTML = lista.map((x) => {
        // cu_nume: logo-ul e doar un simbol, fără nume, așa că afișăm și numele lângă el
        const h = Math.min(84, Math.max(20, Number(x.inaltime) || 28));
        const continut = x.logo
          ? (x.cu_nume
            ? `<img src="${img(x.logo)}" alt="" height="40" style="height:40px" loading="lazy"><span class="sp-name">${esc(x.nume)}</span>`
            : `<img src="${img(x.logo)}" alt="${esc(x.nume)}" height="${h}" style="height:${h}px" loading="lazy">`)
          : `<span class="sp-name">${esc(x.nume)}</span>`;
        const link = /^https?:\/\//.test(x.link || '') ? x.link : '';
        return `<li>${link ? `<a href="${esc(link)}" target="_blank" rel="noopener sponsored" title="${esc(x.nume)}">${continut}</a>` : `<div title="${esc(x.nume)}">${continut}</div>`}</li>`;
      }).join('');
      section.hidden = false;
    } catch (e) { console.error(e); }
  }

  // Linkuri utile (content/linkuri.json), în limba aleasă, cu româna ca rezervă
  let linkuriDate = null;
  async function linkuri() {
    const section = document.getElementById('linkuri');
    const ul = document.getElementById('linkuri-lista');
    if (!section || !ul) return;
    try {
      if (!linkuriDate) {
        const r = await fetch('/content/linkuri.json', { cache: 'no-cache' });
        if (!r.ok) return;
        linkuriDate = await r.json();
      }
      const baza = (linkuriDate.ro && linkuriDate.ro.linkuri) || [];
      const tr = (linkuriDate[I.lang] && linkuriDate[I.lang].linkuri) || [];
      const lst = baza.map((x, i) => {
        const t = tr[i] || {};
        // unele ghiduri au pagini diferite pe limbi: adresa din traducere are prioritate
        const url = t.url || (x && x.url) || '';
        if (!/^https?:\/\//.test(url) || !plin(x.titlu)) return null;
        return { titlu: plin(t.titlu) ? t.titlu : x.titlu, descriere: plin(t.descriere) ? t.descriere : (x.descriere || ''), url, grup: x.grup || 'acc' };
      }).filter(Boolean);
      if (!lst.length) { section.hidden = true; return; }
      const rand = (x) => {
        let gazda = '';
        try { gazda = new URL(x.url).hostname.replace(/^www\./, ''); } catch (e) { /* adresă invalidă */ }
        return `<li><a href="${esc(x.url)}" target="_blank" rel="noopener"><span class="lk-title">${esc(x.titlu)}</span>${plin(x.descriere) ? `<span class="lk-desc">${esc(x.descriere)}</span>` : ''}<span class="lk-host">${esc(gazda)} ↗</span></a></li>`;
      };
      const gr = { ...((linkuriDate.ro || {}).grupuri || {}), ...((linkuriDate[I.lang] || {}).grupuri || {}) };
      ul.innerHTML = Object.keys(gr).map((g) => {
        const x = lst.filter((y) => y.grup === g);
        return x.length ? `<h2>${esc(gr[g])}</h2><ul class="link-list">${x.map(rand).join('')}</ul>` : '';
      }).join('');
      section.hidden = false;
    } catch (e) { console.error(e); }
  }

  // Transparență (content/transparenta.json): totalul strâns, pe surse, și unde au mers banii
  let trDate = null;
  const CULORI_TR = { firme: '#15456f', persoane: '#2f7a66', impozit: '#a8693a', card: '#7fb3a4', alte_cauze: '#8a7bb0' };
  // Tooltip pe bara cu surse: mouse, tastatură (Tab) și atingere pe telefon
  function tooltipBara(bar, tip) {
    if (!bar || !tip || bar._tip) return;
    bar._tip = true;
    let activ = null;
    const arata = (seg) => {
      activ = seg;
      tip.textContent = seg.dataset.tip;
      tip.hidden = false;
      const wb = bar.getBoundingClientRect(), ws = seg.getBoundingClientRect();
      const lt = tip.offsetWidth;
      let x = ws.left - wb.left + ws.width / 2 - lt / 2;
      x = Math.max(0, Math.min(x, wb.width - lt));
      tip.style.left = `${x}px`;
      bar.querySelectorAll('span').forEach((s) => s.classList.toggle('on', s === seg));
    };
    const ascunde = () => { activ = null; tip.hidden = true; bar.querySelectorAll('span').forEach((s) => s.classList.remove('on')); };
    bar.addEventListener('mouseover', (e) => { const s = e.target.closest('span[data-tip]'); if (s) arata(s); });
    let atingere = false; // pe telefon, tooltipul rămâne până la o atingere în altă parte
    bar.addEventListener('pointerdown', (e) => { atingere = e.pointerType !== 'mouse'; });
    bar.addEventListener('mouseleave', () => { if (!atingere) ascunde(); });
    bar.addEventListener('focusin', (e) => { const s = e.target.closest('span[data-tip]'); if (s) arata(s); });
    bar.addEventListener('focusout', () => { if (!atingere) ascunde(); });
    bar.addEventListener('click', (e) => { const s = e.target.closest('span[data-tip]'); if (s) arata(s); });
    document.addEventListener('click', (e) => { if (activ && !bar.contains(e.target)) { atingere = false; ascunde(); } });
  }

  // Reconcilierea pe trimestre, soldurile pe conturi și istoricul modificărilor (în lei, moneda contabilă)
  function reconciliere(loc) {
    const rc = trDate && trDate.reconciliere;
    const tab = document.getElementById('rc-table');
    if (!rc || !tab) return;
    const per = rc.perioade || [];
    const lei = (v) => {
      const r = Math.round(Number(v) || 0);
      if (!r) return '–';
      return (r < 0 ? '−' : '') + Math.abs(r).toLocaleString(loc);
    };
    const data = (x, o) => new Date(x + 'T12:00:00').toLocaleDateString(loc, o);
    const sumaObj = (o) => Object.values(o || {}).reduce((s, v) => s + (Number(v) || 0), 0);
    const cheiIn = ['persoane', 'impozit', 'firme_contracte', 'firme_177', 'card', 'dobanda', 'destinatie_speciala'];
    const cheiOut = ['alex', 'destinatie_speciala'];
    const tot = (f) => per.reduce((s, p) => s + f(p), 0);
    const cap = per.map((p) => {
      const t = Math.floor((Number(p.de_la.slice(5, 7)) - 1) / 3) + 1;
      const ultim = p.pana_la.slice(5) !== ['03-31', '06-30', '09-30', '12-31'][t - 1];
      const prima = p.de_la.slice(5) !== ['01-01', '04-01', '07-01', '10-01'][t - 1];
      const sub = ultim ? `${I.t('rc.toDate')} ${data(p.pana_la, { day: 'numeric', month: 'short' })}` : (prima ? `${I.t('rc.from')} ${data(p.de_la, { day: 'numeric', month: 'short' })}` : '');
      return `<th scope="col">${esc(I.t('rc.q'))}${t} ${p.de_la.slice(0, 4)}${sub ? `<small>${esc(sub)}</small>` : ''}</th>`;
    }).join('');
    const rand = (cls, eticheta, vals, total) => `<tr class="${cls}"><th scope="row">${esc(eticheta)}</th>${vals.map((v) => `<td>${lei(v)}</td>`).join('')}<td>${total === null ? '' : lei(total)}</td></tr>`;
    let h = `<caption class="sr-only">${esc(I.t('rc.title'))}</caption><thead><tr><td></td>${cap}<th scope="col">${esc(I.t('rc.total'))}</th></tr></thead><tbody>`;
    h += rand('bal', I.t('rc.open'), per.map((p) => p.sold_deschidere), per.length ? per[0].sold_deschidere : 0);
    h += rand('grp', I.t('rc.in'), per.map((p) => sumaObj(p.intrari)), tot((p) => sumaObj(p.intrari)));
    cheiIn.forEach((k) => {
      if (!per.some((p) => Number((p.intrari || {})[k]))) return;
      h += rand('sub', I.t('rc.i.' + k), per.map((p) => (p.intrari || {})[k] || 0), tot((p) => (p.intrari || {})[k] || 0));
    });
    h += rand('grp neg', I.t('rc.fees'), per.map((p) => -p.comisioane), -tot((p) => p.comisioane));
    h += rand('grp neg', I.t('rc.out'), per.map((p) => -sumaObj(p.cheltuieli)), -tot((p) => sumaObj(p.cheltuieli)));
    cheiOut.forEach((k) => {
      if (!per.some((p) => Number((p.cheltuieli || {})[k]))) return;
      h += rand('sub neg', I.t('rc.o.' + k), per.map((p) => -((p.cheltuieli || {})[k] || 0)), -tot((p) => (p.cheltuieli || {})[k] || 0));
    });
    h += rand('grp', I.t('rc.fx'), per.map((p) => p.diferente_curs), tot((p) => p.diferente_curs));
    h += rand('bal close', I.t('rc.close'), per.map((p) => p.sold_inchidere), per.length ? per[per.length - 1].sold_inchidere : 0);
    tab.innerHTML = h + '</tbody>';
    tab.classList.add('rc-trim');
    const etichete = [...per.map((p) => `${I.t('rc.q')}${Math.floor((Number(p.de_la.slice(5, 7)) - 1) / 3) + 1}`), I.t('rc.total')];
    tab.querySelectorAll('tbody tr').forEach((r) => r.querySelectorAll('td').forEach((c, i) => { c.dataset.et = etichete[i] || ''; }));
    tab.setAttribute('role', 'table');
    [['thead, tbody', 'rowgroup'], ['tr', 'row'], ['thead th', 'columnheader'], ['tbody th', 'rowheader'], ['td', 'cell']].forEach(([s, r]) => tab.querySelectorAll(s).forEach((x) => x.setAttribute('role', r)));

    const sf = rc.sold_final;
    const bal = document.getElementById('rc-bal');
    const balT = document.getElementById('rc-bal-title');
    if (sf && bal) {
      const ce = Number(trDate.curs_eur), cu = Number(trDate.curs_usd);
      const f2 = (v) => Number(v).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      const r = [
        [I.t('rc.b.bt_lei'), '', sf.bt_lei],
        [I.t('rc.b.bt_eur'), `${f2(sf.bt_eur)} € × ${ce.toLocaleString(loc, { minimumFractionDigits: 4 })}`, sf.bt_eur * ce],
        [I.t('rc.b.bt_usd'), `${f2(sf.bt_usd)} $ × ${cu.toLocaleString(loc, { minimumFractionDigits: 4 })}`, sf.bt_usd * cu],
        [I.t('rc.b.stripe'), '', sf.stripe_lei],
      ];
      // soldul Stripe împărțit: disponibil pentru virare și încă în curs de decontare (din contul Stripe)
      const stripeSub = (sf.stripe_disponibil_lei != null && sf.stripe_in_decontare_lei != null)
        ? [[I.t('rc.b.stripeAv'), sf.stripe_disponibil_lei], [I.t('rc.b.stripePe'), sf.stripe_in_decontare_lei]] : [];
      const totB = r.reduce((s, x) => s + x[2], 0);
      // soldul bancar efectiv separat de suma încă aflată la Stripe (nevirată în bancă)
      const banca = r.slice(0, 3).reduce((s, x) => s + x[2], 0);
      bal.innerHTML = `<caption class="sr-only">${esc(I.t('rc.balTitle'))}</caption><tbody>${r.slice(0, 3).map(([e, n, v]) => `<tr><th scope="row">${esc(e)}${n ? `<small>${esc(n)}</small>` : ''}</th><td>${lei(v)} ${esc(I.t('tr.lei'))}</td></tr>`).join('')}<tr class="bal"><th scope="row">${esc(I.t('rc.b.bank'))}</th><td>${lei(banca)} ${esc(I.t('tr.lei'))}</td></tr>${r.slice(3).map(([e, n, v]) => `<tr><th scope="row">${esc(e)}${n ? `<small>${esc(n)}</small>` : ''}</th><td>${lei(v)} ${esc(I.t('tr.lei'))}</td></tr>`).join('')}${stripeSub.map(([e, v]) => `<tr class="sub"><th scope="row">${esc(e)}</th><td>${lei(v)} ${esc(I.t('tr.lei'))}</td></tr>`).join('')}<tr class="bal close"><th scope="row">${esc(I.t('rc.b.total'))}</th><td>${lei(totB)} ${esc(I.t('tr.lei'))}</td></tr></tbody>`;
      if (balT) balT.textContent = `${I.t('rc.balTitle')} ${data(sf.data, { day: 'numeric', month: 'long', year: 'numeric' })}`;
    }
    const log = document.getElementById('rc-log');
    if (log && Array.isArray(trDate.changelog)) {
      log.innerHTML = trDate.changelog.map((c) => `<li><time datetime="${esc(c.data)}">${esc(data(c.data, { day: 'numeric', month: 'long', year: 'numeric' }))}</time> ${esc(c[I.lang] || c.ro || '')}</li>`).join('');
    }
  }

  // De la totalul strâns pentru Alex la sold: folosit, dobândă, comisioane, diferențe de curs (în lei, din reconciliere).
  // Separat: sponsorizările cu destinație specială, care intră și ies integral și nu fac parte din total.
  function punte(loc) {
    const el = document.getElementById('tr-bridge');
    const per = ((trDate.reconciliere || {}).perioade) || [];
    if (!el || !per.length) return;
    const sum = (f) => per.reduce((s, p) => s + (Number(f(p)) || 0), 0);
    const surseIn = ['persoane', 'impozit', 'firme_contracte', 'firme_177', 'card'];
    const total = sum((p) => surseIn.reduce((s, k) => s + (Number((p.intrari || {})[k]) || 0), 0));
    const folosit = sum((p) => (p.cheltuieli || {}).alex);
    const dob = sum((p) => (p.intrari || {}).dobanda);
    const com = sum((p) => p.comisioane);
    const fx = sum((p) => p.diferente_curs);
    const sold = per[per.length - 1].sold_inchidere;
    const spIn = sum((p) => (p.intrari || {}).destinatie_speciala);
    const spOut = sum((p) => (p.cheltuieli || {}).destinatie_speciala);
    const lei0 = (v) => Math.round(v).toLocaleString(loc);
    const f2 = (v) => Number(v).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const L = I.t('tr.lei');
    const semn = (v) => (v < 0 ? '−' : '+') + lei0(Math.abs(v));
    const rand = (cls, e, v) => `<tr${cls ? ` class="${cls}"` : ''}><th scope="row">${esc(e)}</th><td>${v} ${esc(L)}</td></tr>`;
    let h = `<h4 class="rc-bal-title" id="tr-bridge-title">${esc(I.t('br.title'))}</h4><div class="table-wrap"><table class="rc-table rc-bal" aria-labelledby="tr-bridge-title"><tbody>`;
    h += rand('bal', I.t('br.total'), lei0(total));
    h += rand('', I.t('br.used'), semn(-folosit));
    if (dob) h += rand('', I.t('br.int'), semn(dob));
    if (com) h += rand('', I.t('br.fees'), semn(-com));
    if (fx) h += rand('', I.t('br.fx'), semn(fx));
    h += rand('bal close', I.t('br.bal'), lei0(sold)) + '</tbody></table></div>';
    const calc = `${f2(total)} − ${f2(folosit)}${dob ? ` + ${f2(dob)}` : ''}${com ? ` − ${f2(com)}` : ''}${fx ? ` ${fx < 0 ? '−' : '+'} ${f2(Math.abs(fx))}` : ''} = ${f2(sold)}`;
    h += `<p class="fine">${esc(I.t('br.round').replace('{calc}', calc))}</p>`;
    if (spIn > 0 && Math.abs(spIn - spOut) < 0.01) h += `<p class="fine">${esc(I.t('br.special').replace('{x}', `${lei0(spIn)} ${L}`))}</p>`;
    el.innerHTML = h;
  }

  async function transparenta() {
    const section = document.getElementById('transparenta');
    if (!section) return;
    const complet = !!document.getElementById('tr-total');
    const rezumat = !!document.getElementById('trs-total');
    try {
      if (!trDate) {
        const r = await fetch('/content/transparenta.json', { cache: 'no-cache' });
        if (!r.ok) return;
        trDate = await r.json();
      }
      // Moneda după limbă: română → lei, engleză și chineză → dolari, germană → euro; la lei și euro, și echivalentul în dolari
      // (moneda în care se plătește tratamentul). Sumele sunt păstrate în lei; cursurile sunt cele BNR din fișier.
      const loc = { ro: 'ro-RO', en: 'en-US', de: 'de-DE', zh: 'zh-CN' }[I.lang] || 'ro-RO';
      const cursUsd = Number(trDate.curs_usd) || 0;
      const cursEur = Number(trDate.curs_eur) || 0;
      const moneda = (I.lang === 'en' || I.lang === 'zh') && cursUsd ? 'USD' : (I.lang === 'de' && cursEur ? 'EUR' : 'RON');
      const nr = (v) => Math.round(v).toLocaleString(loc);
      const inUsd = (lei) => Math.round(lei / cursUsd).toLocaleString(loc, { style: 'currency', currency: 'USD', currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 });
      const suma = (lei) => {
        if (moneda === 'USD') return inUsd(lei);
        if (moneda === 'EUR') return Math.round(lei / cursEur).toLocaleString(loc, { style: 'currency', currency: 'EUR', currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 });
        return `${nr(lei)} ${I.t('tr.lei')}`;
      };
      // diferența față de strâns minus transferat, pe componente, în lei rotunjiți: {c} comisioane, {d} dobândă, {f} curs
      const cuSemn = (v) => `${v < 0 ? '−' : '+'}${Math.round(Math.abs(v)).toLocaleString(loc)} ${I.t('tr.lei')}`;
      const componente = (t, c, d, f) => t.replace('{c}', cuSemn(-c)).replace('{d}', cuSemn(d)).replace('{f}', cuSemn(f));
      const echiv = (lei) => (moneda !== 'USD' && cursUsd ? `≈ ${inUsd(lei)}` : '');
      const surse = Object.entries(trDate.surse || {}).filter(([, v]) => v > 0);
      const total = surse.reduce((s, [, v]) => s + v, 0);
      if (!total) return;
      // sponsorizările cu destinație specială (alți beneficiari): strâns și plătit, separat de banii pentru Alex
      const perioade = ((trDate.reconciliere || {}).perioade) || [];
      const altiIn = perioade.reduce((s, x) => s + (Number((x.intrari || {}).destinatie_speciala) || 0), 0);
      const altiOut = perioade.reduce((s, x) => s + (Number((x.cheltuieli || {}).destinatie_speciala) || 0), 0);
      const totalGen = total + altiIn;
      const surseGen = altiIn > 0 ? [...surse, ['alte_cauze', altiIn]] : surse;
      const pr = (v) => `${Math.round(v / totalGen * 100)}%`;
      // „actualizat” poate fi o dată (AAAA-LL-ZZ) sau dată și oră (AAAA-LL-ZZTHH:MM, ora României)
      const zi = (x) => {
        const s = String(x || '');
        const d = new Date(s.includes('T') ? s : s + 'T12:00:00');
        const data = d.toLocaleDateString(loc, { day: 'numeric', month: 'long', year: 'numeric' });
        return s.includes('T') ? `${data}, ${d.toLocaleTimeString(loc, { hour: '2-digit', minute: '2-digit' })}` : data;
      };
      if (complet) {
        document.getElementById('tr-total').textContent = suma(totalGen);
        // Cele patru cifre și bara „Unde sunt banii”: ajutor + comisioane + sold = încasări + dobândă ± curs (la ban, din reconciliere)
        const sumP = (f) => perioade.reduce((a, x) => a + (Number(f(x)) || 0), 0);
        const alexOut = sumP((x) => (x.cheltuieli || {}).alex);
        const ajutor = alexOut + altiOut;
        const comis = sumP((x) => x.comisioane);
        const dobanda = sumP((x) => (x.intrari || {}).dobanda);
        const curs = sumP((x) => x.diferente_curs);
        const sold = perioade.length ? perioade[perioade.length - 1].sold_inchidere : 0;
        const baza = ajutor + comis + sold;
        const pune = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
        pune('tr-k-out', suma(ajutor));
        pune('tr-k-fee', suma(comis));
        pune('tr-k-av', suma(sold));
        const cati = Number(trDate.alti_beneficiari) || 0;
        const cheieOut = altiOut > 0 && cati ? (cati === 1 ? 'trk.outNote1' : 'trk.outNote') : 'trk.outNote0';
        pune('tr-k-out-note', I.t(cheieOut).replace('{a}', suma(alexOut)).replace('{b}', suma(altiOut)).replace('{n}', cati));
        const parti3 = [['out', ajutor], ['fee', comis], ['av', sold]].filter(([, v]) => v > 0);
        const wb = document.getElementById('tr-w-bar');
        if (wb) wb.innerHTML = parti3.map(([c, v]) => `<span class="${c}" style="width:${(v / baza * 100).toFixed(2)}%"></span>`).join('');
        const wl = document.getElementById('tr-w-list');
        const proc = (v) => (v / baza < 0.01 ? I.t('trw.under') : (v / baza).toLocaleString(loc, { style: 'percent', maximumFractionDigits: 0 }).replace(I.lang === 'ro' ? /\s/ : /^$/, ''));
        if (wl) wl.innerHTML = parti3.map(([c, v]) => `<li><i class="${c}"></i><span>${esc(I.t('trw.' + c))}</span><b>${esc(proc(v))}</b></li>`).join('');
        pune('tr-w-note', I.t(curs < 0 ? 'trw.noteNeg' : 'trw.note').replace('{t}', suma(baza)).replace('{d}', suma(dobanda)).replace('{c}', suma(Math.abs(curs))));
        // perioada fiecărei cifre: încasările și plățile pe interval, soldul la o dată
        const ziS = (x) => new Date(String(x).slice(0, 10) + 'T12:00:00');
        const fmt = new Intl.DateTimeFormat(loc, { day: 'numeric', month: 'short', year: 'numeric' });
        const interval = perioade.length ? fmt.formatRange(ziS(perioade[0].de_la), ziS(trDate.actualizat)) : '';
        const la = I.t('trk.at').replace('{d}', fmt.format(ziS(trDate.actualizat)));
        ['tr-per-in', 'tr-per-out', 'tr-per-fee'].forEach((id) => pune(id, interval));
        pune('tr-per-av', la);
        // proiectele, separat: Alex și alți beneficiari
        const zero = (v) => (Math.round(v) ? suma(v) : (moneda === 'RON' ? `0 ${I.t('tr.lei')}` : suma(0)));
        pune('trp-in', suma(total));
        pune('trp-out', suma(alexOut));
        pune('trp-bal', suma(sold - (altiIn - altiOut)));
        pune('trp-sp', zero(altiIn));
        pune('trp-sp-out', zero(altiOut));
        pune('trp-sp-bal', zero(altiIn - altiOut));
        const costuri = comis - dobanda - curs;
        const costTxt = `${costuri.toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${I.t('tr.lei')}`;
        pune('trp-note', costuri > 0.005 ? componente(I.t('trp.note').replace('{x}', I.lang === 'ro' ? costTxt : `${costTxt} (≈ ${suma(costuri)})`), comis, dobanda, curs) : '');
        // unde se află banii rămași: în bancă și la Stripe (la ban, din soldurile pe conturi)
        const sfin = (trDate.reconciliere || {}).sold_final;
        if (sfin && Number(sfin.stripe_lei) > 0) pune('tr-k-split', I.t('trk.split').replace('{t}', suma(sold)).replace('{b}', suma(sold - sfin.stripe_lei)).replace('{s}', suma(sfin.stripe_lei)).replace('{p}', suma(sfin.stripe_in_decontare_lei || 0)));
        pune('trp-per', I.t('trp.per').replace('{p}', interval).replace('{d}', la));
        pune('rc-log-n', `(${I.t('trd.notes').replace('{n}', (trDate.changelog || []).length)})`);
        const rates = document.getElementById('tr-rates');
        if (rates) {
          const zi = trDate.curs_data ? new Date(trDate.curs_data + 'T12:00:00').toLocaleDateString(loc, { day: 'numeric', month: 'long', year: 'numeric' }) : '';
          const f4 = (x) => Number(x).toLocaleString(loc, { minimumFractionDigits: 4, maximumFractionDigits: 4 });
          const parti = [];
          if (cursUsd) parti.push(`1 $ = ${f4(cursUsd)} ${I.t('tr.lei')}`);
          if (cursEur) parti.push(`1 € = ${f4(cursEur)} ${I.t('tr.lei')}`);
          rates.textContent = parti.length ? `${I.t('tr.rates')}${zi ? ' ' + zi : ''}: ${parti.join(' · ')}` : '';
        }
        // data soldurilor, separat de data ultimei corectări și a ultimei verificări
        const dateTr = [`${I.t('tr.asof')} ${zi(trDate.actualizat)}`];
        if (trDate.corectat && trDate.corectat !== trDate.actualizat) dateTr.push(`${I.t('tr.corrected')} ${zi(trDate.corectat)}`);
        if (trDate.verificat && trDate.verificat !== trDate.actualizat) dateTr.push(`${I.t('tr.checked')} ${zi(trDate.verificat)}`);
        document.getElementById('tr-updated').textContent = dateTr.join(' · ');
        const textTip = (k, v) => `${I.t('tr.s.' + k)}: ${suma(v)}${echiv(v) ? ` (${echiv(v)})` : ''} · ${pr(v)}`;
        const bar = document.getElementById('tr-bar');
        bar.innerHTML = surseGen.map(([k, v]) => `<span tabindex="0" role="img" aria-label="${esc(textTip(k, v))}" data-tip="${esc(textTip(k, v))}" style="width:${(v / totalGen * 100).toFixed(2)}%;background:${CULORI_TR[k] || '#999'}"></span>`).join('');
        tooltipBara(bar, document.getElementById('tr-tip'));
        const leg = document.getElementById('tr-legend');
        if (leg) leg.innerHTML = surseGen.map(([k, v]) => `<li><i style="background:${CULORI_TR[k] || '#999'}"></i>${esc(I.t('tr.s.' + k))}<b>${esc(suma(v))}<small>${echiv(v) ? esc(echiv(v)) + ' · ' : ''}${pr(v)}</small></b></li>`).join('');
        const uses = document.getElementById('tr-uses');
        if (uses) uses.innerHTML = Object.entries(trDate.utilizari || {}).filter(([, v]) => v > 0)
          .map(([k, v]) => `<li><span>${esc(I.t('tr.u.' + k))}</span><b>${esc(suma(v))}</b>${echiv(v) ? `<em>${esc(echiv(v))}</em>` : ''}</li>`).join('');
        // Tabelul: totalul asociației, apoi pe proiecte (Alex, alți beneficiari) și ce e disponibil
        const tab = document.getElementById('tr-table');
        if (tab) {
          const util = trDate.utilizari || {};
          const rand = (cls, eticheta, v, nota, culoare) => `<tr class="${cls}"><th scope="row">${culoare ? `<i style="background:${culoare}"></i>` : ''}${esc(eticheta)}${nota ? `<small>${esc(nota)}</small>` : ''}</th><td>${esc(suma(v))}${echiv(v) ? `<small>${esc(echiv(v))}</small>` : ''}</td></tr>`;
          let h = rand('total', I.t('trt.asoc'), totalGen, I.t('trt.asocNote'), '');
          h += rand('grp', I.t('trt.alex'), total, '', '');
          if (util.alex > 0) h += rand('use', I.t('trt.useAsoc'), util.alex, '', '');
          if (altiIn > 0) {
            h += rand('grp', I.t('trt.other'), altiIn, I.t('trt.otherNote'), '');
            h += rand('use', I.t('trt.otherPaid'), altiOut, '', '');
          }
          if (util.disponibil > 0) h += rand('use avail', I.t('trt.disp'), util.disponibil, I.t('trt.dispNote'), '');
          tab.innerHTML = h;
          const src = document.getElementById('tr-src');
          if (src) src.innerHTML = rand('total', I.t('trt.asoc'), totalGen, '', '') + surseGen.map(([k, v]) => rand('sub', I.t('tr.s.' + k), v, '', CULORI_TR[k])).join('');
        }
        punte(loc);
        reconciliere(loc);

      }
      if (rezumat) {
        const util = Object.entries(trDate.utilizari || {}).filter(([, v]) => v > 0);
        const chelt = util.filter(([k]) => k !== 'disponibil');
        const totalChelt = chelt.reduce((s, [, v]) => s + v, 0);
        const disp = (trDate.utilizari || {}).disponibil || 0;
        const set = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
        set('trs-total', suma(totalGen));
        // tabelul pe proiecte: strâns, plătit, disponibil (în română sumele sunt în lei, unitatea e în capul de tabel)
        const n = (v) => (moneda === 'RON' ? nr(v) : suma(v));
        const altiDisp = altiIn - altiOut;
        const pct = (c) => `<i class="${c}"></i>`;
        const linie = (cls, et, a, b, c, i1, i2) => `<tr${cls ? ` class="${cls}"` : ''}><th scope="row">${esc(et)}</th><td>${esc(n(a))}</td><td>${i1}${esc(n(b))}</td><td>${i2}${esc(n(c))}</td></tr>`;
        const corp = document.getElementById('trs-tab');
        if (corp) corp.innerHTML = linie('', I.t('trs.pAlex'), total, totalChelt, disp - altiDisp, pct('spent'), pct('avail'))
          + (altiIn > 0 ? linie('', I.t('trs.pOther'), altiIn, altiOut, altiDisp, pct('other'), '') : '')
          + linie('sum', I.t('trs.pTotal'), totalGen, totalChelt + altiOut, disp, '', '');
        const baza = totalChelt + altiOut + disp;
        const bara = document.getElementById('trs-bar');
        if (bara) bara.innerHTML = [['spent', totalChelt], ['other', altiOut], ['avail', disp]].filter(([, v]) => v > 0)
          .map(([c, v]) => `<span class="seg ${c}" style="width:${(v / baza * 100).toFixed(2)}%"></span>`).join('');
        set('trs-updated', `${I.t('trs.asof')} ${zi(trDate.actualizat)}`);
        // diferența dintre totalul strâns și cele două sume afișate: comisioanele, după dobândă și diferențele de curs
        const dif = total - totalChelt - disp;
        // în lei, cu bani, ca puntea de pe Transparență (sumele exacte vin din reconciliere)
        const perR = ((trDate.reconciliere || {}).perioade) || [];
        const sumR = (f) => perR.reduce((s, x) => s + (Number(f(x)) || 0), 0);
        const difEx = perR.length ? sumR((x) => x.comisioane) - sumR((x) => (x.intrari || {}).dobanda) - sumR((x) => x.diferente_curs) : dif;
        const lei2 = (v) => `${Number(v).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${I.t('tr.lei')}`;
        // în EN/DE, lângă lei și echivalentul în moneda în care sunt afișate celelalte sume
        const difTxt = I.lang === 'ro' ? lei2(difEx) : `${lei2(difEx)} (≈ ${suma(difEx)})`;
        set('trs-note', Math.round(dif) > 0 ? componente(I.t('trs.diff').replace('{x}', difTxt), sumR((x) => x.comisioane), sumR((x) => (x.intrari || {}).dobanda), sumR((x) => x.diferente_curs)) : '');
      }
      section.hidden = false;
    } catch (e) { console.error(e); }
  }


  // Un link către o secțiune pliată (de exemplu /transparenta#metodologie) o și deschide
  function deschideSectiunea() {
    const el = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const d = el && el.closest('.trd details');
    if (d) { d.open = true; d.scrollIntoView(); }
  }
  deschideSectiunea();
  window.addEventListener('hashchange', deschideSectiunea);

  lista();
  misiune();
  toateProiectele();
  pagina();
  sponsori();
  linkuri();
  transparenta();
  I.onChange(() => { lista(); misiune(); toateProiectele(); pagina(); linkuri(); transparenta(); });
})();
