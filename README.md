# brateprietene.github.io

Site-ul Asociației Brațe Prietene (brateprietene.ro).

Orice modificare a site-ului, a articolelor sau a datelor de transparență trece înainte de publicare prin filtrul din [tools/AUDIT-ECHIPA.md](tools/AUDIT-ECHIPA.md): contabil, jurist, medic.

Newsletterul lunar (Brevo): pașii sunt în [tools/NEWSLETTER.md](tools/NEWSLETTER.md), iar HTML-ul se construiește cu `python3 tools/newsletter.py AAAA-LL`.

Versiunile în engleză, germană și chineză (/en/, /de/, /zh/) se generează la publicare din paginile în română, cu `tools/limbi.py`; local: `python3 tools/server.py 8767 &` apoi `python3 tools/limbi.py`.

Înscrierea în Registrul entităților/unităților de cult (ANAF) se verifică automat în fiecare luni (`.github/workflows/anaf.yml`, `tools/anaf.py`); data ultimei verificări apare în subsolul fiecărei pagini. Dacă asociația nu mai apare în registru, rularea eșuează și GitHub trimite email.
