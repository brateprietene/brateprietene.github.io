/* Generează contractul de sponsorizare precompletat, ca PDF, direct în browser. */
(function () {
  'use strict';

  const ASOC = {
    nume: 'ASOCIATIA BRATE PRIETENE',
    cf: '54572354',
    iban: 'RO03BTRLRONCRT0DE8383501',
    banca: 'Banca Transilvania',
    reprezentant: 'MÂȚĂ GEORGIANA-MARIA',
    email: 'contact@brateprietene.ro',
    sediu: 'Cluj-Napoca, Str. Plopilor, nr. 26, bl. N1, etaj II, ap. 5, jud. Cluj'
  };
  const GOL = '__________';
  // Versiunea modelului de contract. Schimb-o la orice modificare a clauzelor de mai jos.
  const MODEL = 'v2026.12-2';

  const val = (x) => {
    const s = (x || '').trim();
    return s || GOL;
  };
  const data = (iso) => {
    if (!iso) return GOL;
    const [y, m, d] = iso.split('-');
    return `${d}.${m}.${y}`;
  };
  const suma = (x) => {
    const n = Number(String(x || '').replace(',', '.'));
    if (!isFinite(n) || n <= 0) return GOL;
    return n.toLocaleString('ro-RO', { minimumFractionDigits: 0, maximumFractionDigits: 2 });
  };

  // Paragrafe: fiecare are o listă de fragmente [text, bold].
  const P = (runs, opt = {}) => ({ runs: runs.map((r) => (Array.isArray(r) ? r : [r, false])), ...opt });
  const H = (text) => P([[text, true]], { before: 8 });

  function continut(f) {
    const firma = val(f.firma);
    return [
      P([['CONTRACT DE SPONSORIZARE', true]], { align: 'center', size: 13, after: 2 }),
      P([`Nr. ${GOL} / ${GOL}`], { align: 'center', after: 12 }),

      H('Articolul 1 - Parti contractante'),
      P(['1.1. ', [firma, true], `, cu sediul in ${val(f.sediu)}, inregistrata la Oficiul Registrului Comertului sub nr. ${val(f.regcom)}, CUI ${val(f.cui)}, avand cont bancar ${val(f.iban)} deschis la ${val(f.banca)}, reprezentata prin ${val(f.reprezentant)} in calitate de ${val(f.calitate)}, denumita in continuare `, ['SPONSOR', true], ',']),
      P(['si']),
      P(['1.2. ', [ASOC.nume, true], `, persoana juridica cu scop nepatrimonial, cu sediul in ${ASOC.sediu}, cod fiscal ${ASOC.cf}, cont IBAN ${ASOC.iban} deschis la ${ASOC.banca}, reprezentata legal prin `, [ASOC.reprezentant, true], ' in calitate de presedinte, denumita in continuare ', ['BENEFICIAR', true], '.']),

      H('Articolul 2 - Obiectul contractului'),
      P([`2.1. Obiectul contractului consta in sponsorizarea in lei a beneficiarului de catre sponsor. Valoarea contractului este de ${suma(f.suma)} RON. Plata se efectueaza in lei, in contul indicat de catre beneficiar, prin ordin de plata, pana la data de ${data(f.data_plata)}.`]),
      P(['2.2. Contractul se incheie in conformitate cu prevederile Legii nr. 32/1994 si are ca scop sustinerea activitatii desfasurate de beneficiar.']),
      P(['2.3. Domeniul de activitate al beneficiarului: social-umanitar.']),

      H('Articolul 3 - Durata contractului'),
      P(['3.1. Prezentul contract intra in vigoare la data semnarii lui si este valabil pana la executarea integrala a obligatiilor de catre parti.']),

      H('Articolul 4 - Obligatiile partilor'),
      P(['4.1. Sponsorul acorda beneficiarului, asociatie non-profit, un sprijin materializat prin prezenta sponsorizare, in scopul desfasurarii activitatilor sale. Beneficiarul se obliga sa foloseasca sponsorizarea obtinuta numai in scopul prevazut mai sus. Sponsorul se obliga sa vireze suma mentionata la art. 2.1 din prezentul Contract in contul bancar al Asociatiei.']),
      P(['4.2. Partile au dreptul de a aduce la cunostinta publicului sponsorizarea, prin promovarea numelui, marcii sau imaginii partenerului, in orice modalitate care nu lezeaza imaginii acestora si care nu incalca prevederile legale.']),
      P(['4.3. In executarea prezentului contract, partile se obliga sa actioneze cu buna-credinta cu respectarea drepturilor celeilalte parti.']),
      P(['4.4. In special, dar fara a se limita la acestea, partile se obliga:']),
      P(['a) sa nu realizeze nicio actiune care ar putea aduce prejudiciu imaginii acestora;'], { indent: 14 }),
      P(['b) sa pastreze confidentialitatea cu privire la informatiile despre care au luat cunostinta in orice mod in timpul derularii prezentului contract pe o perioada de cel putin doi ani de la finalizarea contractului.'], { indent: 14 }),
      P(['4.5. Partile se obliga sa pastreze confidentialitatea informatiilor furnizate de o parte catre cealalta parte si sa utilizeze aceste informatii numai in scopul in care s-au transmis si numai in cadrul stabilit de acest contract, si nu se pot utiliza in niciun alt scop fara aprobarea prealabila a partii care a transmis informatiile.']),
      // 4.6–4.7 și 8.2: clauzele din v2026.12-2, aprobate de președinta asociației și văzute de contabil (21.12.2026)
      P(['4.6. Sponsorul se obliga sa nu urmareasca, direct sau indirect, directionarea activitatii Beneficiarului. Promovarea prevazuta la art. 4.2 se limiteaza la mentionarea sponsorizarii, a numelui, marcii sau imaginii Sponsorului si nu constituie publicitate comerciala.']),
      P(['4.7. Beneficiarul foloseste suma primita exclusiv pentru activitatile prevazute in statutul sau si pastreaza documentele justificative conform legii. Beneficiarul publica pe site-ul propriu doar sume agregate. Numele sau marca Sponsorului se publica doar daca Sponsorul isi da acordul prin prezentul contract: ',
         [f.publicare ? '[X] Da, sunt de acord   [ ] Nu' : '[ ] Da, sunt de acord   [X] Nu', true], '.']),

      H('Articolul 5 - Forta majora'),
      P(['5.1. Nici una din partile prezentului contract nu va fi raspunzatoare pentru neexecutarea la termen sau/si in mod necorespunzator, totala sau partiala a oricareia din obligatiile care ii revin, daca neexecutarea obligatiei respective a fost cauzata de un eveniment imprevizibil la data incheierii contractului si ale carui consecinte sunt de neinlaturat de catre partea care il invoca, cum ar fi, dar fara a se limita la acestea: razboi, calamitati naturale, greve, restrictiile legale si, in general, orice alt eveniment care este in afara controlului partii care il invoca.']),
      P(['5.2. Partea care invoca unul din evenimentele mai sus mentionate este obligata sa comunice in scris celeilalte parti imposibilitatea executarii obligatiilor contractuale datorata unor cauze de forta majora in termen de 5 zile de la data cand a luat cunostinta de aparitia acestor cauze si sa transmita actele doveditoare in termen de 10 zile de la aceeasi data.']),
      P(['5.3. Daca in termen de 30 zile de la data producerii lui, respectivul eveniment nu inceteaza, fiecare parte va avea dreptul sa notifice celeilalte parti incetarea de plin drept a acestui contract, fara ca vreuna din parti sa poata pretinde celeilalte daune-interese.']),

      H('Articolul 6 - Incetarea contractului'),
      P(['6.1. Prezentul contract inceteaza in urmatoarele cazuri:']),
      P(['a) la momentul executarii integrale a obligatiilor reglementate in prezentul Contract;'], { indent: 14 }),
      P(['b) prin acordul partilor contractante;'], { indent: 14 }),
      P(['c) prin rezilierea unilaterala de catre oricare parte contractanta, fara acordarea unui preaviz, in cazul in care cealalta parte nu isi indeplineste obligatiile asumate prin prezentul contract si nu remediaza situatia, desi a fost notificata cu privire la acest aspect.'], { indent: 14 }),

      H('Articolul 7 - Litigii'),
      P(['7.1. Eventualele litigii care s-ar putea ivi in legatura cu derularea prezentului contract vor fi solutionate pe cale amiabila. Daca acest lucru este imposibil, litigiul va fi supus spre solutionare instantei de drept comun competente de la sediul Beneficiarului.']),

      H('Articolul 8 - Comunicarea'),
      P(['8.1. Orice notificare sau comunicare adresata de catre una dintre parti celeilalte parti se va face in scris, prin e-mail, conform datelor de mai jos:']),
      P([['Sponsor', true]], { before: 6 }),
      P([`Adresa: ${val(f.sediu)}`], { after: 0 }),
      P([`Email: ${val(f.email)}`], { after: 0 }),
      P([`Persoana de contact: ${val(f.contact)}`]),
      P([['Beneficiar', true]], { before: 4 }),
      P([`Adresa: ${ASOC.sediu}`], { after: 0 }),
      P([`Email: ${ASOC.email}`], { after: 0 }),
      P([`Persoana de contact: ${ASOC.reprezentant}`]),
      P(['8.2. Datele de identificare si de contact ale reprezentantilor si persoanelor de contact ale partilor sunt prelucrate de fiecare parte, in calitate de operator, numai pentru incheierea si executarea prezentului contract si pentru indeplinirea obligatiilor legale, inclusiv a celor contabile si fiscale, potrivit art. 6 alin. (1) lit. b) si c) din Regulamentul (UE) 2016/679. Datele se pastreaza pe durata prevazuta de Legea contabilitatii nr. 82/1991. Informatii despre prelucrarea datelor de catre Beneficiar se gasesc la www.brateprietene.ro/confidentialitate.'], { before: 6 }),

      H('Articolul 9 - Prevederi finale'),
      P(['9.1. Modificarea contractului poate fi realizata numai in scris, prin acordul ambelor parti.']),
      P(['9.2. Ambele parti semnatare inteleg sa respecte normele legale in materie de sponsorizare.']),
      P([`9.3. Prezentul contract a fost incheiat azi ${GOL} si a fost redactat in doua exemplare originale, fiecare parte atestand ca se afla in posesia unui exemplar.`]),

      { semnaturi: [
        ['SPONSOR,', firma, `prin ${val(f.reprezentant)}, ${val(f.calitate)}`],
        ['BENEFICIAR,', ASOC.nume, `prin ${ASOC.reprezentant}, presedinte`]
      ] }
    ];
  }

  // pdf-lib și fontkit (~1,3 MB) se încarcă doar când cineva chiar generează contractul
  const VER = ((document.currentScript && document.currentScript.src) || '').split('?')[1] || '';
  const incarcat = {};
  function incarca(src) {
    if (!incarcat[src]) {
      incarcat[src] = new Promise((ok, err) => {
        const s = document.createElement('script');
        s.src = src + (VER ? '?' + VER : '');
        s.onload = ok; s.onerror = () => { delete incarcat[src]; err(new Error('Nu s-a putut încărca ' + src)); };
        document.head.appendChild(s);
      });
    }
    return incarcat[src];
  }

  async function genereaza(f) {
    await Promise.all([incarca('/assets/pdf-lib.min.js'), incarca('/assets/fontkit.umd.min.js')]);
    const { PDFDocument, rgb } = window.PDFLib;
    const pdf = await PDFDocument.create();
    pdf.registerFontkit(window.fontkit);
    const [r, b] = await Promise.all(
      ['/assets/LiberationSerif-Regular.ttf', '/assets/LiberationSerif-Bold.ttf'].map((u) => fetch(u).then((x) => x.arrayBuffer()))
    );
    const REG = await pdf.embedFont(r, { subset: true });
    const BOLD = await pdf.embedFont(b, { subset: true });
    pdf.setTitle('Contract de sponsorizare - Asociatia Brate Prietene');
    pdf.setAuthor('Asociatia Brate Prietene');

    const W = 595.28, Hh = 841.89, M = 54, LW = W - 2 * M;
    const black = rgb(0.1, 0.1, 0.1);
    let page = pdf.addPage([W, Hh]);
    let y = Hh - M;
    const nou = () => { page = pdf.addPage([W, Hh]); y = Hh - M; };

    function paragraf(p) {
      const size = p.size || 10.5, lh = size * 1.3, indent = p.indent || 0;
      y -= p.before || 0;
      // cuvinte cu stil
      const words = [];
      p.runs.forEach(([t, bold]) => {
        t.split(/(\s+)/).forEach((w) => { if (w) words.push({ w, f: bold ? BOLD : REG }); });
      });
      const lines = [];
      let line = [], width = 0;
      const max = LW - indent;
      words.forEach((tok) => {
        const isSpace = /^\s+$/.test(tok.w);
        const ww = tok.f.widthOfTextAtSize(isSpace ? ' ' : tok.w, size);
        if (!isSpace && width + ww > max && line.length) {
          while (line.length && /^\s+$/.test(line[line.length - 1].w)) line.pop();
          lines.push(line); line = []; width = 0;
        }
        if (isSpace && !line.length) return;
        line.push({ w: isSpace ? ' ' : tok.w, f: tok.f, ww });
        width += ww;
      });
      if (line.length) lines.push(line);
      lines.forEach((ln) => {
        if (y - lh < M) nou();
        const lw = ln.reduce((s, t) => s + t.ww, 0);
        let x = M + indent + (p.align === 'center' ? (max - lw) / 2 : 0);
        ln.forEach((t) => {
          if (t.w !== ' ') page.drawText(t.w, { x, y: y - size, size, font: t.f, color: black });
          x += t.ww;
        });
        y -= lh;
      });
      y -= p.after === undefined ? 4 : p.after;
    }

    function semnaturi(cols) {
      const need = 110;
      if (y - need < M) nou();
      y -= 22;
      const colW = LW / 2;
      cols.forEach((c, i) => {
        const x = M + i * colW;
        let yy = y;
        const line = (t, f, s) => { page.drawText(t, { x, y: yy - s, size: s, font: f, color: black, maxWidth: colW - 12 }); yy -= s * 1.5; };
        line(c[0], BOLD, 10.5);
        line(c[1], BOLD, 10);
        line(c[2], REG, 9.5);
        yy -= 26;
        line('Semnatura: ______________________', REG, 10);
      });
      y -= need;
    }

    const blocuri = continut(f);
    blocuri.forEach((blk) => (blk.semnaturi ? semnaturi(blk.semnaturi) : paragraf(blk)));

    // Amprenta textului (SHA-256): orice modificare ulterioară a textului contractului o schimbă.
    const text = blocuri.map((blk) => (blk.semnaturi ? blk.semnaturi.flat().join('\n') : blk.runs.map((r) => r[0]).join(''))).join('\n');
    let amprenta = '';
    try {
      const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(MODEL + '\n' + text));
      amprenta = Array.from(new Uint8Array(h)).map((x) => x.toString(16).padStart(2, '0')).join('');
    } catch (e) { /* fără crypto.subtle (context nesigur): contractul se generează fără amprentă */ }
    pdf.setSubject('Model ' + MODEL + (amprenta ? ' | SHA-256 text: ' + amprenta : ''));
    pdf.setCreationDate(new Date());
    const pagini = pdf.getPages();
    pagini.forEach((pg, i) => {
      const subsol = `Model contract ${MODEL}` + (amprenta ? ` · Amprenta text SHA-256: ${amprenta.slice(0, 16)}` : '') + ` · Pagina ${i + 1} din ${pagini.length}`;
      pg.drawText(subsol, { x: M, y: 28, size: 7.5, font: REG, color: rgb(0.45, 0.45, 0.45) });
    });
    return pdf.save();
  }

  window.BratePrieteneContract = { genereaza };
})();
