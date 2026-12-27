# Filtrul de audit: contabil, jurist, medic

Regula lui Alex (18 decembrie 2026): **orice decizie și orice acțiune** pentru Asociația Brațe Prietene
(site, postări, articole, transparență, contracte, newsletter, răspunsuri publice) trece înainte de publicare
prin trei verificări, ca la auditul din decembrie 2026 (tools/AUDIT-2026-12.md). Scopul: să nu mai publicăm
cifre, afirmații juridice sau promisiuni medicale pe care trebuie apoi să le corectăm.

## Cum se aplică

1. Înainte de orice publicare, push, programare în Buffer sau trimitere: treci conținutul prin cele trei liste de mai jos.
2. Ce nu trece și se poate corecta: corectezi, cu sursa exactă.
3. Ce nu trece și nu se poate verifica sau ține de o decizie a asociației: **nu publici**; îi spui lui Alex ce lipsește.
4. În mesajul final către Alex pui o linie: `Audit: contabil ✔ · jurist ✔ · medic ✔`, cu ⚠ și o explicație scurtă unde a fost o problemă.

## Medic

- Fiecare cifră are link la pagina exactă din care vine (articol, DOI, raport), nu doar la site-ul instituției. Cifra din imagine se verifică la fel ca cea din text.
- Comparațiile folosesc același indicator, același an, aceeași populație și aceeași sursă (greșeala din decembrie: România 2023, sursă OCDE, comparată cu media UE 2024, alt raport).
- Un rezultat valabil pentru un subgrup nu se generalizează (greșeala din decembrie: „jumătate din risc” era valabil doar la bărbați; la femei era o treime).
- Se spune tipul de studiu, faza, mărimea și populația. Risc relativ vs. absolut. Celule sau animale ≠ oameni. Studiu clinic ≠ tratament aprobat.
- Titlurile nu exagerează („dovedește” → „arată”, când e un singur studiu).
- Nicio promisiune de acces la studii clinice sau de eficacitate; formulări de informare și sprijin.
- Fiecare postare are „📚 Surse” completate clar și, imediat după, disclaimerul: „⚠️ Text informativ, bazat pe articolele și studiile de la Surse. Nu înlocuiește sfatul medicului.” (regula lui Alex, 22 dec. 2026; înlocuiește „ℹ️ Rol informativ și educativ…”). Postările fără conținut medical spun la fel de clar că nu sunt sfat medical. Unde e cazul, „⚖️ Spus corect”.
- Termenii pe care cititorul probabil nu îi știe se explică pe loc, iar textul are un fir continuu, fără salturi între idei.
- Asociația nu are medic care să revizuiască postările (22 dec. 2026). Din text ȘI din imagine se scoate orice ar cere validarea unui medic: medicamente recomandate, doze, contraindicații, comparații între tratamente din care un pacient ar putea trage o concluzie pentru el. Se trimite la medic sau la un serviciu oficial.
- Titlul atrage, dar rămâne serios și corect (regula lui Alex, 23 dec. 2026): pornește de la o întrebare, un contrast sau un fapt surprinzător care se găsește în text; nu promite mai mult decât spun sursele, nu sperie. Regula are prioritate față de titlurile fixe de serie („Istoria tratamentelor, episodul X din 15: …”); numărul episodului se spune atunci în primele rânduri și în imagine.
- Întâi cititorul, apoi asociația (regula lui Alex, 25 dec. 2026), la absolut tot ce postăm: din titlu și din primele rânduri se înțelege ce câștigă cititorul (ce află, ce poate face, ce îi e mai ușor). Abia după aceea se spune ce câștigă asociația, deschis și sincer, când câștigă ceva (abonați, donații, 3,5% din impozit, sponsorizări). Nu ascundem interesul asociației, nu îl prezentăm ca fiind al cititorului și nu inventăm ori umflăm un beneficiu.
- Întrebarea pentru cititori apare numai când are sens și pentru cititor, și pentru asociație (regula lui Alex, 27 dec. 2026; înainte era obligatorie). Test: cititorul are din experiența lui un răspuns firesc, iar răspunsul îi ajută pe alții sau pe noi. Altfel, postarea se încheie fără întrebare; nimic forțat. Când există, e una singură, marcată cu 💬 și pusă înainte de Surse, ca disclaimerul să rămână imediat după Surse. Nu cere diagnostice, tratamente sau alte date medicale personale în comentarii și nu oferă o alegere pe care asociația nu o respectă.
- Imaginea postării e o scenă desenată, caldă, cu titlu scurt și o singură idee, cel mult o cifră (regula lui Alex, 23 dec. 2026). Se face cu tools/social/ilustratii.py, după tools/social/README.md. Regula are prioritate față de instrucțiunile mai vechi care cer post-template.html, shoot.py, casete cu cifre sau bandă cu episodul următor.
- Fără clickbait. Îndemnul la distribuire, urmărire sau donație apare numai când are rost, nu la fiecare postare. Textele de Facebook (mai ample, cu linkuri) și Instagram (compacte) sunt diferite.
- Muse poate crea și pregăti postări în Buffer, inclusiv text, imagini și propuneri de dată/oră. Postările rămân în Drafts (nu în coada activă de publicare) până la aprobarea explicită a lui Alex. Muse nu publică, nu activează publicarea automată și nu mută postările în coada activă fără această aprobare. După aprobare, poate finaliza programarea/publicarea conform datei și orei aprobate.
- „medic ✔” în linia de audit înseamnă verificare față de surse, nu revizuire de către un medic.
- Nu se menționează medicamentul sau detaliile studiului clinic al lui Alex.

## Jurist

- Nicio afirmație de fapt neverificabilă (greșeala din decembrie: „Ne-ați întrebat…” fără dovadă că cineva a întrebat). Citatele și atribuirile au sursă.
- Statutul juridic și fiscal (Registrul entităților, deductibilitate, 501(c)(3), Formular 230/177) se afirmă doar dacă e verificat; donațiile din străinătate nu sunt deductibile.
- GDPR: nu se publică date de sănătate ale altor persoane; beneficiarii sponsorizărilor cu destinație specială nu se numesc; sponsorii se publică doar cu acordul lor; politica de confidențialitate rămâne valabilă pentru orice flux nou de date.
- Textul contractelor, datele legale, IBAN-urile, și linkurile Stripe se schimbă doar cu acordul explicit al lui Alex sau al Georgianei; la contract se crește versiunea modelului (assets/contract.js, `MODEL`).
- Conflict de interese: orice decizie care îi privește pe Alex sau pe Georgiana (plăți, sponsorizări, comunicare) e semnalată, iar regula de abținere se aplică după ce asociația adoptă politica.
- Imagini: doar proprii sau cu drept de folosire; nicio fotografie a unei persoane publice.

## Contabil

- Orice sumă publicată se reconciliază cu extrasele de cont și cu raportul Stripe (sold de deschidere + intrări − comisioane − cheltuieli ± diferențe de curs = sold de închidere).
- Se spune data situației, cursul BNR folosit și data lui, dacă suma e netă sau brută.
- Raportul conține doar banii asociației. Banii primiți personal de Alex (Zelle, scos de pe site pe 23 decembrie 2026) nu se adună și nu se promovează pe site.
- Istoricul modificărilor nu se rescrie (regula lui Alex, 23 decembrie 2026): notele deja publicate rămân cum sunt. O corectură se face printr-o notă nouă, cu data, suma și motivul.
- Afișare conservatoare: nicio reclasificare fără confirmare scrisă de la Alex sau Georgiana; fiecare schimbare are o intrare în changelog (RO/EN/DE).
- `python3 tools/validate.py` trebuie să dea 0 erori înainte de push.
