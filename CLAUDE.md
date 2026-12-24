# brateprietene.ro: instrucțiuni pentru Claude

Site-ul Asociației Brațe Prietene. Vorbește cu Alex în română, scurt și clar. Fii calibrat: spune ce ai verificat și ce nu.

**Repository-ul e public.** Nu pune în el parole, tokenuri, extrase de cont, date personale, nume de donatori sau de alți beneficiari, poze cu persoane fără acord scris.

## Cum lucrezi

Site static (HTML, `assets/`, date în `content/`), fără framework. Publicarea se face automat când ceva ajunge în `main`.

Pe Mac, Python-ul proiectului e în afara repository-ului: `PY=../python/bin/python`. Dacă lipsește, folosește `python3` cu `playwright`, `pillow` și `pypdf` instalate.

1. **Început:** `git fetch`, apoi o ramură nouă din `origin/main`. În `main` publică și sarcinile automate, deci nu porni de la o versiune veche. Dacă există modificări nesalvate, întreabă-l pe Alex; nu le șterge.
2. **Vezi local:** `$PY tools/server.py 8767`, apoi http://127.0.0.1:8767
3. **Pregătește:** `$PY tools/pregateste.py --teste` regenerează articolele, cifrele statice, CSP-ul, `/en/` și `/de/`, apoi validează și testează. Trebuie 0 erori și toate testele trecute.
4. **Arată-i lui Alex** ce s-a schimbat și linia de audit (mai jos).
5. **Publică numai după ce Alex spune da:** commit, `git push -u origin <ramura>`, `gh pr create`, `gh pr merge --squash`. Nu face push direct pe `main` și nici force push.
6. **Verifică după publicare:** `gh run watch` pentru „Publicare site”, apoi pagina live.

La prima publicare de pe un calculator: verifică `gh auth status`. Dacă nu e autentificat, Alex rulează singur `gh auth login --hostname github.com --git-protocol https --web`. Nu cere și nu primi tokenuri sau parole. Pentru commituri folosește adresa noreply de la GitHub, setată doar pentru acest repository.

## Reguli de la Alex

- Orice modificare trece prin [tools/AUDIT-ECHIPA.md](tools/AUDIT-ECHIPA.md). Citește-l înainte să schimbi texte, cifre sau date. Mesajul final se încheie cu `Audit: contabil ✔ · jurist ✔ · medic ✔`, cu ⚠ și motivul unde e o problemă.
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

Româna e în HTML. Engleza și germana sunt în `assets/i18n.js`: orice text nou în română are nevoie de traducerile lui. `/en/` și `/de/` se generează (`tools/limbi.py`) și nu se editează. Elementele cu clasa `fara-de` nu apar în germană.

## Ghiduri

- Articole: [tools/ARTICOLE.md](tools/ARTICOLE.md)
- Newsletter: [tools/NEWSLETTER.md](tools/NEWSLETTER.md)
- Postări și imagini: [tools/social/README.md](tools/social/README.md)
- Biblioteci incluse: [tools/BIBLIOTECI.md](tools/BIBLIOTECI.md)
