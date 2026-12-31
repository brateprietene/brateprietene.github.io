(function () {
  'use strict';

  const ASOC_EMAIL = 'contact@brateprietene.ro';
  const I = window.I18N || { t: (k) => k, onChange() {} };

  // Afișarea secțiunii pentru firme
  const section = document.getElementById('companii');
  const toggle = document.getElementById('show-companies');
  function arata(scroll) {
    if (!section) return;
    section.hidden = false;
    if (toggle) { toggle.setAttribute('aria-expanded', 'true'); toggle.textContent = I.t('firms.hide'); }
    if (scroll) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function ascunde() {
    section.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    toggle.textContent = I.t('firms.show');
    toggle.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  function textToggle() { if (toggle) toggle.textContent = I.t(section && !section.hidden ? 'firms.hide' : 'firms.show'); }
  textToggle();
  I.onChange(textToggle);
  if (toggle) toggle.addEventListener('click', () => (section.hidden ? arata(true) : ascunde()));
  if (location.hash === '#companii') arata(true);
  window.addEventListener('hashchange', () => { if (location.hash === '#companii') arata(true); });

  // Varianta de sponsorizare: același formular, cu câmpurile și pașii marcați data-doar pentru cealaltă variantă ascunși.
  // Câmpurile ascunse sunt și dezactivate: nu se validează și nu ajung în contract sau în email.
  document.querySelectorAll('input[name="co-varianta"]').forEach((r) => r.addEventListener('change', () => {
    const v = (document.querySelector('input[name="co-varianta"]:checked') || {}).value;
    const f = document.getElementById('sponsor-form');
    if (!f || !v) return;
    f.hidden = false;
    f.querySelectorAll('[data-doar]').forEach((el) => {
      el.hidden = el.dataset.doar !== v;
      el.querySelectorAll('input').forEach((i) => { i.disabled = el.hidden; });
    });
  }));

  const form = document.getElementById('sponsor-form');
  if (!form) return;
  const genBtn = document.getElementById('gen-contract');
  const genStatus = document.getElementById('gen-status');
  const sendStatus = document.getElementById('send-status');
  const campuri = form.querySelectorAll('.fields input');

  const varianta = () => (document.querySelector('input[name="co-varianta"]:checked') || {}).value;
  const date = () => ({ ...Object.fromEntries(new FormData(form).entries()), varianta: varianta() });
  const slug = (t) => (t || 'firma').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'firma';

  // Cifrele de control: IBAN (mod 97, ISO 13616) și CUI (cheia 753217532). Prind greșelile de tastare
  // pe care tiparul câmpului nu le vede; nu verifică dacă firma sau contul există.
  const ibanOk = (v) => {
    const i = String(v || '').replace(/\s+/g, '').toUpperCase();
    if (!/^[A-Z]{2}[0-9]{2}[A-Z0-9]{10,30}$/.test(i)) return false;
    let r = 0;
    for (const ch of i.slice(4) + i.slice(0, 4)) r = Number(String(r) + parseInt(ch, 36)) % 97;
    return r === 1;
  };
  const cuiOk = (v) => {
    const c = String(v || '').replace(/^\s*ro\s*/i, '').replace(/\s+/g, '');
    if (!/^[0-9]{2,10}$/.test(c)) return false;
    const corp = c.slice(0, -1).padStart(9, '0');
    let s = 0;
    for (let k = 0; k < 9; k++) s += Number(corp[k]) * Number('753217532'[k]);
    const ctrl = (s * 10) % 11;
    return (ctrl === 10 ? 0 : ctrl) === Number(c.slice(-1));
  };
  const CONTROL = { iban: [ibanOk, 'js.badIban'], cui: [cuiOk, 'js.badCui'] };
  function control(el) {
    const c = CONTROL[el.name];
    if (!c) return;
    el.setCustomValidity('');
    if (el.value && el.checkValidity() && !c[0](el.value)) el.setCustomValidity(I.t(c[1]));
  }
  campuri.forEach((el) => { if (CONTROL[el.name]) el.addEventListener('input', () => control(el)); });

  // Erorile apar lângă câmp, în limba paginii (nu doar în balonul browserului, care dispare)
  form.noValidate = true;
  function mesaj(el) {
    control(el);
    const v = el.validity;
    if (v.valid) return '';
    if (v.valueMissing) return I.t('js.req');
    return I.t({ iban: 'js.badIban', cui: 'js.badCui', email: 'js.badEmail', suma: 'js.badSum', data_plata: 'js.badDate', an_fiscal: 'js.badYear' }[el.name] || 'js.req');
  }
  function arataEroare(el) {
    const id = `err-${el.name}`;
    const text = mesaj(el);
    let e = document.getElementById(id);
    if (!text) {
      if (e) e.remove();
      el.removeAttribute('aria-invalid');
      el.removeAttribute('aria-describedby');
      return true;
    }
    if (!e) {
      e = document.createElement('span');
      e.id = id;
      e.className = 'err';
      e.setAttribute('aria-hidden', 'true'); // se citește prin aria-describedby, nu și ca parte din eticheta câmpului
      el.after(e);
    }
    e.textContent = text;
    el.setAttribute('aria-invalid', 'true');
    el.setAttribute('aria-describedby', id);
    return false;
  }
  campuri.forEach((el) => el.addEventListener('input', () => { if (el.hasAttribute('aria-invalid')) arataEroare(el); }));
  I.onChange(() => campuri.forEach((el) => { if (el.hasAttribute('aria-invalid')) arataEroare(el); }));

  function valid(status) {
    const gresite = [...campuri].filter((el) => !el.disabled && !arataEroare(el));
    status.textContent = gresite.length ? I.t('js.fixFields') + gresite.length : '';
    if (gresite.length) gresite[0].focus();
    return !gresite.length;
  }

  genBtn.addEventListener('click', async () => {
    if (!valid(genStatus)) return;
    genBtn.disabled = true;
    genStatus.textContent = I.t('js.generating');
    try {
      const f = date();
      const bytes = await window.BratePrieteneContract.genereaza(f);
      const url = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `Contract-sponsorizare${f.varianta === 'f177' ? '-Formular-177' : ''}-Brate-Prietene-${slug(f.firma)}.pdf`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      genStatus.textContent = I.t('js.generated');
    } catch (err) {
      console.error(err);
      genStatus.textContent = I.t('js.genError') + ASOC_EMAIL + '.';
    } finally {
      genBtn.disabled = false;
    }
  });

  const ETICHETE = {
    firma: 'Denumirea firmei', sediu: 'Sediul social', regcom: 'Nr. Registrul Comerțului', cui: 'CUI',
    iban: 'IBAN', banca: 'Banca', reprezentant: 'Reprezentant legal', calitate: 'Funcția', suma: 'Suma (lei)',
    data_plata: 'Plata până la data de', an_fiscal: 'Redirecționare prin Formularul 177, anul fiscal', contact: 'Persoana de contact', email: 'Email', telefon: 'Telefon'
  };

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!valid(sendStatus)) return;
    const f = date();
    const corp = 'Bună ziua,\n\nVă trimit atașat contractul de sponsorizare semnat de firma noastră.\n\n' +
      Object.entries(ETICHETE).filter(([k]) => k !== (f.varianta === 'f177' ? 'data_plata' : 'an_fiscal')).map(([k, l]) => `${l}: ${f[k] || '-'}`).join('\n') +
      '\n\nVă rog să ne trimiteți contractul semnat de asociație pe adresa ' + (f.email || '') + '.\n\nMulțumesc,\n' + (f.contact || '');
    const subiect = `Contract de sponsorizare${f.varianta === 'f177' ? ' prin Formularul 177' : ''} – ${f.firma || ''} (${f.suma || '?'} lei)`;
    window.location.href = `mailto:${ASOC_EMAIL}?subject=${encodeURIComponent(subiect)}&body=${encodeURIComponent(corp)}`;
    sendStatus.textContent = I.t('js.mailOpened');
  });
})();
