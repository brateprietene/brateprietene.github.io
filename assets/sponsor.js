(function () {
  'use strict';
  const form = document.getElementById('sponsor-form');
  if (!form) return;
  const genBtn = document.getElementById('gen-contract');
  const status = document.getElementById('gen-status');
  const step1 = form.querySelectorAll('.fields input, .kind input');

  const date = () => Object.fromEntries(new FormData(form).entries());
  const slug = (t) => (t || 'firma').normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'firma';

  function step1Valid() {
    for (const el of step1) {
      if (!el.checkValidity()) { el.reportValidity(); el.focus(); return false; }
    }
    return true;
  }

  form.addEventListener('change', (e) => {
    if (e.target.name === 'tip') form.classList.toggle('is-177', e.target.value.includes('177'));
  });

  genBtn.addEventListener('click', async () => {
    if (!step1Valid()) return;
    genBtn.disabled = true;
    status.textContent = 'Se generează contractul…';
    try {
      const f = date();
      const bytes = await window.BratePrieteneContract.genereaza(f);
      const url = URL.createObjectURL(new Blob([bytes], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `Contract-sponsorizare-Brate-Prietene-${slug(f.firma)}.pdf`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = 'Contractul a fost descărcat. După ce îl semnați, îl încărcați la pasul 3.';
    } catch (err) {
      console.error(err);
      status.textContent = 'Contractul nu a putut fi generat. Reîncărcați pagina și încercați din nou, sau scrieți-ne la brateprietene@gmail.com.';
    } finally {
      genBtn.disabled = false;
    }
  });

  form.addEventListener('submit', (e) => {
    const file = form.querySelector('input[type=file]').files[0];
    if (file && file.size > 10 * 1024 * 1024) {
      e.preventDefault();
      alert('Fișierul depășește 10 MB. Încărcați o versiune mai mică a contractului.');
      return;
    }
    const f = date();
    form.querySelector('[name=_subject]').value = `Contract de sponsorizare – ${f.firma || ''} (${f.suma || '?'} lei)`;
    form.querySelector('[name=_replyto]').value = f.email || '';
  });
})();
