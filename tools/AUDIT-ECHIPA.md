# Verificarea conținutului: afirmații medicale, date juridice, cifre

Regula lui Alex (18 decembrie 2026, restrânsă la verificările relevante pe 28 decembrie 2026): ce publică Asociația Brațe Prietene
(site, postări, articole, transparență, contracte, newsletter, răspunsuri publice) trece înainte prin listele de mai jos, ca la auditul
din decembrie 2026 (tools/AUDIT-2026-12.md). Scopul: să nu mai publicăm cifre, afirmații juridice sau promisiuni medicale pe care
trebuie apoi să le corectăm.

## Cine verifică și ce înseamnă

Listele le aplică un agent AI. Asta e o verificare documentară, nu părerea unui specialist. Nu se confundă:

| Domeniu | Verificare documentară (o face Claude, eventual și ChatGPT) | Revizie de specialist (o face numai un om) |
|---|---|---|
| Medical | afirmația e comparată cu sursa exactă citată | un medic citește textul și răspunde pentru el. **Asociația nu are medic.** |
| Juridic | textul e comparat cu legea, contractul sau registrul public | un avocat sau consilier juridic dă un sfat pentru cazul nostru |
| Contabil | sumele se potrivesc cu extrasele și cu `content/transparenta.json` | contabilul asociației verifică sau semnează |

Nu scriem `medic ✔`, `jurist ✔` sau `contabil ✔`: ar părea că a verificat un specialist. Review-ul Codex e tehnic, iar acordul a două
AI-uri nu e o revizie de specialist.

## Ce liste se aplică

| Activitate | Medical | Juridic | Cifre |
|---|---|---|---|
| Text medical, articol, postare despre sănătate, în orice limbă | da | da | da, dacă apar sume |
| Transparență, donații, costuri, sponsorizări | dacă apar afirmații medicale | da | da |
| Contracte, politici, date legale, confidențialitate | dacă apar afirmații medicale | da | da, dacă apar sume |
| Povestea sau datele unui beneficiar | da | da | da, dacă apar sume |
| Newsletter, răspuns public, anunț al asociației | da | da | da |
| Cod, stil, teste, automatizări care nu schimbă ce citește sau folosește vizitatorul | – | – | – |

Donațiile, sponsorizările și transparența trec în plus prin „Verificarea din perspectiva contabilului”, la finalul acestui fișier.

La îndoială se aplică toate trei. Ce schimbă texte, cifre sau linkuri arată `python3 tools/risc.py`.

## Cum se aplică

1. Înainte de orice publicare, push, programare în Buffer sau trimitere: treci conținutul prin listele potrivite din tabel.
2. Ce nu trece și se poate corecta: corectezi, cu sursa exactă.
3. Ce nu trece și nu se poate verifica sau ține de o decizie a asociației: **nu publici**; îi spui lui Alex ce lipsește.
   La o postare, listele de aici se aplică pe lângă checklistul din secțiunea 10 a [standardului editorial](../docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md); rezultatul lui se scrie pe un rând separat, `Checklist: …` (formatul e în [social/BRIEF.md](social/BRIEF.md)).
4. Mesajul final către Alex se încheie cu ce s-a verificat și de cine, numai pentru ce s-a aplicat:

       Verificat de Claude: medical față de surse ✔ · juridic pe documente ✔ · cifre față de extrase ⚠ (motivul)
       Revizie de specialist: medic nu · avocat nu · contabil nu

   „Nu” devine „da, <numele și data>” doar dacă omul a văzut chiar versiunea aceasta. La o modificare doar tehnică: `Verificat: teste N/N · Codex PASS <SHA>. Fără conținut.`

## Afirmații medicale

**A doua verificare, separată.** Pagina ACC și textele noi despre tratamente, prognostic sau studii clinice se mai verifică o dată, într-o sesiune nouă, care nu a scris textul și primește doar textul și sursele. Rezultatul e un tabel, câte un rând pentru fiecare afirmație importantă:

| Afirmația | Sursa exactă | Ce spune sursa | Certitudine | Propunere |
|---|---|---|---|---|

Certitudinea e una dintre: *susținută*, *susținută parțial*, *nesusținută*, *neverificabilă*. Ce e *nesusținut* sau *neverificabil* nu se publică; ce e *susținut parțial* se reformulează cât spune sursa. Un articol făcut dintr-o postare verificată astfel, cu aceleași fapte, nu reia verificarea. Nu e o validare făcută de un medic.


- Fiecare cifră are link la pagina exactă din care vine (articol, DOI, raport), nu doar la site-ul instituției. Cifra din imagine se verifică la fel ca cea din text.
- Comparațiile folosesc același indicator, același an, aceeași populație și aceeași sursă (greșeala din decembrie: România 2023, sursă OCDE, comparată cu media UE 2024, alt raport).
- Un rezultat valabil pentru un subgrup nu se generalizează (greșeala din decembrie: „jumătate din risc” era valabil doar la bărbați; la femei era o treime).
- Se spune tipul de studiu, faza, mărimea și populația. Risc relativ vs. absolut. Celule sau animale ≠ oameni. Studiu clinic ≠ tratament aprobat.
- Titlurile nu exagerează („dovedește” → „arată”, când e un singur studiu).
- Nicio promisiune de acces la studii clinice sau de eficacitate; formulări de informare și sprijin.
- Fiecare postare are „📚 Surse” completate clar și, imediat după, disclaimerul: „⚠️ Text informativ, bazat pe articolele și studiile de la Surse. Nu înlocuiește sfatul medicului.” (regula lui Alex, 22 dec. 2026; înlocuiește „ℹ️ Rol informativ și educativ…”). Postările fără conținut medical spun la fel de clar că nu sunt sfat medical. Unde e cazul, „⚖️ Spus corect”.
- Termenii pe care cititorul probabil nu îi știe se explică pe loc, iar textul are un fir continuu, fără salturi între idei.
- Asociația nu are medic care să revizuiască postările (22 dec. 2026). Din text ȘI din imagine se scoate orice ar cere validarea unui medic: medicamente recomandate, doze, contraindicații, comparații între tratamente din care un pacient ar putea trage o concluzie pentru el. Se trimite la medic sau la un serviciu oficial.
- La postări, titlul, structura, întrebarea pentru cititori, îndemnul, emoji și hashtagurile urmează [standardul editorial](../docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md) (regula lui Alex, 1 ian. 2027), nu lista aceasta. Aici rămân verificarea afirmațiilor și regulile care țin de orice text. Titlurile de serie: titlul atrăgător are prioritate, iar numărul episodului se spune în primele rânduri și în imagine.
- Întâi cititorul, apoi asociația (regula lui Alex, 25 dec. 2026), la absolut tot ce postăm: din titlu și din primele rânduri se înțelege ce câștigă cititorul (ce află, ce poate face, ce îi e mai ușor). Abia după aceea se spune ce câștigă asociația, deschis și sincer, când câștigă ceva (abonați, donații, 3,5% din impozit, sponsorizări). Nu ascundem interesul asociației, nu îl prezentăm ca fiind al cititorului și nu inventăm ori umflăm un beneficiu.
- Întrebarea pentru cititori: din 1 ian. 2027, de regulă una la postările informative (înainte, 27 dec. 2026, numai când era firească). E marcată cu 💬 și stă înainte de Surse, ca disclaimerul să rămână imediat după ele. Nu cere diagnostice, tratamente sau alte date medicale personale și nu oferă o alegere pe care asociația nu o respectă.
- Imaginea postării se verifică împreună cu textul: nu promite mai mult decât el, iar cifra din ea are aceeași sursă. Cum arată: [tools/social/README.md](social/README.md).
- Facebook și Instagram au aceleași fapte și aceleași surse; la carusel, textul de Instagram poate fi mai scurt.
- Cine face postarea, cine o verifică și când se programează: [tools/social/BRIEF.md](social/BRIEF.md). Fără aprobarea explicită a lui Alex pentru publicare, ciorna rămâne în Drafts.
- Bifa din mesajul final înseamnă verificare față de surse, nu revizuire de către un medic.
- Nu se menționează medicamentul sau detaliile studiului clinic al lui Alex.

## Date și afirmații juridice

- Nicio afirmație de fapt neverificabilă (greșeala din decembrie: „Ne-ați întrebat…” fără dovadă că cineva a întrebat). Citatele și atribuirile au sursă.
- Statutul juridic și fiscal (Registrul entităților, deductibilitate, 501(c)(3), Formular 230/177) se afirmă doar dacă e verificat; donațiile din străinătate nu sunt deductibile.
- GDPR: nu se publică date de sănătate ale altor persoane; beneficiarii sponsorizărilor cu destinație specială nu se numesc; sponsorii se publică doar cu acordul lor; politica de confidențialitate rămâne valabilă pentru orice flux nou de date.
- Textul contractelor, datele legale, IBAN-urile, și linkurile Stripe se schimbă doar cu acordul explicit al lui Alex sau al Georgianei; la contract se crește versiunea modelului (assets/contract.js, `MODEL`).
- Conflict de interese: orice decizie care îi privește pe Alex sau pe Georgiana (plăți, sponsorizări, comunicare) e semnalată, iar regula de abținere se aplică după ce asociația adoptă politica.
- Imagini: doar proprii sau cu drept de folosire; nicio fotografie a unei persoane publice.

## Cifre și bani

**Concluzia verificării** e una dintre trei, cu perioada și documentele folosite:
- **reconciliat:** diferența e zero sau e explicată printr-un document (comision, curs, decontare);
- **nereconciliat:** a rămas o diferență neexplicată; se spune suma și nu se publică;
- **neverificabil:** lipsește un document; se spune care și nu se publică.


- Orice sumă publicată se reconciliază cu extrasele de cont și cu raportul Stripe (sold de deschidere + intrări − comisioane − cheltuieli ± diferențe de curs = sold de închidere).
- Se spune data situației, cursul BNR folosit și data lui, dacă suma e netă sau brută.
- Raportul conține doar banii asociației. Banii primiți personal de Alex (Zelle, scos de pe site pe 23 decembrie 2026) nu se adună și nu se promovează pe site.
- Istoricul modificărilor nu se rescrie (regula lui Alex, 23 decembrie 2026): notele deja publicate rămân cum sunt. O corectură se face printr-o notă nouă, cu data, suma și motivul.
- Afișare conservatoare: nicio reclasificare fără confirmare scrisă de la Alex sau Georgiana; fiecare schimbare are o intrare în changelog (RO/EN/DE).
- `python3 tools/validate.py` trebuie să dea 0 erori înainte de push.

## Verificarea din perspectiva contabilului

Regula lui Alex (31 decembrie 2026): orice modificare legată de donații, sponsorizări sau transparență trece și prin lista aceasta,
înainte de PR. Intră aici texte, cifre, contracte, formulare, pași și postări, în orice limbă, și codul care calculează sau
ascunde o sumă. O face Claude, ca citire separată, după ce textul e gata. Nu e părerea unui contabil și nu o înlocuiește.

1. **Operațiunea e numită corect?** Donație, sponsorizare, redirecționare prin Formularul 177 (firme) și 3,5% prin Formularul 230
   (persoane fizice) sunt lucruri diferite, cu acte diferite.
2. **Cine are facilitatea?** Dreptul de a sponsoriza e separat de dreptul la o facilitate fiscală. Se spune pentru cine e valabilă și
   pentru cine nu (impozit pe profit, microîntreprindere, impozit minim, firmă fără profit sau cu impozitul neachitat).
3. **Când?** Anul fiscal, data contractului, termenul de depunere. Regula e în vigoare azi, cu link la actul oficial.
4. **Cât?** Procentele, plafonul și la ce se aplică. Fără „deductibil 100%” și fără economii promise.
5. **Ce acte rămân?** Fiecare sumă are contract, factură, extras sau dovadă de plată. Dacă lipsește ceva, se spune ce.
6. **Contractul e firesc pentru o firmă?** Fără obligații inutile pentru sponsor. O clauză neobișnuită se întreabă contabila înainte,
   chiar dacă pare corectă juridic (31 decembrie 2026: art. 4.8 și dovada depunerii, scoase din contractul 177).
7. **Sumele se închid?** Perioada, moneda, cursul, comisioanele și soldul se potrivesc cu documentele (vezi „Cifre și bani”).
8. **Se potrivește peste tot?** Pagina pentru firme, Întrebări frecvente, Donează, Transparență, contractul, EN și DE spun același lucru.
9. **Trimite la contabil?** Unde depinde de situația firmei, textul spune să confirme cu contabilul ei.

Ce nu se poate confirma dintr-un act oficial sau dintr-un document al asociației devine întrebare pentru contabilă și nu se publică până
la răspuns. În descrierea PR-ului și în raportul către Alex: `Din perspectiva contabilului, verificat de Claude: puncte trecute, ce s-a
corectat, ce rămâne de întrebat contabila`.
