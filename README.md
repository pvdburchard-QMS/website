# QMS-Website

Quelltext der Website des QMS – Verband für Lösungsanbieter Ambulante Versorgung
(www.qms-standards.de). Veröffentlicht wird über den Ablauf **„Live-Website per FTP veröffentlichen“**
(Reiter **Actions** → Ablauf wählen → **Run workflow**). Er baut die Seite und lädt
sie per verschlüsseltem FTP auf den Webserver. Zugangsdaten liegen als Secrets im Repo.

## Aufbau

| Ordner / Datei            | Inhalt |
|---------------------------|--------|
| `data/mitglieder.yml`     | **Alle Mitglieder** (Unternehmen/Organisationen mit Logo, Einzelpersonen) |
| `data/news.yml`           | **QMS-News** – die obersten drei erscheinen auf der Startseite |
| `site/`                   | Die Seiten (HTML/CSS, ursprünglich mit Nicepage erstellt) |
| `site/images/`            | Bilder und Logos |
| `site/files/`             | PDFs (Satzung, Agenden, Stellungnahmen, Newsletter …) |
| `site/GDT/`               | GDT-Starterpaket zum Download |
| `scripts/build.py`        | Baut aus `site/` + `data/` die fertige Website nach `_site/` |
| `.github/workflows/`      | Automatisches Bauen und Veröffentlichen |

Die Logo-Galerie auf **Netzwerk**, die **Mitgliederliste** und die
News-Kacheln auf der **Startseite** werden beim Bauen aus `data/` erzeugt.
Diese Bereiche deshalb **nicht** im HTML unter `site/` ändern – dort
überschriebene Inhalte gehen beim nächsten Bauen verloren.

## Häufige Aufgaben

### Neues Mitglied (Unternehmen/Organisation)
1. Logo nach `site/images/` legen (PNG, JPG, SVG oder WebP; möglichst
   querformatig mit wenig Rand, ca. 400–800 px breit).
2. In `data/mitglieder.yml` unter `unternehmen:` ergänzen:
   ```yaml
   - name: Beispiel GmbH
     website: https://www.beispiel.de
     logo: Logo-Beispiel.png
   ```
   Mit `website` wird das Logo auf beiden Seiten klickbar (öffnet in neuem Tab).
   Die Reihenfolge ist egal, die Website sortiert alphabetisch und verteilt
   die Logos automatisch auf die Karussell-Folien („Mitglieder A bis D“ …).

### Neue Einzelperson
In `data/mitglieder.yml` unter `personen:` ergänzen:
```yaml
- name: Nachname, Vorname
  zusatz: Ehrenmitglied   # optional
```

### Mitglied ausgetreten
Eintrag in `data/mitglieder.yml` löschen. Die Logo-Datei kann liegen bleiben.

### Neue QMS-News
1. Quadratisches Bild (ca. 400 × 400 px) nach `site/images/`, ggf. PDF nach `site/files/`.
2. In `data/news.yml` **ganz oben** unter `news:` einfügen (Vorlage steht in der Datei).

### Prüfen vor dem Hochladen (optional)
```bash
pip install beautifulsoup4 pyyaml pillow
python3 scripts/build.py      # meldet z. B. fehlende Logo-Dateien
```
Fehlt ein Bild, bricht der Bau mit einer Meldung ab und die bisherige Website
bleibt unverändert online.

## Hinweise
- Keine Zugangsdaten oder Passwörter in Dateien dieses Repos legen, nur in die
  GitHub-Secrets.
- Die `.htaccess` (Weiterleitungen, 404-Seite, Caching) liegt nur auf dem Server
  und wird vom Veröffentlichen nicht verändert.
- Das Mitglieder-Intranet (`login-intranet.qms-standards.de`) ist ein eigener
  Dienst und nicht Teil dieses Repos.
