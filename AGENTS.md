# Regeln für die Mitarbeit (Menschen und KI-Agenten)

Dieses Repository ist ein **App-Paket**. Die Logik liegt im Submodule `engine/` (Fork von
Bingenberger/mathe_lernapps, Zweig `paket-schnittstelle`). Gelesen werden müssen zuerst `README.md` und in
`engine/README.md` die Abschnitte „So meldet sich eine App beim Kern“, „App-Pakete“ und „Erweiterungen“.

## Was wohin gehört

| Änderung | Ort |
|---|---|
| Neue App, App-Logik, Kindertexte, Handbuchtext einer Paket-App | `apps/<id>_<name>/` hier |
| Komponente, die nur Paket-Apps brauchen | `components/` hier |
| Anbindung an material.it-teaching.de, Häkchen, „Nächste Übung“ | `ext/report.js` hier |
| Zuordnung Förderkurs → Apps | `data/foerderkurs-zuordnung.json` hier |
| Kern, Shell, Build, Komponenten aller Apps, Apps A1–G3 | **nicht hier**: Pull Request gegen `asbl/mathe_lernapps` (Zweig `paket-schnittstelle`), allgemein formuliert, ohne Schul- oder Serverbezug, damit er ins Original passt |

Nie Dateien unter `engine/` im Paket-Commit ändern. Wenn eine Paket-App etwas vom Kern braucht, das es noch nicht
gibt, ist das zuerst eine Engine-Änderung. Erst danach wird das Submodule angehoben.

## Feste Regeln

- **Kennungen sind veröffentlicht.** Ordnername, `id`, `file`, Modus-IDs und Stufen-IDs einer App stehen in
  Arbeitsblättern (Frontmatter `uebungen:` in der Materialwerkstatt), in veröffentlichten Klassenordnern und in den
  Meldungen auf dem Server. Sie werden nie umbenannt oder entfernt. Stattdessen kommen neue hinzu, und Altes wird höchstens im Manifest ausgeblendet.
- **Neue Kennungen** dürfen weder im Paket noch in `engine/apps/` vorkommen. Der Build bricht bei doppelten
  Ordnernamen, Kennungen oder Dateinamen ab. Vor der Wahl im Original nachsehen, welche Nummern dort belegt sind.
- **Kein Netzzugriff** außer in `ext/report.js` (`engine/tests/check_dist.py --paket .` prüft das).
- **Größe**: Ziel 400 KB je App-Datei, Obergrenze 800 KB.
- **Kindertexte**: kurze Sätze, Du-Form, Fachwörter wie im Unterricht, Rückmeldungen sachbezogen
  (`check.tip` für erkannte Fehler). `dist/texte/<app>_kindertexte.txt` ist die Liste zum Gegenlesen.
- **Jede App** hat `manifest.json`, `texts.json`, `app.js`, `tasks.test.js` (Aufgabengenerator über viele Seeds),
  `README.md`, `handbuch.md` (Abschnitte `## Kern`, `## Unterricht`, `## Übung: <modus>` je Modus) und
  `tests/e2e_<app>.js`. Vorlage: eine vorhandene Paket-App, z. B. `apps/c14_teilbarkeit`.
- `dist/` wird nicht committet.

## Vor jedem Commit

```bash
./test.sh                 # Build, Kern-, Paket-, Aufgabentests, Netzprüfung
./test.sh <app>           # für jede geänderte App, mit Browser-Test
```

Die CI (`.github/workflows/ci.yml`) führt dasselbe aus und zusätzlich alle Browser-Tests. Ein PR wird nur mit grüner CI gemergt.

## Arbeitsweise

- Ein Thema je Branch und PR. Commit-Betreff auf Deutsch, z. B. `C14: Primzahlen bis 200` oder `report: Häkchen auch offline`.
- Fachliche Entscheidungen (Stufen, Aufgabenauswahl, Texte für Kinder) im PR-Text kurz begründen. Die Lehrkraft gibt sie frei.
- Wer `ext/report.js` ändert, prüft das Gegenstück im Server-Repository `online-material` (`/api/events`,
  `/api/whoami`, `/api/userstorage`). Das Meldeformat steht in `docs/report-online-material.md`.
