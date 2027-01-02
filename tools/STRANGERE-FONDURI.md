# Strângerea de fonduri: pauză și reluare

Ghid intern (tools/ nu se publică pe site).

## Ce s-a hotărât

Din 1 ianuarie 2027, asociația a încheiat campania de strângere de fonduri pentru Alex și a pus pe pauză donațiile directe (card și transfer). Rămân redirecționarea a 3,5% din impozit și sponsorizarea firmelor. Este decizia asociației, nu a beneficiarului; textele publice vorbesc în numele asociației. Strângerea se reia, în toate formele, când apare un proiect nou, cineva care are nevoie de ajutor sau când Alex are din nou nevoie.

## Ce s-a scos și ce a rămas

PR-ul „Campania pentru Alex se încheie” (ramura `campanie-alex-incheiata`). Ultima versiune cu donațiile active: commitul `4afdcfb` de pe `main`.

- **Scos:** butoanele Stripe și IBAN-urile de donații de pe prima pagină (cu butoanele „Copiază”), „Donează” din antet, din meniul de telefon, din subsol și de pe pagini, banda fixă de jos pe telefon (`index.html`, `tools/articole.py`, `assets/ui.js`, `assets/site.css`), butonul plutitor și caseta de donație din poveste (`assets/proiecte.js`), textele care invitau la donații (FAQ, Transparență, `content/acasa.json`, `assets/i18n*.js`).
- **Rămas:** datele de plată în `content/plati.json` (sursa unică), `multumim.html` (pagina la care trimit linkurile Stripe cât timp sunt active), sponsorizarea cu contractul și IBAN-ul în lei, pagina 3,5%, Transparența întreagă, istoricul, politica de confidențialitate pentru donațiile primite.
- **Verificat automat:** `tools/validate.py` oprește publicarea dacă reapare un link Stripe, un IBAN de donații sau un „Donează”. La reluare, regula se scoate în același PR.

## Cum se reia

1. Ramură nouă din `main`. Pornește de la versiunea veche a fișierelor: `git diff 4afdcfb main -- index.html assets/ content/acasa.json content/proiecte.json faq.html transparenta.html tools/articole.py tools/validate.py tools/test_e2e.py` arată exact ce s-a schimbat. Nu reface orbește: păstrează ce s-a adăugat între timp (de exemplu „Newsletter” în meniu).
2. Linkurile Stripe și IBAN-urile se iau din `content/plati.json`. Înainte, Alex verifică în Stripe că linkurile sunt active (le poate dezactiva și reactiva din dashboard).
3. Textele noi spun pentru cine și pentru ce se strâng banii; povestea și cifrele, numai cu aprobarea lui Alex.
4. Intrare nouă în istoricul de la Transparență (`content/transparenta.json`), cu data zilei în care se publică. Istoricul vechi nu se rescrie.
5. Newsletterul și briefurile pentru Muse (`tools/social/BRIEF.md`, blocul obligatoriu) pot pomeni din nou donațiile, după șablonul D din [standardul editorial](../docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md); se actualizează și secțiunea lui 14, punctul 4.
6. Testele (`python3 tools/pregateste.py --teste`), review Codex, aprobarea lui Alex (`tools/risc.py`), apoi `tools/publica.py`.
