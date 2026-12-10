> **Legacy:** Dieses Repository ist die alte App-Sammlung (Apps und Engines in einem Repo, nicht mehr weiterentwickelt).
> Neu: Container [asbl/mathe-apps-container](https://github.com/asbl/mathe-apps-container) mit den Apps aus
> [asbl/mathe-apps-apps](https://github.com/asbl/mathe-apps-apps) und den Engines als Submodule.
> Die veröffentlichte Seite (<https://asbl.github.io/mathe-apps/>) läuft bis zum Umzug weiter von hier aus
> (GitHub Pages); Umzug siehe README des Containers.

# mathe-apps – Sammlung von Mathe-Lernapps

Lernapps für Mathematik von Klasse 1 bis 10. Jede App ist am Ende **eine HTML-Datei**, die ohne Internet läuft
(Doppelklick, Lernplattform, SCORM, LearningView). Dieses Repository enthält **nur die Apps** samt Texten, Tests und
Metadaten. Gebaut werden sie mit einer **Engine** (Kern, Build, Übersichtsseite, Kursbaukasten):

| Engine | Repository | wofür |
|---|---|---|
| Grundschul-Engine | [asbl/mathe-apps-grundschul-engine](https://github.com/asbl/mathe-apps-grundschul-engine) | das Original von [Bingenberger/mathe_lernapps](https://github.com/Bingenberger/mathe_lernapps) ohne Apps |
| Sek-Engine | [asbl/mathe-apps-sek-engine](https://github.com/asbl/mathe-apps-sek-engine) | Grundschul-Engine + Erweiterungen (Beispielaufgaben, Fehlertipps, Funktionsgraphen, Anbindung an material.it-teaching.de) |

Beide Engines haben dieselbe App-Schnittstelle. Eine App, die mit der Grundschul-Engine läuft, läuft auch mit der Sek-Engine.
Das prüft die CI bei jedem Push.

```
sammlung.json        Bereiche, Engines, Ausgabe, Abgleich mit dem Original
grundschule/apps/    52 Apps (A1–G3) aus Bingenberger/mathe_lernapps, gebaut mit beiden Engines
grundschule/tests/   Browser-Tests dieser Apps
sek/apps/            Apps ab Klasse 4 (C8–C14), gebaut mit der Sek-Engine
sek/tests/           Browser-Tests dieser Apps
metadaten/           Zuordnungen, z. B. Förderkurs Klasse 5 → Apps und Übungen
engines/             die beiden Engines als Submodule
tools/sammlung.py    bauen, testen, mit dem Original abgleichen
```

## Bauen und testen

```bash
git clone --recurse-submodules https://github.com/asbl/mathe-apps.git
cd mathe-apps
./test.sh                              # mit der Sek-Engine: alle Apps nach dist/, Aufgabentests, Netzprüfung
./test.sh --engine grundschule         # Grundschul-Apps mit der Grundschul-Engine nach build/grundschule/
./test.sh c8_punktefeld                # eine App, mit Browser-Test
./test.sh --e2e                        # alle Browser-Tests
python3 tools/sammlung.py bauen        # nur bauen
```

Gebraucht werden Python 3.10 oder neuer und Node.js. Für die Browser-Tests braucht es dazu Playwright (`PW_PATH`, ggf.
`CHROME_PATH`, gern in `tests/env.local.sh`). `tools/sammlung.py links` legt in jedem Bereich `core/`, `assets/` und
`dist/` als Verknüpfung auf die gewählte Engine an. Die Tests erwarten diese Ordner wie im Original neben `apps/`.

Fertige Dateien: <https://asbl.github.io/mathe-apps/> (Übersicht mit allen Apps, gebaut mit der Sek-Engine).

## Neue Apps beitragen

Neue Apps sind willkommen, auch und gerade vom Autor des Originals. Wie das geht, steht in [CONTRIBUTING.md](CONTRIBUTING.md).
Für KI-Agenten gelten zusätzlich die Regeln in [AGENTS.md](AGENTS.md).

## Verhältnis zum Original

Die Grundschul-Apps stammen aus [Bingenberger/mathe_lernapps](https://github.com/Bingenberger/mathe_lernapps)
(Stand in `grundschule/ORIGINAL`). Ein wöchentlicher Abgleich (`.github/workflows/original.yml`,
`python3 tools/sammlung.py original`) übernimmt Änderungen an diesen Apps als Pull Request. Eigene Änderungen bleiben
dabei erhalten, z. B. Hilfen mit Rechenweg in C4/C6 oder „Klasse 5“ in Grundlagen-Apps. Sobald neue Apps direkt hier
entstehen, entfällt der Abgleich für sie.

## Verwendung

- **Materialwerkstatt** (Plugin „uebungen“) liest die Manifeste aus allen Bereichen und die fertigen Dateien aus `dist/`.
  Den Ordner findet sie über `MATERIAL_LERNAPPS_DIR`, sonst `../mathe-apps` neben dem Werkzeugrepo.
- **material.it-teaching.de** bekommt die Dateien aus `dist/` beim Veröffentlichen einer Klasse.

Lizenz: CC0 1.0 wie das Original (Schrift in den Engines: OFL).
