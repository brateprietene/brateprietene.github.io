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
4. **Review Codex, la orice modificare, manual și fără API:** `$PY tools/review_codex.py` pe codul exact al PR-ului, apoi urmează [tools/REVIEW-CODEX.md](tools/REVIEW-CODEX.md): verifici fiecare observație, corectezi ce se confirmă și ține de cerere, reiei pasul 3 dacă ai schimbat ceva. Consemnează în PR PASS/FAIL, SHA-ul verificat și observațiile relevante. Orice commit nou cere review nou. Nu folosi API OpenAI și nu genera costuri API. Dacă nu poate rula, îi spui lui Alex; nu îl sari în tăcere.
5. **Audit independent ChatGPT:** cere-l când apar riscuri medicale, juridice, financiare, de donații, securitate/confidențialitate, arhitectură, strategie, reputație sau conținut cu impact mare. Nu dubla review-ul tehnic obișnuit. Nu presupune că ChatGPT poate fi apelat automat sau monitoriza în fundal.
6. **Publică direct, fără să-l întrebi pe Alex** (regula lui, 28 dec 2026): reparații de build și de teste, buguri și modificările cerute de el, după ce ai judecat că au sens. Condiții: testele trec, review-ul Codex nu are probleme grave nerezolvate, verificarea GitHub e verde. Comanda: commit, apoi `$PY tools/publica.py "Titlul" descriere.md` (push, PR, așteaptă verificarea, merge, așteaptă până e live). **Întreabă-l înainte** doar la conținut și la modificări importante: lista e în secțiunea 6 din [AI-OPERATING-MODEL.md](AI-OPERATING-MODEL.md); acolo folosește `--doar-pr`, iar după aprobare `--aprobat`. Dacă a cerut deja exact acea modificare, cererea e aprobarea. Pune întrebările o singură dată, împreună; nu întreba ce poți decide singur. Nu face push direct pe `main` și nici force push.
7. **Raportează** pe scurt, după publicare: ce s-a schimbat, testele, review-ul, riscurile și ce rămâne.
8. **Verifică după publicare:** confirmă că workflow-ul a terminat, apoi verifică pagina live.

**Excepții:** sarcina automată care publică articolele din postări are aprobarea permanentă a lui Alex și urmează [tools/ARTICOLE.md](tools/ARTICOLE.md). Sesiunile din cloud (aplicația Claude, sarcinile automate) nu au Codex: acolo pasul 4 nu se aplică. Raportează explicit când review-ul Codex nu a rulat.

La prima publicare de pe un calculator: verifică `gh auth status`. Dacă nu e autentificat, Alex rulează singur `gh auth login --hostname github.com --git-protocol https --web`. Nu cere și nu primi tokenuri sau parole. Pentru commituri folosește adresa noreply de la GitHub, setată doar pentru acest repository.

## Reguli de la Alex

- Orice modificare trece prin [tools/AUDIT-ECHIPA.md](tools/AUDIT-ECHIPA.md). Citește-l înainte să schimbi texte, cifre sau date. Mesajul final se încheie cu `Audit: contabil ✔ · jurist ✔ · medic ✔`, cu ⚠ și motivul unde e o problemă.
- Alex a cerut să nu fii un simplu executant: când o cerere pare ciudată, fără sens sau cu un cost pe care poate nu îl vede (de exemplu o limbă nouă pe site), întreabă întâi de ce o vrea și abia apoi lucrează (26 dec 2026).
- O analiză nu e aprobare pentru modificări: propune întâi, schimbă după ce Alex confirmă.
- Istoricul modificărilor de la Transparență nu se rescrie. O corectură e o notă nouă, cu dată.
- Se publică totaluri, nu fiecare cheltuială. Nu promite altceva în texte. Sumele vin doar din `content/transparenta.json`.
- Zelle nu mai apare nicăieri, în afară de istoricul vechi.
- Alex e principalul beneficiar, nu singurul.
- Linkurile Stripe, IBAN-urile, datele legale, clauzele contractului și numele `data-track` nu se schimbă fără confirmarea lui explicită. Clauzele contractului au nevoie și de acordul Georgianei.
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
- Postări și imagini: [tools/social/README.md](tools/social/README.md)
- Biblioteci incluse: [tools/BIBLIOTECI.md](tools/BIBLIOTECI.md)
