/* Căutarea din tot site-ul: fereastra deschisă de lupa din meniu și de câmpul de pe prima pagină.
   Se încarcă numai la prima deschidere (ui.js), împreună cu motorul (cautare-motor.js) și textele (content/cautare-<limba>.json,
   scrise de tools/cautare.py). Caută în browser: ce scrie vizitatorul nu se trimite, nu se păstrează și nu ajunge în adresă. */
(function () {
  'use strict';
  const I = window.I18N;
  const t = (k) => I.t(k);
  const VERSIUNE = ((document.currentScript && document.currentScript.src) || '').split('?')[1] || '';
  const TIPURI = ['articol', 'resursa', 'intrebare', 'pagina'];
  const CATE = 5; // rezultate pe grup, înainte de „Arată toate”
  const LUPA = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';

  const dlg = document.createElement('dialog');
  dlg.className = 'ct-dialog';
  dlg.setAttribute('aria-labelledby', 'ct-titlu');
  dlg.innerHTML = '<h2 id="ct-titlu" class="sr-only"></h2>'
    + `<div class="ct-cap"><div class="at-search"><label for="ct-q" class="sr-only"></label>${LUPA}<input type="search" id="ct-q" autocomplete="off" spellcheck="false" enterkeyhint="search"></div>`
    + '<button type="button" class="nl-close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button></div>'
    + '<p class="ct-status" aria-live="polite"></p><div class="ct-idei" role="group"></div><div class="ct-rez"></div><p class="ct-nota"></p>';
  const input = dlg.querySelector('input'), status = dlg.querySelector('.ct-status'), idei = dlg.querySelector('.ct-idei'), rez = dlg.querySelector('.ct-rez');
  document.body.appendChild(dlg);

  const incarcate = {}; // pe limbi: { motor, index }
  function incarca(limba) {
    if (!incarcate[limba]) {
      incarcate[limba] = fetch(`/content/cautare-${limba}.json${VERSIUNE ? '?' + VERSIUNE : ''}`).then((r) => {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then((texte) => {
        const motor = window.MOTOR(limba, { singur: true });
        return { motor, index: motor.indexeaza(texte) };
      }).catch((e) => { delete incarcate[limba]; throw e; });
    }
    return incarcate[limba];
  }

  const el = (tag, clasa, continut) => {
    const x = document.createElement(tag);
    if (clasa) x.className = clasa;
    if (typeof continut === 'string') x.textContent = continut; else if (continut) x.replaceChildren(continut);
    return x;
  };
  const scurt = (s) => (s.length > 170 ? s.slice(0, 167).replace(/\s+\S*$/, '') + '…' : s);

  function rand({ d, potriviri }, motor) {
    const x = d.a, extern = /^https?:/.test(x.url);
    const a = el('a');
    a.href = extern ? x.url : I.link(x.url);
    if (extern) { a.target = '_blank'; a.rel = 'noopener'; }
    a.appendChild(el('span', 'ct-t', motor.evidentiaza(x.titlu, potriviri)));
    const areR = motor.cuvinte(x.titlu + ' ' + scurt(x.rezumat)).some((w) => potriviri.has(motor.radacina(w)));
    const frag = areR ? '' : motor.fragmentDinText({ text: x.rezumat + ' ' + (x.text || '') }, potriviri);
    a.appendChild(el('span', 'ct-d', motor.evidentiaza(frag || scurt(x.rezumat), potriviri)));
    if (extern) a.appendChild(el('span', 'ct-g', new URL(x.url).hostname.replace(/^www\./, '') + ' ↗'));
    const li = el('li');
    li.appendChild(a);
    return li;
  }

  let cerere = 0;
  async function cauta() {
    const q = input.value.trim(), nr = ++cerere;
    idei.hidden = !!q;
    if (!q) { rez.replaceChildren(); status.textContent = ''; return; }
    let motor, index;
    try { ({ motor, index } = await incarca(I.lang)); } catch (e) {
      if (nr === cerere) { rez.replaceChildren(); status.textContent = t('ct.error'); }
      return;
    }
    if (nr !== cerere) return; // între timp s-a scris altceva
    const termeni = motor.termeniCautare(q);
    let gasite = termeni.length ? index.map((d) => ({ d, ...motor.scor(d, termeni) })).filter((x) => x.gasite) : [];
    const complete = gasite.filter((x) => x.gasite === termeni.length);
    const partial = !complete.length && gasite.length > 0;
    if (complete.length) gasite = complete;
    gasite.sort((x, y) => (y.gasite - x.gasite) || (y.total - x.total));
    if (gasite.length) { const prag = gasite[0].total * 0.2; gasite = gasite.filter((x) => x.total >= prag); }
    // grupurile, în ordinea celui mai bun rezultat din fiecare
    const grupuri = TIPURI.map((tip) => [tip, gasite.filter((x) => x.d.a.tip === tip)]).filter(([, x]) => x.length).sort((x, y) => gasite.indexOf(x[1][0]) - gasite.indexOf(y[1][0]));
    rez.replaceChildren(...grupuri.map(([tip, x]) => {
      const s = el('section'), ul = el('ul');
      s.appendChild(el('h3', '', `${t('ct.' + tip)} (${x.length})`));
      x.slice(0, CATE).forEach((y) => ul.appendChild(rand(y, motor)));
      s.appendChild(ul);
      if (x.length > CATE) {
        const b = el('button', 'ct-toate', t('ct.all'));
        b.type = 'button';
        b.addEventListener('click', () => {
          x.slice(CATE).forEach((y) => ul.appendChild(rand(y, motor)));
          b.remove();
          ul.children[CATE].querySelector('a').focus();
        });
        s.appendChild(b);
      }
      return s;
    }));
    const n = gasite.length;
    status.textContent = !n ? t('ct.none') : partial ? t('ct.partial') : `${n} ${n === 1 ? t('ct.one') : t('ct.many')}`;
    if (!n) {
      const a = el('a', 'btn outline', t('ct.ask'));
      a.href = I.link('/cere-sprijin');
      rez.appendChild(a);
    }
  }

  function texte() {
    dlg.querySelector('#ct-titlu').textContent = t('ct.title');
    dlg.querySelector('label').textContent = t('ct.title');
    input.placeholder = t('ct.ph');
    dlg.querySelector('.nl-close').setAttribute('aria-label', t('nl.close'));
    dlg.querySelector('.ct-nota').textContent = t('ct.note');
    idei.setAttribute('aria-label', t('ct.ideas'));
    idei.replaceChildren(...t('ct.chips').split('|').map((x) => {
      const b = el('button', 'at-topic', x);
      b.type = 'button';
      b.addEventListener('click', () => { input.value = x; cauta(); input.focus(); });
      return b;
    }));
  }

  let timer;
  // în câmpurile de căutare, primul Escape doar șterge textul; aici închide fereastra
  input.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.preventDefault(); dlg.close(); } });
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(cauta, 120); });
  dlg.querySelector('.nl-close').addEventListener('click', () => dlg.close());
  // un link spre aceeași pagină (de exemplu o întrebare frecventă) închide fereastra, ca să se vadă
  dlg.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (e.target === dlg || (a && !a.target)) dlg.close();
  });
  dlg.addEventListener('close', () => document.documentElement.classList.remove('ct-deschis'));
  texte();
  I.onChange(() => { texte(); cauta(); });

  window.CAUTARE = {
    deschide() {
      if (!dlg.open) dlg.showModal();
      document.documentElement.classList.add('ct-deschis');
      input.focus();
      input.select();
      incarca(I.lang).catch(() => {}); // pregătește textele cât scrie omul
    },
  };
})();
