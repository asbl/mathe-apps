/* Katalogtest: data/foerderkurs-zuordnung.json (Foerderkurs-Kompetenzen → Apps/Modi). node tests/foerderkurs.test.js */
'use strict';
const assert = require('assert');
const fs = require('fs');
const path = require('path');
let n = 0;
const test = (name, fn) => { fn(); n++; console.log('  ✔ ' + name); };
const ROOT = path.join(__dirname, '..');
const katalog = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'foerderkurs-zuordnung.json'), 'utf8'));
const ENGINE = process.env.LA_ENGINE || path.join(ROOT, 'engine');
// Apps aus dem Paket (apps/) oder aus dem Kern (engine/apps/)
const manifest = id => {
  const f = [path.join(ROOT, 'apps', id, 'manifest.json'), path.join(ENGINE, 'apps', id, 'manifest.json')].find(fs.existsSync);
  assert.ok(f, 'App ' + id + ' gibt es weder in apps/ noch in engine/apps/');
  return JSON.parse(fs.readFileSync(f, 'utf8'));
};

const KOMPETENZEN = ['addition', 'subtraktion', 'multiplikation', 'division',
  'operationsverstaendnis', 'ueberschlag', 'zahlenverstaendnis'];

test('alle sieben Foerderkurs-Kompetenzen sind zugeordnet', () => {
  assert.deepStrictEqual(katalog.kompetenzen.map(k => k.id).sort(), [...KOMPETENZEN].sort());
});

test('jede Kompetenz nennt Stufen im Muster stufe-<n>', () => {
  for (const k of katalog.kompetenzen) {
    assert.ok(k.stufen.length, k.id + ' ohne Stufen');
    for (const s of k.stufen) assert.match(s, /^stufe-[0-9][0-9a-z]*$/, k.id + ': ' + s);
  }
});

test('jede App existiert; Ausbau-Marker ist ein Wahrheitswert', () => {
  // Früher stand „Klasse 5“ zusätzlich in den Manifesten der Grundschul-Apps. Die liegen jetzt unverändert im
  // Kern (engine/); welche Apps in Klasse 5 einsatzbereit sind, sagt allein diese Zuordnung (klassen_ausbau = Lücke).
  for (const k of katalog.kompetenzen) {
    for (const ref of k.apps) {
      manifest(ref.app);
      if ('klassen_ausbau' in ref) assert.strictEqual(typeof ref.klassen_ausbau, 'boolean', `${k.id}: ${ref.app}`);
    }
  }
});

test('jeder Modus existiert im Manifest', () => {
  for (const k of katalog.kompetenzen) {
    for (const ref of k.apps) {
      const ids = manifest(ref.app).modes.map(m => m.id);
      assert.ok(ref.modi.length, `${k.id}: ${ref.app} ohne Modi`);
      for (const modus of ref.modi) assert.ok(ids.includes(modus), `${k.id}: ${ref.app}/${modus} fehlt (${ids})`);
    }
  }
});

console.log(`\n${n} Tests bestanden (Foerderkurs-Zuordnung).`);
