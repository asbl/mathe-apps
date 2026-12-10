# Neue Apps beitragen

## Wohin?

- **Klasse 1–4**: `grundschule/apps/<kennung>_<name>/`, Browser-Test in `grundschule/tests/e2e_<kennung>_<name>.js`
- **ab Klasse 4/5**: `sek/apps/…`, `sek/tests/…`
- Ein neuer Bereich, z. B. für eine andere Schule oder Schulform, ist ein neuer Eintrag in `sammlung.json` mit eigenem Ordner.

Eine App besteht wie im Original aus `manifest.json`, `texts.json`, `app.js`, optional `app.css` und `data.js`,
dazu `tasks.test.js`, `README.md` und `handbuch.md`. Die Schnittstelle beschreibt das README der Engine
(„So meldet sich eine App beim Kern“). Vorlage: eine vorhandene App desselben Bereichs.

## Kennungen

`id`, Ordnername und `file` müssen in der ganzen Sammlung eindeutig sein, der Build bricht sonst ab.

- Grundschule: Buchstaben a–g wie bisher (Leitideen), fortlaufend.
- Sek: Neue Apps bekommen den Buchstaben **s** und eine fortlaufende Nummer (`s1_…`). C8–C14 sind schon veröffentlicht und behalten ihre Kennung.

Kennungen, Modus- und Stufen-IDs veröffentlichter Apps werden nie umbenannt oder entfernt, denn Arbeitsblätter,
Links und gespeicherte Lernstände verweisen darauf.

## Ablauf

1. Branch anlegen, App schreiben.
2. `./test.sh <app>`, für Grundschul-Apps zusätzlich `./test.sh <app> --engine grundschule`.
3. Pull Request. Die CI baut und testet mit beiden Engines.

Braucht eine App etwas, das der Kern noch nicht kann (neue Komponente, neue Funktion), ist das zuerst ein PR an die
Engine. Allgemeines gehört an die Grundschul-Engine bzw. das Original, Sek-Spezifisches an die Sek-Engine.
