(function () {
  'use strict';

  const ASOC_EMAIL = 'brateprietene@gmail.com';

  // Afișarea secțiunii pentru firme
  const section = document.getElementById('companii');
  const toggle = document.getElementById('show-companies');
  function arata(scroll) {
    if (!section) return;
    section.hidden = false;
    if (toggle) { toggle.setAttribute('aria-expanded', 'true'); toggle.textContent = 'Ascunde sponsorizarea pentru firme'; }
    if (scroll) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function ascunde() {
    section.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    toggle.textContent = 'Sponsorizare pentru firme';
    toggle.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  if (toggle) toggle.addEventListener('click', () => (section.hidden ? arata(true) : ascunde()));
  if (location.hash === '#companii') arata(true);
  window.addEventListener('hashchange', () => { if (location.hash === '#companii') arata(true); });

  const form = document.getElementById('sponsor-form');
  if (!form) return;
  const genBtn = document.getElementById('gen-contract');
  const genStatus = document.getElementById('gen-status');
  const sendStatus = document.getElementById('send-status');
  const campuri = form.querySelectorAll('.fields input, .kind input');

  const date = () => Object.fromEntries(new FormData(form).entries());
  const slug = (t) => (t || 'firma').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'firma';

  function valid() {
    for (const el of campuri) {
      if (!el.checkValidity()) { el.reportValidity(); el.focus(); return false; }
    }
    return true;
  }

  form.addEventListener('change', (e) => {
    if (e.target.name === 'tip') form.classList.toggle('is-177', e.target.value.includes('177'));
  });

  genBtn.addEventListener('click', async () => {
    if (!valid()) return;
    genBtn.disabled = true;
    genStatus.textContent = 'Se generează contractul…';
    try {
      const f = date();
      const bytes = await window.BratePrieteneContract.genereaza(f);
      const url = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `Contract-sponsorizare-Brate-Prietene-${slug(f.firma)}.pdf`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      genStatus.textContent = 'Contractul a fost descărcat. După ce îl semnați, continuați cu pasul 2.';
    } catch (err) {
      console.error(err);
      genStatus.textContent = 'Contractul nu a putut fi generat. Reîncărcați pagina și încercați din nou, sau scrieți-ne la ' + ASOC_EMAIL + '.';
    } finally {
      genBtn.disabled = false;
    }
  });

  const ETICHETE = {
    tip: 'Tip', firma: 'Denumirea firmei', sediu: 'Sediul social', regcom: 'Nr. Registrul Comerțului', cui: 'CUI',
    iban: 'IBAN', banca: 'Banca', reprezentant: 'Reprezentant legal', calitate: 'Funcția', suma: 'Suma (lei)',
    data_plata: 'Plata până la data de', contact: 'Persoana de contact', email: 'Email', telefon: 'Telefon'
  };

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!valid()) return;
    const f = date();
    const corp = 'Bună ziua,\n\nVă trimit atașat contractul de sponsorizare semnat de firma noastră.\n\n' +
      Object.entries(ETICHETE).map(([k, l]) => `${l}: ${f[k] || '-'}`).join('\n') +
      '\n\nVă rog să ne trimiteți contractul semnat de asociație pe adresa ' + (f.email || '') + '.\n\nMulțumesc,\n' + (f.contact || '');
    const subiect = `Contract de sponsorizare – ${f.firma || ''} (${f.suma || '?'} lei)`;
    window.location.href = `mailto:${ASOC_EMAIL}?subject=${encodeURIComponent(subiect)}&body=${encodeURIComponent(corp)}`;
    sendStatus.textContent = 'S-a deschis aplicația de email. Nu uitați să atașați contractul semnat înainte să trimiteți.';
  });
})();
