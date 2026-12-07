(function () {
  'use strict';

  // Adresa scriptului Google al asociației (Deploy → Web app → URL). Gol = se folosește direct varianta prin email.
  const ENDPOINT = 'https://script.google.com/macros/s/AKfycbyCpZYH6UTcfWjhEVf0Aomj8cDiAGGB25O3OLNgq5qqVvDwHgc22GKxo_fYOrY8kRaa/exec';
  const ASOC_EMAIL = 'brateprietene@gmail.com';
  const MAX_BYTES = 10 * 1024 * 1024;

  const form = document.getElementById('sponsor-form');
  if (!form) return;
  const genBtn = document.getElementById('gen-contract');
  const genStatus = document.getElementById('gen-status');
  const sendBtn = document.getElementById('send-contract');
  const sendStatus = document.getElementById('send-status');
  const fallback = document.getElementById('send-fallback');
  const step1 = form.querySelectorAll('.fields input, .kind input');

  const date = () => Object.fromEntries(new FormData(form).entries());
  const slug = (t) => (t || 'firma').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'firma';

  function valid(list) {
    for (const el of list) {
      if (!el.checkValidity()) { el.reportValidity(); el.focus(); return false; }
    }
    return true;
  }

  form.addEventListener('change', (e) => {
    if (e.target.name === 'tip') form.classList.toggle('is-177', e.target.value.includes('177'));
  });

  genBtn.addEventListener('click', async () => {
    if (!valid(step1)) return;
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
      genStatus.textContent = 'Contractul a fost descărcat. După ce îl semnați, îl încărcați la pasul 3.';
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

  function arataEmail(f) {
    const corp = 'Bună ziua,\n\nVă trimit contractul de sponsorizare semnat (atașat).\n\n' +
      Object.entries(ETICHETE).map(([k, l]) => `${l}: ${f[k] || '-'}`).join('\n') +
      '\n\nVă rog să ni-l trimiteți semnat pe această adresă.\n';
    const link = `mailto:${ASOC_EMAIL}?subject=${encodeURIComponent('Contract de sponsorizare – ' + (f.firma || ''))}&body=${encodeURIComponent(corp)}`;
    fallback.querySelector('a').href = link;
    fallback.hidden = false;
    fallback.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  const citeste = (file) => new Promise((res, rej) => {
    const r = new FileReader();
    r.onload = () => res(String(r.result).split(',')[1]);
    r.onerror = () => rej(r.error);
    r.readAsDataURL(file);
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const fileInput = form.querySelector('input[type=file]');
    const file = fileInput.files[0];
    if (file.size > MAX_BYTES) {
      sendStatus.textContent = 'Fișierul depășește 10 MB. Încărcați o versiune mai mică a contractului.';
      return;
    }
    const f = date();
    delete f.attachment;
    fallback.hidden = true;

    if (!ENDPOINT) { arataEmail(f); sendStatus.textContent = ''; return; }

    sendBtn.disabled = true;
    sendStatus.textContent = 'Se trimite contractul…';
    try {
      const payload = { ...f, fileName: file.name, fileBase64: await citeste(file) };
      const r = await fetch(ENDPOINT, { method: 'POST', body: JSON.stringify(payload), headers: { 'Content-Type': 'text/plain;charset=utf-8' } });
      const out = await r.json();
      if (!out.ok) throw new Error(out.error || 'Eroare la trimitere');
      window.location.href = 'contract-trimis.html';
    } catch (err) {
      console.error(err);
      sendStatus.textContent = 'Trimiterea automată nu a funcționat. Trimiteți-ne contractul pe email, ca mai jos.';
      arataEmail(f);
    } finally {
      sendBtn.disabled = false;
    }
  });
})();
