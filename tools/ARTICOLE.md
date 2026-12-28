# Articole din postările de pe social media

Fiecare postare publicată pe Facebook/Instagram de Asociația Brațe Prietene devine și articol pe site (decizia lui Alex, 17 dec 2026).

Înainte de publicare, fiecare articol trece prin listele din tools/AUDIT-ECHIPA.md (medical, juridic, cifre).

## Pași
1. `git pull --rebase`.
2. Găsește în Buffer postările trimise (status `sent`) care nu apar încă în `content/articole.json` (câmpul `postari_buffer` conține ID-urile postărilor Buffer, Facebook și Instagram, deja transformate).
3. Pentru fiecare, adaugă un obiect în `content/articole.json`:
   - `slug`: din titlu, fără diacritice, cu cratime, unic;
   - `data`: data publicării postării (AAAA-LL-ZZ, ora României);
   - `categorie`: una dintre `Date și statistici`, `Prevenție`, `Depistare`, `Tratamente`, `Istoria tratamentelor`, `Nutriție`, `Viața cu cancerul`, `Noutăți` (anunțurile asociației);
   - `titlu`, `rezumat` (1–2 propoziții), `corp` (HTML: `<p>`, `<h2>`, `<ul><li>`, `<strong>`), `surse` (listă de texte), `postari_buffer` (ID-urile Facebook și Instagram).
   - `coperta`: `{"mare": "4 din 10", "text": "…"}`, o singură idee din articol pentru cardul de pe prima pagină, apoi `python3 tools/coperte.py`. Se omite când imaginea postării are deja o singură idee și text mare.
   - `titlu_seo` (când titlul are peste 49 de caractere) și `descriere_seo` (când rezumatul are peste 160): variante scurte pentru Google, cu aceleași fapte; pe pagină rămân titlul și rezumatul întregi.
   - `imagine_alt`: descrierea imaginii postării (textul alternativ din Buffer, corectat dacă articolul a corectat o cifră).
   **Imaginea postării (cerută de Alex, 23 dec 2026):** fiecare articol are și poza din postare. Fișierele originale sunt pe ramurile `social-*` ale acestui repository (`git ls-tree -r --name-only origin/social-2026-w52 | grep social`; `git show origin/<ramură>:<cale> > /tmp/poza.png`); de exemplu `tools/social/2026-w52/ilustrate/28-foto.jpg` pentru postarea din 28 decembrie. Uită-te la imagine și compară-o cu textul alternativ din Buffer: trebuie să fie chiar cea publicată. La postările făcute de Muse originalul nu e în repository: descarcă imaginea de pe Facebook din adresa `source` din Buffer; dacă serverul e blocat, publică articolul fără imagine și cere-i-o lui Alex, ca mai jos. Apoi `python3 tools/imagini_articole.py /tmp/poza.png <slug>` (face .jpg și .webp).
   Cifrele de pe imagine trebuie să fie cele din articol. Dacă nu se potrivesc sau nu găsești originalul, publică articolul fără imagine și spune-i lui Alex; serverul de imagini Buffer nu e accesibil din linia de comandă, așa că îi poți cere poza.
4. `python3 tools/articole.py` (refăce și secțiunea „Articole recente” de pe prima pagină, cu cele mai noi 8 articole), apoi cache-bust: `NV=$(date +%Y%m%d%H%M); sed -i -E "s#\?v=[0-9]+#?v=$NV#g" *.html articole/*.html`.
5. `python3 tools/csp.py` (actualizează politica de securitate a paginilor noi), apoi `python3 tools/validate.py` (trebuie 0 erori).
6. Verifică local (`python3 tools/server.py 8767`): pagina se deschide, fără erori, fără depășire orizontală la 390 px.
7. Creează un branch dedicat, adaugă fișierele (`git add assets/articole articole content sitemap.xml index.html` și imaginile noi, .jpg și .webp), fă commit și deschide un Pull Request către `main` cu `python3 tools/publica.py --doar-pr "Articol nou: <slug>"`. Nu face push direct în `main`. Merge-ul cere review Codex: `python3 tools/publica.py --pr N` îl cere (din cloud, prin GitHub), așteaptă și publică numai dacă poarta e verde. Articolele nu sunt scutite de Codex. Dacă review-ul nu vine, oprește-te și spune-i lui Alex numărul PR-ului. Articolele din postări deja publicate au aprobarea permanentă a lui Alex; `tools/risc.py` o recunoaște numai dacă articolul are `postari_buffer`, iar articolele vechi și uneltele sunt neatinse.

## Traducerea în engleză (cerută de Alex, 26 dec 2026)
Fiecare articol nou se publică împreună cu versiunea lui engleză, la `/en/articole/<slug>`. Fără traducere, articolul rămâne doar în română și `validate.py` dă un avertisment.

1. În `content/articole-en.json` adaugă sub același `slug`: `titlu`, `rezumat`, `corp`, `surse` (doar textele, în aceeași ordine; linkurile vin din română), `coperta` (`{"mare", "text"}`, obligatorie: imaginea postării are textul în română), plus `titlu_seo` (titlu peste 49 de caractere) și `descriere_seo` (rezumat peste 160).
2. Traducere fidelă, în engleză britanică (*fibre*, *tumour*): aceleași cifre, aceeași structură HTML, aceleași nuanțe („poate”, „aproximativ”, „nu se știe”). Nimic adăugat, nimic întărit. Titlurile studiilor rămân în original; la sursele în română se scrie „in Romanian”.
3. `"ro"`: amprenta textului românesc, pe care o dă `validate.py` în mesajul de eroare. Când schimbi articolul românesc, actualizezi și engleza, apoi amprenta.
4. `python3 tools/coperte.py --en` (cu serverul pornit) face coperta englezească; adaugă în commit și `*-en.jpg`, `*-card-en.webp`.

`validate.py` compară cifrele, structura și numărul surselor. Sensul îl verifici tu, frază cu frază.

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
