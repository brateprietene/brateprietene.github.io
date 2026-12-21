# Biblioteci externe folosite de site

Toate sunt copiate în repo (nu se încarcă de pe CDN-uri), în afară de Sveltia CMS din /admin,
care se încarcă de pe unpkg cu verificare de integritate (SRI). Fișierele au fost comparate
pe 21 decembrie 2026 cu pachetele oficiale de pe npm: sumele SHA-256 sunt identice.

| Fișier | Bibliotecă | Versiune | Sursă oficială | Licență | SHA-256 |
|---|---|---|---|---|---|
| `assets/marked.umd.js` | marked (markdown → HTML) | 18.2.1 | npm `marked`, `lib/marked.umd.js` | MIT | `bb95d4c15f1289f78486eaacebf3bb18688475ed58a040ef762ed49337090542` |
| `assets/pdf-lib.min.js` | pdf-lib (contractul de sponsorizare în PDF) | 1.17.1 | npm `pdf-lib`, `dist/pdf-lib.min.js` | MIT | `0f9a5cad07941f0826586c94e089d89b918c46e5c17cf2d5a3c6f666e3bc694f` |
| `assets/fontkit.umd.min.js` | @pdf-lib/fontkit (diacritice în PDF) | 1.1.1 | npm `@pdf-lib/fontkit`, `dist/fontkit.umd.min.js` | MIT | `d8df561b9fba98e24f2e5130e40948809281bbbc55a20c412359f1a0a5eb35a6` |
| `tools/vendor/axe.min.js` | axe-core (doar testele de accesibilitate; nu se publică) | 4.14.1 | npm `axe-core`, `axe.min.js` | MPL-2.0 | `29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c` |
| `admin/index.html` (unpkg) | Sveltia CMS | 0.270.0 | `https://unpkg.com/@sveltia/cms@0.270.0/dist/sveltia-cms.js`, cu `integrity` | MIT | SRI sha384 în `admin/index.html` |
| `assets/LiberationSerif-*.ttf` | fontul Liberation Serif (PDF) | — | Liberation Fonts | SIL OFL 1.1 | — |

## Curățarea HTML-ului din markdown

`assets/marked-sigur.js` (scris pentru site, nu e bibliotecă externă) se încarcă imediat după
`marked.umd.js` și curăță tot ce produce marked: rămân doar etichetele și atributele de care are
nevoie conținutul (text, liste, tabele, imagini, figuri); se scot script, iframe, formulare, stiluri,
atributele `on…=` și linkurile `javascript:`/`data:`. Testul e2e (secțiunea „markdown curățat”)
verifică asta. Dacă adaugi în /admin HTML cu alte etichete sau atribute și nu apar, lista e la
începutul fișierului.

## Actualizări disponibile (verificat 21 decembrie 2026)

- marked: 18.4.2 (folosim 18.2.1). Actualizare minoră; nu e urgentă.
- pdf-lib 1.17.1 și @pdf-lib/fontkit 1.1.1 sunt ultimele versiuni publicate.
- Sveltia CMS: pe npm ultima versiune este 5.15.1 (folosim 0.270.0). Salt mare de versiune:
  de testat separat în /admin înainte de actualizare (configurația se poate schimba).

## Cum actualizezi o bibliotecă

1. `npm pack <pachet>@<versiune>` și copiază fișierul din pachet peste cel din tabel.
2. Actualizează versiunea și SHA-256 aici (`sha256sum <fișier>`).
3. Rulează `python3 tools/csp.py`, `python3 tools/validate.py` și testele e2e.
4. Pentru Sveltia: schimbă versiunea în `admin/index.html` și recalculează `integrity`
   (`curl -s <url> | openssl dgst -sha384 -binary | openssl base64 -A`).
