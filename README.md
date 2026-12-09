# Mathe-Lernapps – Paket Sekundarstufe

Eigene Lernapps (Klasse 4 bis 10) und die Anbindung an [material.it-teaching.de](https://material.it-teaching.de) als
**App-Paket** für die [Mathe-Lernapps von Bingenberger](https://github.com/Bingenberger/mathe_lernapps).
Die Logik (Kern, Komponenten, Build, Übersichtsseite, Kursbaukasten, SCORM, LearningView) bleibt im Original-Repository.
Dieses Repository bringt nur Apps, Metadaten und Erweiterungen mit und baut gegen eine feste Version davon.

```
engine/          Submodule: asbl/mathe_lernapps, Zweig paket-schnittstelle (Original + Paket-Schnittstelle)
paket.json       was dieses Paket beisteuert (siehe engine/README.md, „App-Pakete“)
apps/            eigene Apps: C8–C14
components/      eigene Komponenten (plot: Koordinatensystem für C12)
ext/report.js    Erweiterung: Meldung an den Online-Material-Server, Häkchen, „Nächste Übung“ (docs/report-online-material.md)
texts.json       gemeinsame Kindertexte des Pakets
data/            Zuordnung Förderkurs Klasse 5 → Apps und Übungen
tests/           Browser-Tests der Paket-Apps, Tests für report.js und die Förderkurs-Zuordnung
dist/            Build-Ergebnis (nicht versioniert)
```

| App | Titel | Klassen |
|---|---|---|
| C8 | Punktefeld: Zerlegen und Ergänzen | 4, 5 |
| C9 | Quadratzahlen und Potenzen | 5, 6 |
| C10 | Rechengesetze und Nachbaraufgaben | 4, 5 |
| C11 | Potenzen, Wurzeln und Gleichungen | 9, 10 |
| C12 | Potenzfunktionen | 10 |
| C13 | Kopfübung: Funktionen und Potenzen | 9, 10 |
| C14 | Teiler, Vielfache und Teilbarkeit | 5, 6 |

Die Apps des Originals (A1 bis G3) werden mitgebaut (`"engineApps": true`) und bekommen dabei ebenfalls die Erweiterung
`report.js`. Ohne Schülercode im Link verhalten sich alle Apps genau wie im Original.

## Einrichten, bauen, testen

```bash
git clone --recurse-submodules https://github.com/asbl/mathe-lernapps-sek.git
cd mathe-lernapps-sek
./test.sh                     # alle Apps nach dist/ bauen, Kern-, Paket- und Aufgabentests, Netzprüfung
./test.sh c8_punktefeld       # eine App bauen und testen, mit Browser-Test
./test.sh --e2e               # zusätzlich alle Browser-Tests der Paket-Apps
python3 engine/build.py --paket . --all --scorm   # nur bauen
```

Gebraucht werden Python 3.10 oder neuer und Node.js. Für die Browser-Tests braucht es dazu Playwright (`PW_PATH` = Pfad zum
playwright-Modul, `CHROME_PATH` = Chromium, gern in `tests/env.local.sh`).

## Den Kern aktualisieren

```bash
git -C engine fetch && git -C engine checkout origin/paket-schnittstelle   # oder ein Tag
./test.sh --e2e
git commit -am "engine: auf <stand> angehoben"
```

`engine/` zeigt auf den Fork [asbl/mathe_lernapps](https://github.com/asbl/mathe_lernapps). Dessen Zweig
`paket-schnittstelle` ist das aktuelle Original plus drei Commits: `--paket`, Erweiterungen (`core/ext.js`) und
allgemeine Kernfunktionen (`beispiel=1`, `check.tip`, `leise=1`, Handy-Ansicht). Diese Commits sind als Pull
Request für das Original gedacht. Sobald sie dort übernommen sind, zeigt das Submodule direkt auf das Original.

## Verwendung

- **Materialwerkstatt** (Plugin „uebungen“/„online“) liest `apps/` und `engine/apps/` (Manifeste) und `dist/` (fertige Dateien).
  Den Ordner findet sie über `MATERIAL_LERNAPPS_DIR`, sonst `../mathe-lernapps-sek` neben dem Werkzeugrepo.
- **material.it-teaching.de** bekommt die Dateien aus `dist/` beim Veröffentlichen einer Klasse (`<klasse>/apps/<datei>`).
- **GitHub Pages** (`.github/workflows/ci.yml`): Übersichtsseite und alle Apps unter
  <https://asbl.github.io/mathe-lernapps-sek/>, auch Ziel der Direktlinks und QR-Codes (`web` in `paket.json`).

Mitarbeit (auch durch KI-Agenten): siehe [AGENTS.md](AGENTS.md). Lizenz: CC0 1.0 wie das Original
(Schrift: OFL, siehe `engine/assets/fonts/LIZENZ.txt`).
