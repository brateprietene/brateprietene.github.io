# Newsletterul lunar Brațe Prietene

De regulă, un email pe lună, la începutul lunii, despre luna care tocmai s-a încheiat (decizia lui Alex, 19 dec 2026). Rar, se poate trimite și un anunț important între ediții, de exemplu o campanie sau un proiect nou, cu aprobarea lui Alex. De aceea niciun text nu promite „un singur email pe lună”: se scrie „de regulă, o dată pe lună” (decizia lui Alex, 2 ian 2027). Ciorna se pregătește pe 2, sau pe 3 când 2 cade luni, miercuri ori vineri (decizia lui Alex, 27 dec 2026). Excepție: prima ediție, pe 3 ianuarie 2027.
Conținut: articolele publicate, noutățile asociației și proiectele, campaniile în curs, situația din raportul de transparență și, în ianuarie–mai, redirecționarea a 3,5% din impozit.

Din 1 ianuarie 2027, donațiile directe sunt în pauză: newsletterul nu cheamă la donații (card, transfer) până nu se reia strângerea de fonduri (tools/STRANGERE-FONDURI.md).

Pe Facebook și Instagram nu se publică raport lunar: raportul lunii apare numai pe pagina Transparență (decizia lui Alex, 29 dec 2026).

Articolele apar cu poza lor, titlul, un singur enunț și linkul „Citește pe site”, niciodată cu tot textul (decizia lui Alex, 23 dec 2026). Primele 8 cu imagine, restul ca linkuri (`CU_POZA` în `tools/newsletter.py`). Pozele vin de pe site (`assets/articole/<slug>.jpg`), deci articolele trebuie să fie deja publicate.

Totul trece prin listele din `tools/AUDIT-ECHIPA.md` (medical, juridic, cifre).

## Calendar
| Zi | Ce se întâmplă |
|---|---|
| tot timpul lunii | Alex trimite noutățile lunii: le scrie în conversație sau ca idee în Buffer, cu textul care începe cu „Newsletter:” |
| 1 | Alex trimite extrasele; actualizarea lunară a raportului de transparență (`content/transparenta.json`, rândul cu data din metodologie) |
| 2 sau 3 | Sarcina programată pregătește ciorna în Brevo și îi trimite lui Alex linkul și rezumatul |
| după aprobare | Alex trimite sau programează campania din Brevo (seara, ora României) |

## Brevo
- Expeditor: „Asociația Brațe Prietene” <contact@brateprietene.ro> (ID 2), răspuns la contact@brateprietene.ro.
- Lista abonaților: ID 2. Ciorna lunară merge doar la această listă.
- Abonare cu dublă confirmare (formularul de pe site); șablonul de confirmare: ID 5; după confirmare: /newsletter-confirmat.
- Planul gratuit: 300 de emailuri pe zi. Dacă lista trece de ~280 de abonați, campania trebuie împărțită sau planul schimbat: spune-i lui Alex.
- Campaniile se creează doar ca ciornă, fără programare. Trimiterea o face Alex din Brevo.

## Pași (ediția despre luna AAAA-LL)
1. `git pull --rebase`. Citește `tools/AUDIT-ECHIPA.md`.
2. **Noutăți.** În Buffer (`list_ideas`, organizația „My organization”), ideile cu textul care începe cu „Newsletter:” din luna respectivă. Scrie-le în `content/newsletter/AAAA-LL.json`:
   `{"intro": "…" (opțional), "noutati": [{"titlu", "text", "link"}], "campanii": [{"titlu", "text", "link"}]}`.
   Doar ce a spus Alex sau ce e publicat pe site; nu inventa noutăți, cifre sau planuri. Articolele din categoria „Noutăți” intră automat.
3. **Transparență.** Verifică că `content/transparenta.json` → `actualizat` e din luna care urmează celei raportate (după actualizarea din extrasele trimise pe 1) și acoperă luna până în ultima zi. Dacă nu e, pregătește ciorna, dar recomandă-i lui Alex să aștepte până se actualizează pagina.
4. `python3 tools/newsletter.py AAAA-LL` → `tools/newsletter/out/newsletter-AAAA-LL.html` (nu se pune pe site). Citește avertizările afișate.
5. **Audit**:
   - cifre: cele patru cifre și data sunt identice cu pagina /transparenta (aceleași etichete); nicio altă sumă;
   - juridic: dezabonarea, CIF-ul, linkul de confidențialitate există; nu apar date ale altor beneficiari; textul despre 3,5% e cel de pe pagina /redirectioneaza-3-5; nicio promisiune de folosire a banilor care nu e în contracte;
   - medical: rezumatele de articole sunt cele verificate deja pe site; nicio afirmație medicală nouă.
6. Verifică HTML-ul cu ghidul Brevo `email-template-check`, apoi creează ciorna (`email_campaign_management_create_email_campaign`): nume „Newsletter AAAA-LL”, subiect „Newsletter Brațe Prietene – <luna> <an>”, previewText afișat de script, sender `{"id": 2}`, replyTo contact@brateprietene.ro, recipients `{"listIds": [2]}`. Fără `scheduledAt`.
7. Mesaj către Alex (în română): linkul ciornei (https://app.brevo.com/marketing-campaign/edit/<id>), ce conține, avertizările, rândurile „Verificat de Claude” și „Revizie de specialist” din AUDIT-ECHIPA.md, și că o poate testa din Brevo (Previzualizare și test) și apoi trimite sau programa.
8. Statistici: cu `email_campaign_management_get_email_campaigns` (status sent, statistics globalStats), adaugă în mesaj deschiderile, clicurile și dezabonările ediției trecute.

## Test pentru dezabonare
Un email trimis cu „Send test” nu e o campanie reală, deci nu dovedește că dezabonarea funcționează. Se verifică printr-o trimitere adevărată către o listă de test:
1. În Brevo, Contacte → Liste → listă nouă „Test intern”, cu una sau două adrese proprii (de exemplu o adresă Gmail cu „+test” înainte de @). Nu adăuga adrese ale abonaților.
2. Campania de test (ciorna „TEST – Newsletter …”) → destinatari: doar „Test intern” → Trimite acum.
3. În email, „Dezabonare” → pagina Brevo de dezabonare → confirmă.
4. În Brevo, contactul apare ca dezabonat (blocklist pentru emailuri de marketing). Pentru o nouă probă, deblochează contactul din fișa lui sau folosește altă adresă „+test”.
