/**
 * Primește contractele de sponsorizare trimise de pe brateprietene.github.io.
 * Rulează în contul Google al asociației (brateprietene@gmail.com):
 *  - salvează PDF-ul într-un folder din Google Drive;
 *  - trimite asociației un email cu datele firmei și contractul atașat (Reply merge direct la firmă);
 *  - trimite firmei o confirmare de primire.
 */
const ASOC_EMAIL = 'brateprietene@gmail.com';
// Adrese personale care primesc și ele o copie a fiecărui contract (separate prin virgulă).
const COPIE_LA = ['alexandru.matza@gmail.com'];
const ETICHETA = 'Contracte sponsorizare';
const FOLDER_NAME = 'Contracte sponsorizare - site';
const MAX_BYTES = 10 * 1024 * 1024;

const CAMPURI = [
  ['tip', 'Tip'],
  ['firma', 'Denumirea firmei'],
  ['sediu', 'Sediul social'],
  ['regcom', 'Nr. Registrul Comerțului'],
  ['cui', 'CUI'],
  ['iban', 'IBAN'],
  ['banca', 'Banca'],
  ['reprezentant', 'Reprezentant legal'],
  ['calitate', 'Funcția'],
  ['suma', 'Suma (lei)'],
  ['data_plata', 'Plata până la data de'],
  ['contact', 'Persoana de contact'],
  ['email', 'Email'],
  ['telefon', 'Telefon']
];

function doPost(e) {
  try {
    const d = JSON.parse(e.postData.contents);
    console.log('Cerere primită de la %s (%s)', d.firma, d.email);
    if (d.website) return raspuns({ ok: true }); // câmp-capcană pentru boți
    if (!d.firma || !d.email || !d.fileBase64) throw new Error('Lipsesc date obligatorii.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email)) throw new Error('Adresă de email invalidă.');

    const bytes = Utilities.base64Decode(d.fileBase64);
    if (bytes.length > MAX_BYTES) throw new Error('Fișierul depășește 10 MB.');
    const numeFisier = curat(d.fileName || 'contract.pdf').replace(/[^\w.\-]+/g, '_');
    const pdf = Utilities.newBlob(bytes, 'application/pdf', numeFisier);

    const fisier = folder().createFile(pdf);
    fisier.setDescription(`${d.firma} – ${d.suma} lei – ${d.email}`);

    const randuri = CAMPURI
      .map(([k, eticheta]) => `<tr><th align="left" style="padding:6px 12px;background:#f3f4f6">${eticheta}</th><td style="padding:6px 12px">${esc(d[k] || '')}</td></tr>`)
      .join('');

    const subiect = `Contract de sponsorizare – ${curat(d.firma)} (${curat(d.suma)} lei)`;
    const html =
      `<p>Contract de sponsorizare primit de pe site. Contractul semnat de firmă e atașat și salvat în Drive, în folderul „${FOLDER_NAME}”.</p>` +
      `<table border="1" cellspacing="0" style="border-collapse:collapse;border-color:#ddd">${randuri}</table>` +
      `<p>Apăsați <b>Reply</b> și atașați contractul contrasemnat: răspunsul ajunge direct la firmă.</p>`;
    // Trimis prin GmailApp ca să putem pune mesajul în Inbox: Gmail nu pune în Inbox emailurile trimise către propria adresă.
    const mesaj = GmailApp.createDraft(ASOC_EMAIL, subiect, 'Contract de sponsorizare primit de pe site.', {
      htmlBody: html,
      replyTo: d.email,
      name: 'Site Brațe Prietene',
      cc: COPIE_LA.join(','),
      attachments: [pdf]
    }).send();
    const eticheta = GmailApp.getUserLabelByName(ETICHETA) || GmailApp.createLabel(ETICHETA);
    mesaj.getThread().moveToInbox().markUnread().addLabel(eticheta);

    GmailApp.sendEmail(d.email, 'Am primit contractul de sponsorizare – Asociația Brațe Prietene', 'Am primit contractul de sponsorizare. Îl semnăm și vi-l trimitem înapoi pe această adresă de email. Vă mulțumim pentru sprijin! Asociația Brațe Prietene', {
      replyTo: ASOC_EMAIL,
      name: 'Asociația Brațe Prietene',
      htmlBody:
        '<p>Bună ziua,</p>' +
        '<p>Am primit contractul de sponsorizare. Îl semnăm și vi-l trimitem înapoi pe această adresă de email.</p>' +
        '<p>Vă mulțumim pentru sprijin!<br>Asociația Brațe Prietene</p>'
    });

    console.log('Emailuri trimise; contract salvat în Drive: %s', fisier.getName());
    return raspuns({ ok: true });
  } catch (err) {
    console.error('Eroare: %s', err && err.stack || err);
    return raspuns({ ok: false, error: String(err && err.message || err) });
  }
}

function doGet() {
  return raspuns({ ok: true, info: 'Endpoint pentru contractele de sponsorizare.' });
}

function folder() {
  const it = DriveApp.getFoldersByName(FOLDER_NAME);
  return it.hasNext() ? it.next() : DriveApp.createFolder(FOLDER_NAME);
}

function raspuns(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function curat(s) {
  return String(s || '').replace(/[\r\n]+/g, ' ').slice(0, 200);
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
