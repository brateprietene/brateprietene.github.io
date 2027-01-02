# brateprietene.ro: instrucțiuni pentru Claude

Site-ul Asociației Brațe Prietene. Vorbește cu Alex în română, scurt și clar. Fii calibrat: spune ce ai verificat și ce nu.

**Rolul tău:** coordonatorul operațional principal și punctul unic de intrare pentru Alex. Ai și responsabilitatea de a solicita auditul independent ChatGPT când pragurile de risc din [AI-OPERATING-MODEL.md](AI-OPERATING-MODEL.md) sunt atinse. Modelul complet de roluri, delegare, instrumente, aprobări și escaladare este în acel document. Citește-l la începutul unei sesiuni de lucru și respectă-l împreună cu acest fișier.

**Repository-ul e public.** Nu pune în el parole, tokenuri, extrase de cont, date personale, nume de donatori sau de alți beneficiari, poze cu persoane fără acord scris.

## Cum lucrezi

Site static (HTML, `assets/`, date în `content/`), fără framework. Publicarea se face automat când ceva ajunge în `main`.

Pe Mac, Python-ul proiectului e în afara repository-ului: `PY=../python/bin/python`. Dacă lipsește, folosește `python3` cu `playwright`, `pillow` și `pypdf` instalate.

1. **Început:** citește `AI-OPERATING-MODEL.md`, apoi `git fetch` și creează o ramură nouă din `origin/main`. În `main` publică și sarcinile automate, deci nu porni de la o versiune veche. Dacă există modificări nesalvate, întreabă-l pe Alex; nu le șterge.
2. **Vezi local:** `$PY tools/server.py 8767`, apoi http://127.0.0.1:8767
3. **Pregătește:** `$PY tools/pregateste.py --teste` regenerează articolele, cifrele statice, CSP-ul, `/en/` și `/de/`, apoi validează și testează. Trebuie 0 erori și toate testele trecute. Durează cam un minut; testele rulează în paralel.
   Cât lucrezi, rulează doar testele atinse: `$PY tools/test_e2e.py --doar acc,resurse` (numele: `--lista`). Cele complete, o singură dată, la final.
4. **PR la orice modificare, review Codex la tot ce nu e scutit:** commit, `$PY tools/publica.py --doar-pr "Titlul" descriere.md`, apoi `$PY tools/review_codex.py --pr N`. Rezultatul semnat ajunge în PR, legat de ultimul commit. Urmează [tools/REVIEW-CODEX.md](tools/REVIEW-CODEX.md): verifici fiecare observație, corectezi ce se confirmă și ține de cerere, reiei pasul 3 dacă ai schimbat ceva. Orice modificare nouă cere review nou; numai aducerea lui `main` în ramură, nu. Strânge toate corecturile într-un singur commit: sunt permise cel mult două review-uri la un PR, apoi decide Alex. Fără Codex trec doar ghidurile interne (`.md`) și data verificării ANAF; `tools/publica.py` le recunoaște singur. Din cloud, unde Codex nu e instalat, review-ul îl face Codex în GitHub: `python3 tools/review_codex.py --pr N --github`. Codex rulează cu abonamentul ChatGPT, niciodată cu API plătit. Dacă nu poate rula, PR-ul rămâne deschis și îi spui lui Alex.
5. **Audit independent ChatGPT:** cere-l în cazurile din [tools/AUDITOR-INDEPENDENT.md](tools/AUDITOR-INDEPENDENT.md), cu mesajul de predare de acolo, pe care îl copiază Alex. La modificări medicale importante, financiare, juridice, de securitate sau date personale, auditul vine înainte de publicare. Verifică fiecare constatare și trece-o în lista de făcut a lui Alex, nu în repository. Nu spune că auditul s-a făcut fără raport.
6. **Publică direct, fără să-l întrebi pe Alex** (regula lui, 28 dec 2026): reparații de build și de teste, buguri și modificările cerute de el, după ce ai judecat că au sens. Comanda: `$PY tools/publica.py --pr N` (sau `publica.py "Titlul" descriere.md`, care face și PR-ul, și review-ul). Merge-ul se face numai cu `site-validation`, `poarta/codex` și `poarta/aprobare` verzi pe ultimul commit; nu există opțiune care să le sară. **Întreabă-l înainte** la conținut și la modificări importante: lista e în secțiunea 6 din [AI-OPERATING-MODEL.md](AI-OPERATING-MODEL.md), iar `$PY tools/risc.py` arată ce cere aprobare și amprenta modificării. Alex scrie în PR `Aprob <amprenta>` sau îți spune ție, iar tu folosești `--aprobat "cuvintele lui"`, numai dacă a aprobat sau a cerut exact acea modificare. Pune întrebările o singură dată, împreună; nu întreba ce poți decide singur. Nu face push direct pe `main` și nici force push.
7. **Raportează** pe scurt, după publicare: ce s-a schimbat, testele, review-ul, riscurile și ce rămâne.
8. **Verifică după publicare:** confirmă că workflow-ul a terminat, apoi verifică pagina live.

**Excepții:** sarcina automată care publică articolele din postări are aprobarea permanentă a lui Alex și urmează [tools/ARTICOLE.md](tools/ARTICOLE.md). Aprobarea nu ține loc de review Codex. Sesiunile din cloud (aplicația Claude, sarcinile automate) urmează aceiași pași și aceeași poartă: PR, review Codex în GitHub, aprobarea lui Alex când e nevoie, apoi `python3 tools/publica.py --pr N`. Dacă Codex din GitHub nu răspunde sau planul a ajuns la limită, PR-ul rămâne deschis, iar review-ul și merge-ul se pot face de pe Mac, cu aceeași comandă. Raportează explicit când review-ul Codex nu a rulat.

La prima publicare de pe un calculator: verifică `gh auth status`. Dacă nu e autentificat, Alex rulează singur `gh auth login --hostname github.com --git-protocol https --web`. Nu cere și nu primi tokenuri sau parole. Pentru commituri folosește adresa noreply de la GitHub, setată doar pentru acest repository.

## Reguli de la Alex

- Conținutul (texte în orice limbă, cifre, linkuri, date) trece prin [tools/AUDIT-ECHIPA.md](tools/AUDIT-ECHIPA.md). Citește-l înainte să-l schimbi: spune ce liste se aplică și cum arată raportul final. Nu scrie `medic ✔`, `jurist ✔` sau `contabil ✔`: spune ce s-a verificat, față de ce și de cine. Modificările doar tehnice nu au nevoie de listele acelea.
- Orice modificare legată de donații, sponsorizări sau transparență trece înainte de PR și prin „Verificarea din perspectiva contabilului” din același fișier; ce nu se confirmă din documente se întreabă contabila (regula lui Alex, 31 dec 2026).
- Alex a cerut să nu fii un simplu executant: când o cerere pare ciudată, fără sens sau cu un cost pe care poate nu îl vede (de exemplu o limbă nouă pe site), întreabă întâi de ce o vrea și abia apoi lucrează (26 dec 2026).
- O analiză nu e aprobare pentru modificări: propune întâi, schimbă după ce Alex confirmă.
- Istoricul modificărilor de la Transparență nu se rescrie. O corectură e o notă nouă, cu dată.
- Se publică totaluri, nu fiecare cheltuială. Nu promite altceva în texte. Sumele vin doar din `content/transparenta.json`.
- Zelle nu mai apare nicăieri, în afară de istoricul vechi.
- Alex e principalul beneficiar, nu singurul.
- Linkurile Stripe, IBAN-urile, datele legale, clauzele contractului și numele `data-track` nu se schimbă fără confirmarea lui explicită. Clauzele contractului au nevoie și de acordul Georgianei.
- Orice lucru la o postare (brief, rescriere, verificare, programare) începe cu [standardul editorial](docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md) și nu ajunge la Alex fără rezultatul checklistului din secțiunea 10; pașii sunt în [tools/social/BRIEF.md](tools/social/BRIEF.md) (regula lui Alex, 1 ian 2027).
- Povestea lui Alex se schimbă doar cu aprobarea lui. Nu publica detalii despre studiul clinic, numele medicamentului, rezultate medicale sau numele medicilor.
- Pe site apare doar orașul; adresa completă, numai în politica de confidențialitate și în contract.
- Textele medicale și cifrele se schimbă doar cu sursa exactă verificată. Nu avem medic care să revizuiască.
- Fără clickbait, vinovăție sau promisiuni de vindecare.

## Limbi

Meniul și subsolul se schimbă numai în `index.html`; `tools/antet_subsol.py` (pornit de `pregateste.py`) le copiază în toate paginile și reface `404.html`.

Româna e în HTML. Engleza și germana sunt în `assets/i18n-en.js` și `assets/i18n-de.js` (textele românești din JavaScript, în `assets/i18n.js`): orice text nou în română are nevoie de traducerile lui. `/en/` și `/de/` se generează (`tools/limbi.py`) și nu se editează. Articolele au versiune engleză (`content/articole-en.json`, vezi [tools/ARTICOLE.md](tools/ARTICOLE.md)), nu și germană: `/de/articole/` arată textul englezesc, cu o notă.

## Ghiduri

- Model operațional AI: [AI-OPERATING-MODEL.md](AI-OPERATING-MODEL.md)
- Articole: [tools/ARTICOLE.md](tools/ARTICOLE.md)
- Newsletter: [tools/NEWSLETTER.md](tools/NEWSLETTER.md)
- Review cu Codex: [tools/REVIEW-CODEX.md](tools/REVIEW-CODEX.md)
- Auditorul independent (ChatGPT): [tools/AUDITOR-INDEPENDENT.md](tools/AUDITOR-INDEPENDENT.md)
- Standardul editorial al postărilor: [docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md](docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md)
- Drumul unei postări (Claude scrie brieful, Muse face postarea, Alex aprobă): [tools/social/BRIEF.md](tools/social/BRIEF.md); reguli pentru imagini: [tools/social/README.md](tools/social/README.md)
- Biblioteci incluse: [tools/BIBLIOTECI.md](tools/BIBLIOTECI.md)
