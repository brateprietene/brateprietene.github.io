# brateprietene.ro: instrucțiuni pentru Codex și alți agenți

Regulile proiectului sunt în [CLAUDE.md](CLAUDE.md), iar rolurile și aprobările în [AI-OPERATING-MODEL.md](AI-OPERATING-MODEL.md). Citește-le pe amândouă înainte de lucru. Aici nu se copiază reguli, ca să nu rămână două versiuni diferite.

- Rolul Codex: reviewer independent, doar în citire ([tools/REVIEW-CODEX.md](tools/REVIEW-CODEX.md)). Nu modifică fișiere, nu face merge, nu publică și nu pornește `tools/review_codex.py` din interiorul unui review.
- Repository-ul e public: fără parole, tokenuri, extrase de cont, date personale sau nume de donatori.
- Dacă scrii, verifici sau programezi o postare pentru Facebook ori Instagram, citește întâi [standardul editorial](docs/SOCIAL-MEDIA-EDITORIAL-STANDARD.md) și [tools/social/BRIEF.md](tools/social/BRIEF.md). Publicarea cere aprobarea explicită a lui Alex.
- Răspunde în română, scurt, și spune ce ai verificat și ce nu.

## Code Review Rules

### Afirmații și cifre (P1)
O afirmație medicală, juridică sau fiscală nouă ori schimbată trebuie să aibă sursa exactă și să spună ce spune sursa: fără generalizări, promisiuni de vindecare sau terapii experimentale prezentate ca tratament. Sumele vin numai din `content/transparenta.json`. Dacă sursa lipsește sau nu susține textul, raportează P1.

### Bani, identitate, date personale (P1)
Raportează P1 orice schimbare de link Stripe, IBAN, date legale, clauză de contract sau nume `data-track` pe care descrierea PR-ului nu o cere, și orice nume de donator sau beneficiar, dată medicală personală, parolă ori token. Excepție: povestea publică a lui Alex, așa cum e deja pe site.

### Traduceri și poarta de publicare (P1)
Un text românesc schimbat fără versiunea lui engleză și, unde există, germană, ori o traducere cu alt înțeles, e P1. La fel orice schimbare din `tools/poarta.py`, `tools/publica.py`, `tools/risc.py` sau `.github/` care permite publicarea fără teste, review Codex sau aprobare. Excepție: cele două scutiri de review hotărâte de Alex pe 28 decembrie 2026, descrise în `tools/REVIEW-CODEX.md` (doar ghiduri `.md`; doar data verificării ANAF). Raportează P1 dacă o schimbare le lărgește sau dacă prin ele poate trece altceva.
