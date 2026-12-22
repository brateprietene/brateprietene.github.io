# Articole din postările de pe social media

Fiecare postare publicată pe Facebook/Instagram de Asociația Brațe Prietene devine și articol pe site (decizia lui Alex, 17 dec 2026).

Înainte de publicare, fiecare articol trece prin filtrul din tools/AUDIT-ECHIPA.md (contabil, jurist, medic).

## Pași
1. `git pull --rebase`.
2. Găsește în Buffer postările trimise (status `sent`) care nu apar încă în `content/articole.json` (câmpul `postari_buffer` conține ID-urile postărilor Buffer, Facebook și Instagram, deja transformate).
3. Pentru fiecare, adaugă un obiect în `content/articole.json`:
   - `slug`: din titlu, fără diacritice, cu cratime, unic;
   - `data`: data publicării postării (AAAA-LL-ZZ, ora României);
   - `categorie`: una dintre `Date și statistici`, `Prevenție`, `Depistare`, `Tratamente`, `Istoria tratamentelor`, `Nutriție`, `Viața cu cancerul`, `Noutăți` (anunțurile asociației);
   - `titlu`, `rezumat` (1–2 propoziții), `corp` (HTML: `<p>`, `<h2>`, `<ul><li>`, `<strong>`), `surse` (listă de texte), `postari_buffer` (ID-urile Facebook și Instagram).
4. `python3 tools/articole.py` (refăce și secțiunea „Articole recente” de pe prima pagină, cu cele mai noi 8 articole), apoi cache-bust: `NV=$(date +%Y%m%d%H%M); sed -i -E "s#\?v=[0-9]+#?v=$NV#g" *.html articole/*.html`.
5. `python3 tools/csp.py` (actualizează politica de securitate a paginilor noi), apoi `python3 tools/validate.py` (trebuie 0 erori).
6. Verifică local (`python3 tools/server.py 8767`): pagina se deschide, fără erori, fără depășire orizontală la 390 px.
7. Commit și push pe `main`.

## Cum se rescrie o postare
- Ton profesional, de articol, nu de social media: fără emoticoane, fără titluri cu litere Unicode bold, fără hashtaguri, fără „dă share”, „urmărește-ne”, „link în bio”.
- Fără persoana a doua familiară („tu”); formulări impersonale sau „dumneavoastră” doar unde e nevoie.
- Aceleași fapte și cifre ca în postare. Nu adăuga cifre noi. Verifică fiecare cifră pe sursă; dacă una nu se confirmă, corecteaz-o cu valoarea confirmată și sursa ei sau elimin-o, și spune-i lui Alex (postarea publicată rămâne cum e).
- Cifrele trebuie să fie consecvente cu articolele deja publicate (același indicator, același an, aceeași sursă).
- Subtitlurile din postare devin `<h2>`; „Ce merită să rețineți” devine „De reținut”; „Vestea bună” devine o încheiere sobră.
- Sursele din postare se trec în `surse`, fiecare ca `{"text": "Autor/instituție, titlu, publicație, an", "url": "https://…"}`, cu link la articolul, ghidul, raportul sau pagina exactă din care vine cifra (DOI, PubMed, PDF-ul raportului), nu doar la site-ul instituției. O cifră fără sursă verificabilă nu intră în articol.
- După ce ai verificat cifrele și sursele, pune în articol `"verificat": "AAAA-LL-ZZ"` (data verificării); apare pe pagină sub surse. Dacă modifici textul unui articol publicat, pune și `"actualizat": "AAAA-LL-ZZ"` și actualizează `verificat`.
- Postări fără conținut de articol (doar un îndemn, de exemplu „invită-ți prietenii”, sau doar o imagine): nu se transformă; spune-i lui Alex care au fost sărite.
- Politica soluțiilor (tools/social/README.md, 22 dec 2026): secțiunea „Ce funcționează” din postare devine `<h2>Ce funcționează</h2>`, cu aceleași soluții testate, cifre absolute și surse exacte.
- Nu menționa medicamentul sau detaliile studiului clinic al lui Alex.
