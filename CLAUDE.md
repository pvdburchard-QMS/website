# Hinweise für Claude

Lies zuerst README.md. Mitglieder und News werden ausschließlich in data/mitglieder.yml und data/news.yml gepflegt, nie direkt in den generierten Bereichen von site/Netzwerk.html, site/Mitgliederliste.html oder site/index.html (#c-news).

Nach jeder Änderung: `python3 scripts/build.py` ausführen und prüfen, dass er ohne FEHLER durchläuft. Dann committen; Veröffentlicht wird über GitHub Actions → "Live-Website per FTP veröffentlichen" (von Hand gestartet).

Dateinamen für Bilder/PDFs: nur Buchstaben, Ziffern, - und _ (keine Leerzeichen/Umlaute), damit Links überall funktionieren.
