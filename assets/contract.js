/* Generează contractul de sponsorizare precompletat, ca PDF, direct în browser. */
(function () {
  'use strict';

  const ASOC = {
    nume: 'ASOCIAȚIA BRAȚE PRIETENE',
    cf: '54572354',
    iban: 'RO03BTRLRONCRT0DE8383501',
    banca: 'Banca Transilvania',
    reprezentant: 'MÂȚĂ GEORGIANA-MARIA',
    email: 'contact@brateprietene.ro',
    sediu: 'Cluj-Napoca, Str. Plopilor, nr. 26, bl. N1, etaj II, ap. 5, jud. Cluj'
  };
  const GOL = '__________';
  // Versiunea modelului de contract. Schimb-o la orice modificare a clauzelor de mai jos.
  const MODEL = 'v2026.12-3';
  // Varianta cu plata prin Formularul 177: diferă numai art. 2.1, ultima frază din 4.1 și art. 4.8.
  // Surse (citite la 31 dec 2026): formularul https://static.anaf.ro/static/10/Anaf/formulare/177_A2_OPANAF_3562_2024.pdf
  // și virarea către beneficiar, condițiile și respingerea https://static.anaf.ro/static/10/Anaf/legislatie/OPANAF_773_2026.pdf
  const MODEL_177 = 'v2027.01-F177-1';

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
    const f177 = f.varianta === 'f177';
    return [
      P([['CONTRACT DE SPONSORIZARE', true]], { align: 'center', size: 13, after: 2 }),
      P([`Nr. ${GOL} / ${GOL}`], { align: 'center', after: 12 }),

      H('Articolul 1 - Părți contractante'),
      P(['1.1. ', [firma, true], `, cu sediul în ${val(f.sediu)}, înregistrată la Oficiul Registrului Comerțului sub nr. ${val(f.regcom)}, CUI ${val(f.cui)}, având cont bancar ${val(f.iban)} deschis la ${val(f.banca)}, reprezentată prin ${val(f.reprezentant)} în calitate de ${val(f.calitate)}, denumită în continuare `, ['SPONSOR', true], ',']),
      P(['și']),
      P(['1.2. ', [ASOC.nume, true], `, persoană juridică cu scop nepatrimonial, cu sediul în ${ASOC.sediu}, cod fiscal ${ASOC.cf}, cont IBAN ${ASOC.iban} deschis la ${ASOC.banca}, reprezentată legal prin `, [ASOC.reprezentant, true], ' în calitate de președinte, denumită în continuare ', ['BENEFICIAR', true], '.']),

      H('Articolul 2 - Obiectul contractului'),
      P([f177 ? `2.1. Obiectul contractului constă în sponsorizarea în lei a beneficiarului de către sponsor. Valoarea contractului este de ${suma(f.suma)} RON. Plata se efectuează prin redirecționarea impozitului pe profit datorat de sponsor pentru anul fiscal ${val(f.an_fiscal)}, pe baza Formularului 177 „Cerere privind redirecționarea impozitului pe profit”, depus de sponsor, potrivit art. 42 alin. (4) din Legea nr. 227/2015 privind Codul fiscal și procedurii aprobate prin Ordinul președintelui ANAF nr. 3562/2024, cu modificările ulterioare. Suma se virează în contul beneficiarului indicat la art. 1.2, în condițiile acestei proceduri.`
        : `2.1. Obiectul contractului constă în sponsorizarea în lei a beneficiarului de către sponsor. Valoarea contractului este de ${suma(f.suma)} RON. Plata se efectuează în lei, în contul indicat de către beneficiar, prin ordin de plată, până la data de ${data(f.data_plata)}.`]),
      P(['2.2. Contractul se încheie în conformitate cu prevederile Legii nr. 32/1994 și are ca scop susținerea activității desfășurate de beneficiar.']),
      P(['2.3. Domeniul de activitate al beneficiarului: social-umanitar.']),

      H('Articolul 3 - Durata contractului'),
      P(['3.1. Prezentul contract intră în vigoare la data semnării lui și este valabil până la executarea integrală a obligațiilor de către părți.']),

      H('Articolul 4 - Obligațiile părților'),
      P([`4.1. Sponsorul acordă beneficiarului, asociație non-profit, un sprijin materializat prin prezenta sponsorizare, în scopul desfășurării activităților sale. Beneficiarul se obligă să folosească sponsorizarea obținută numai în scopul prevăzut mai sus. ${f177
        ? 'Sponsorul se obligă să depună Formularul 177 cu suma menționată la art. 2.1 până la termenul legal de depunere a declarației anuale de impozit pe profit și să transmită beneficiarului dovada depunerii.'
        : 'Sponsorul se obligă să vireze suma menționată la art. 2.1 din prezentul Contract în contul bancar al Asociației.'}`]),
      P(['4.2. Părțile au dreptul de a aduce la cunoștința publicului sponsorizarea, prin promovarea numelui, mărcii sau imaginii partenerului, în orice modalitate care nu lezează imaginii acestora și care nu încalcă prevederile legale.']),
      P(['4.3. În executarea prezentului contract, părțile se obligă să acționeze cu bună-credință cu respectarea drepturilor celeilalte părți.']),
      P(['4.4. În special, dar fără a se limita la acestea, părțile se obligă:']),
      P(['a) să nu realizeze nicio acțiune care ar putea aduce prejudiciu imaginii acestora;'], { indent: 14 }),
      P(['b) să păstreze confidențialitatea cu privire la informațiile despre care au luat cunoștință în orice mod în timpul derulării prezentului contract pe o perioadă de cel puțin doi ani de la finalizarea contractului.'], { indent: 14 }),
      P(['4.5. Părțile se obligă să păstreze confidențialitatea informațiilor furnizate de o parte către cealaltă parte și să utilizeze aceste informații numai în scopul în care s-au transmis și numai în cadrul stabilit de acest contract, și nu se pot utiliza în niciun alt scop fără aprobarea prealabilă a părții care a transmis informațiile.']),
      // 4.6–4.7 și 8.2: clauzele din v2026.12-2, aprobate de președinta asociației și văzute de contabil (21.12.2026)
      // v2026.12-3: același text, cu diacritice (aprobat de președinta asociației, 21.12.2026)
      P(['4.6. Sponsorul se obligă să nu urmărească, direct sau indirect, direcționarea activității Beneficiarului. Promovarea prevăzută la art. 4.2 se limitează la menționarea sponsorizării, a numelui, mărcii sau imaginii Sponsorului și nu constituie publicitate comercială.']),
      P(['4.7. Beneficiarul folosește suma primită exclusiv pentru activitățile prevăzute în statutul său și păstrează documentele justificative conform legii. Beneficiarul publică pe site-ul propriu doar sume agregate. Numele sau marca Sponsorului se publică doar dacă Sponsorul își dă acordul prin prezentul contract: ',
         [f.publicare ? '[X] Da, sunt de acord   [ ] Nu' : '[ ] Da, sunt de acord   [X] Nu', true], '.']),
      ...(f177 ? [P(['4.8. Dacă organul fiscal virează o sumă mai mică decât cea menționată la art. 2.1 sau respinge cererea, valoarea contractului se reduce la suma efectiv virată, iar sponsorul nu datorează diferența din fonduri proprii.'])] : []),

      H('Articolul 5 - Forța majoră'),
      P(['5.1. Nici una din părțile prezentului contract nu va fi răspunzătoare pentru neexecutarea la termen sau/și în mod necorespunzător, totală sau parțială a oricăreia din obligațiile care îi revin, dacă neexecutarea obligației respective a fost cauzată de un eveniment imprevizibil la data încheierii contractului și ale cărui consecințe sunt de neînlăturat de către partea care îl invocă, cum ar fi, dar fără a se limita la acestea: război, calamități naturale, greve, restricțiile legale și, în general, orice alt eveniment care este în afara controlului părții care îl invocă.']),
      P(['5.2. Partea care invocă unul din evenimentele mai sus menționate este obligată să comunice în scris celeilalte părți imposibilitatea executării obligațiilor contractuale datorată unor cauze de forță majoră în termen de 5 zile de la data când a luat cunoștință de apariția acestor cauze și să transmită actele doveditoare în termen de 10 zile de la aceeași dată.']),
      P(['5.3. Dacă în termen de 30 zile de la data producerii lui, respectivul eveniment nu încetează, fiecare parte va avea dreptul să notifice celeilalte părți încetarea de plin drept a acestui contract, fără ca vreuna din părți să poată pretinde celeilalte daune-interese.']),

      H('Articolul 6 - Încetarea contractului'),
      P(['6.1. Prezentul contract încetează în următoarele cazuri:']),
      P(['a) la momentul executării integrale a obligațiilor reglementate în prezentul Contract;'], { indent: 14 }),
      P(['b) prin acordul părților contractante;'], { indent: 14 }),
      P(['c) prin rezilierea unilaterală de către oricare parte contractantă, fără acordarea unui preaviz, în cazul în care cealaltă parte nu își îndeplinește obligațiile asumate prin prezentul contract și nu remediază situația, deși a fost notificată cu privire la acest aspect.'], { indent: 14 }),

      H('Articolul 7 - Litigii'),
      P(['7.1. Eventualele litigii care s-ar putea ivi în legătură cu derularea prezentului contract vor fi soluționate pe cale amiabilă. Dacă acest lucru este imposibil, litigiul va fi supus spre soluționare instanței de drept comun competente de la sediul Beneficiarului.']),

      H('Articolul 8 - Comunicarea'),
      P(['8.1. Orice notificare sau comunicare adresată de către una dintre părți celeilalte părți se va face în scris, prin e-mail, conform datelor de mai jos:']),
      P([['Sponsor', true]], { before: 6 }),
      P([`Adresa: ${val(f.sediu)}`], { after: 0 }),
      P([`Email: ${val(f.email)}`], { after: 0 }),
      P([`Persoana de contact: ${val(f.contact)}`]),
      P([['Beneficiar', true]], { before: 4 }),
      P([`Adresa: ${ASOC.sediu}`], { after: 0 }),
      P([`Email: ${ASOC.email}`], { after: 0 }),
      P([`Persoana de contact: ${ASOC.reprezentant}`]),
      P(['8.2. Datele de identificare și de contact ale reprezentanților și persoanelor de contact ale părților sunt prelucrate de fiecare parte, în calitate de operator, numai pentru încheierea și executarea prezentului contract și pentru îndeplinirea obligațiilor legale, inclusiv a celor contabile și fiscale, potrivit art. 6 alin. (1) lit. b) și c) din Regulamentul (UE) 2016/679. Datele se păstrează pe durata prevăzută de Legea contabilității nr. 82/1991. Informații despre prelucrarea datelor de către Beneficiar se găsesc la www.brateprietene.ro/confidentialitate.'], { before: 6 }),

      H('Articolul 9 - Prevederi finale'),
      P(['9.1. Modificarea contractului poate fi realizată numai în scris, prin acordul ambelor părți.']),
      P(['9.2. Ambele părți semnatare înțeleg să respecte normele legale în materie de sponsorizare.']),
      P([`9.3. Prezentul contract a fost încheiat azi ${GOL} și a fost redactat în două exemplare originale, fiecare parte atestând că se află în posesia unui exemplar.`]),

      { semnaturi: [
        ['SPONSOR,', firma, `prin ${val(f.reprezentant)}, ${val(f.calitate)}`],
        ['BENEFICIAR,', ASOC.nume, `prin ${ASOC.reprezentant}, președinte`]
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
        line('Semnătura: ______________________', REG, 10);
      });
      y -= need;
    }

    const blocuri = continut(f);
    const model = f.varianta === 'f177' ? MODEL_177 : MODEL;
    blocuri.forEach((blk) => (blk.semnaturi ? semnaturi(blk.semnaturi) : paragraf(blk)));

    // Amprenta textului (SHA-256): orice modificare ulterioară a textului contractului o schimbă.
    const text = blocuri.map((blk) => (blk.semnaturi ? blk.semnaturi.flat().join('\n') : blk.runs.map((r) => r[0]).join(''))).join('\n');
    let amprenta = '';
    try {
      const h = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(model + '\n' + text));
      amprenta = Array.from(new Uint8Array(h)).map((x) => x.toString(16).padStart(2, '0')).join('');
    } catch (e) { /* fără crypto.subtle (context nesigur): contractul se generează fără amprentă */ }
    pdf.setSubject('Model ' + model + (amprenta ? ' | SHA-256 text: ' + amprenta : ''));
    pdf.setCreationDate(new Date());
    const pagini = pdf.getPages();
    pagini.forEach((pg, i) => {
      const subsol = `Model contract ${model}` + (amprenta ? ` · Amprenta text SHA-256: ${amprenta.slice(0, 16)}` : '') + ` · Pagina ${i + 1} din ${pagini.length}`;
      pg.drawText(subsol, { x: M, y: 28, size: 7.5, font: REG, color: rgb(0.45, 0.45, 0.45) });
    });
    return pdf.save();
  }

  window.BratePrieteneContract = { genereaza };
})();
