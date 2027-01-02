# Social posts (Facebook + Instagram)

**Cum trebuie să arate o postare: [standardul editorial](../../docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md).** Aici rămân numai regulile lui Alex despre imagini și soluții, care îl completează.

**De pe 28 decembrie 2026, postările și imaginile lor le face Muse, după brieful scris de Claude: [BRIEF.md](BRIEF.md).** `ilustratii.py` rămâne pentru imaginile vechi și pentru cele cerute anume de Alex. Regulile de mai jos despre imagini și soluții sunt valabile oricine face postarea; la Instagram, Muse poate face și carusel, cu câte o idee pe pagină.

- `ilustratii.py`: imaginile postărilor, 1080×1080, scene desenate în SVG (needs Playwright + Chromium). `python3 ilustratii.py dosar_iesire 28`.
- `bold.py "text"`: Unicode bold for the post title.
- `examples/`: texte publicate înainte de standard. Nu sunt modele pentru postările noi.

## Imaginile (Alex, 23 decembrie 2026)

Fiecare imagine e o **scenă desenată, caldă și umană**, cu puțin text. Înlocuiește modelul vechi cu trei casete de cifre (`post-template.html`, scos).

- În imagine intră doar: titlul scurt (cel mult două rânduri), **o singură idee** pe un rând, eticheta „Episodul X din 15” la serii și logo-ul. Restul detaliilor rămân în text.
- Cel mult o cifră statistică, numai dacă e esențială. Fără casete, tabele, liste, surse sau bandă cu episodul următor.
- Scena arată oameni, animale sau obiecte din poveste, cu personaje prietenoase, în stilul celor din `ilustratii.py`. Personajele sunt simbolice: fără portrete ale unor persoane reale, fără personaje sau mărci cunoscute.
- Tonul se potrivește cu subiectul: umor doar unde are rost (newsletterul), niciodată pe seama bolii. Fără sânge, răni, corpuri suferinde sau scene care sperie. Verifică și ce se poate înțelege greșit (de exemplu, un robot care ține o inimă la o operație).
- Imaginea și textul se judecă împreună (punctul 11 din checklistul standardului). Ideea din imagine trece prin același audit ca textul și nu promite mai mult decât el.
- Textul alternativ descrie scena și redă textul din imagine.
- Privește fiecare PNG înainte de livrare: logo-ul nu acoperă personajele, textul nu iese din cadru.

## Politica soluțiilor (Alex, 22 decembrie 2026)

Fiecare postare (și articolul ei de pe site) vine cu o perspectivă **modernă, diferită, pragmatică și testată** asupra soluțiilor:

- **Testată**: soluțiile au la bază studii randomizate, meta-analize (Cochrane) sau ghiduri, cu cifre absolute („14 din 100 față de 6 din 100”) și link la pagina exactă.
- **Modernă și diferită**: ce aduc datele recente și ce nu știe publicul larg (de exemplu, citizina pentru renunțarea la fumat, oprirea bruscă în locul reducerii treptate), nu sfaturile generale pe care toată lumea le-a auzit deja.
- **Pragmatică**: ce poate face cititorul în România, concret (unde găsește, cât costă, cât durează, cui se adresează, pentru cine nu e potrivit). „Vorbește cu medicul” poate apărea, dar nu ca singura soluție.
- Secțiunea are subtitlul „✅ Ce funcționează” (în articol: „Ce funcționează”). În seriile despre tratamente, rolul ei îl are partea despre ce înseamnă tratamentul pentru pacient astăzi.
- Limitele și riscurile soluțiilor merg în „⚖️ Spus corect”. Orice soluție trece prin auditul din AUDIT-ECHIPA.md. Soluțiile care țin de o poziție a asociației (de exemplu, țigara electronică) se publică doar cu acordul lui Alex.

## Îndemnul de final (Alex, 22 decembrie 2026)

Pagina va posta și informații de sănătate care nu țin strict de cancer. Când o postare are îndemn la urmărire (nu la fiecare: un singur îndemn principal, vezi standardul), linia e generică și prietenoasă, fără cuvântul „cancer”:
`💙 Urmărește-ne pentru sfaturi de sănătate pe înțelesul tuturor.`
(Textele vechi din examples/ au încă „…informații corecte despre cancer”: nu le copia.)
