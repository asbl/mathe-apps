#!/usr/bin/env python3
"""Werkzeug der App-Sammlung: bauen, testen und mit dem Original abgleichen. Nur Python-Standardbibliothek.

    python3 tools/sammlung.py bauen  [--engine sek] [app …] [--scorm]   Apps der Engine bauen (ohne App: alle, mit Übersicht)
    python3 tools/sammlung.py links  [--engine sek]                     core/ und dist/ je Bereich auf die Engine zeigen lassen
    python3 tools/sammlung.py test   [--engine sek] [app] [--e2e] [--webkit] [--shots]
                                                                        bauen, Aufgabentests, Metadaten, Netzprüfung, Browser-Tests
    python3 tools/sammlung.py original [--bis <commit>] [--pruefen]     Änderungen an Apps und App-Tests aus dem Original übernehmen

Welche Bereiche mit welcher Engine gebaut werden, wohin die Ausgabe geht und woher das Original kommt, steht in
sammlung.json. Standard-Engine ist die erste in „engines“ mit eigener Adresse („web“), sonst die erste überhaupt.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "sammlung.json").read_text(encoding="utf-8"))


def fail(msg: str) -> None:
    raise SystemExit("FEHLER: " + msg)


def run(cmd, cwd=ROOT, check=True, capture=False, env=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, text=True, capture_output=capture, env=dict(os.environ, **(env or {})))
    if check and r.returncode:
        fail(f"{' '.join(map(str, cmd))} (Rückgabe {r.returncode})" + (("\n" + r.stdout + r.stderr) if capture else ""))
    return r


def default_engine() -> str:
    engines = CFG["engines"]
    return next((n for n, e in engines.items() if e.get("web")), next(iter(engines)))


def engine(name: str) -> dict:
    if name not in CFG["engines"]:
        fail(f"Engine {name!r} unbekannt (sammlung.json: {', '.join(CFG['engines'])})")
    e = dict(CFG["engines"][name])
    e["name"], e["pfad"], e["dist"] = name, ROOT / e["pfad"], ROOT / e["dist"]
    if not (e["pfad"] / "build.py").exists():
        fail(f"{e['pfad']} fehlt – git submodule update --init")
    return e


def bereiche(eng: str) -> list[str]:
    """Bereiche, die mit dieser Engine gebaut werden."""
    return [b for b, cfg in CFG["bereiche"].items() if eng in cfg.get("engines", [])]


def app_bereich(app: str) -> str:
    for b in CFG["bereiche"]:
        if (ROOT / b / "apps" / app / "manifest.json").exists():
            return b
    fail(f"App {app!r} gibt es in keinem Bereich")


def take(argv: list[str], key: str, default=None):
    if key in argv:
        i = argv.index(key)
        if i + 1 >= len(argv):
            fail(f"{key} braucht einen Wert")
        val = argv[i + 1]
        del argv[i:i + 2]
        return val
    return default


# ---------------------------------------------------------------------------------------------------- bauen
def links(eng: dict) -> None:
    """Je Bereich core/ und assets/ → Engine, dist/ → Ausgabe der Engine (relativ, für Aufgaben- und Browser-Tests,
    die wie im Original ../../core, ../../assets und ../dist erwarten)."""
    eng["dist"].mkdir(parents=True, exist_ok=True)
    for b in bereiche(eng["name"]):
        for name, target in (("core", eng["pfad"] / "core"), ("assets", eng["pfad"] / "assets"), ("dist", eng["dist"])):
            link = ROOT / b / name
            if link.is_symlink() or link.exists():
                if not link.is_symlink():
                    fail(f"{link} ist ein echter Ordner, keine Verknüpfung – bitte entfernen")
                link.unlink()
            link.symlink_to(os.path.relpath(target, link.parent), target_is_directory=True)


def vorschau(eng: dict) -> None:
    """Vorschaubilder der Apps (<bereich>/vorschau/<datei>.jpg, erzeugt mit node tests/vorschau.js der Engine) nach
    <dist>/vorschau/ – die Übersichtsseite zeigt sie auf den Kacheln."""
    out = eng["dist"] / "vorschau"
    out.mkdir(parents=True, exist_ok=True)
    for b in bereiche(eng["name"]):
        for f in sorted((ROOT / b / "vorschau").glob("*.jpg")):
            (out / f.name).write_bytes(f.read_bytes())


def bauen(eng: dict, apps: list[str], scorm: bool) -> None:
    vorschau(eng)
    cmd = [sys.executable, eng["pfad"] / "build.py"]
    for b in bereiche(eng["name"]):
        cmd += ["--apps", ROOT / b / "apps"]
    cmd += ["--dist", eng["dist"]] + (["--web", eng["web"]] if eng.get("web") else [])
    cmd += apps or ["--all"]
    if scorm:
        cmd.append("--scorm")
    run(cmd)
    links(eng)


# ---------------------------------------------------------------------------------------------------- testen
def test(eng: dict, app: str | None, e2e: bool, flags: list[str]) -> None:
    for b in ([app_bereich(app)] if app else bereiche(eng["name"])):
        if eng["name"] not in CFG["bereiche"][b]["engines"]:
            fail(f"{app} ({b}) wird nicht mit der Engine {eng['name']} gebaut")
    bauen(eng, [app] if app else [], scorm=True)
    names = [app] if app else sorted(p.parent.name for b in bereiche(eng["name"]) for p in (ROOT / b / "apps").glob("*/manifest.json"))
    print(f"Aufgabentests ({eng['name']}): {len(names)} Apps")
    for n in names:
        t = ROOT / app_bereich(n) / "apps" / n / "tasks.test.js"
        if t.exists():
            r = run(["node", t], check=False, capture=True)
            last = (r.stdout.strip().splitlines() or [""])[-1]
            if r.returncode:
                fail(f"{n}: Aufgabentest\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
            print("  " + last)
    for t in sorted((ROOT / "metadaten").glob("*.test.js")):
        run(["node", t])
    cmd = [sys.executable, eng["pfad"] / "tests" / "check_dist.py", "--dist", eng["dist"]]
    run(cmd + (["--web", eng["web"]] if eng.get("web") else []))
    if app or e2e:
        failed = []
        for n in names:
            t = ROOT / app_bereich(n) / "tests" / f"e2e_{n}.js"
            if not t.exists():
                print(f"  (kein Browser-Test für {n})")
                continue
            r = run(["node", t] + flags, check=False, capture=not app)
            if r.returncode and n in CFG.get("bekannt", {}) and os.environ.get("CI"):
                print(f"  ! {n}: bekannter Fehler in der CI – {CFG['bekannt'][n]}")
                print("\n".join(l for l in (r.stdout or "").splitlines() if "✘" in l))
            elif r.returncode:
                failed.append(n)
                if not app:
                    print(f"  ✘ {n}\n{(r.stdout + r.stderr)[-2500:]}")
            elif not app:
                print("  " + ((r.stdout.strip().splitlines() or [""])[-1]))
        if failed:
            fail(f"Browser-Tests fehlgeschlagen ({eng['name']}): {', '.join(failed)}")
    print(f"Sammlung mit Engine {eng['name']}: alle Tests bestanden.")


# ---------------------------------------------------------------------------------------------------- Original
def original(bis: str | None, pruefen: bool) -> int:
    """Änderungen des Originals an apps/ und den App-Tests (tests/e2e_<app>.js) seit dem letzten Abgleich als
    Dreiwege-Patch in den Bereich übernehmen. Eigene Änderungen an diesen Dateien bleiben erhalten; nur wo beide
    dieselbe Stelle geändert haben, entstehen Konfliktmarken. Der Stand steht in <bereich>/ORIGINAL."""
    o = CFG["original"]
    stand = ROOT / o["bereich"] / "ORIGINAL"
    alt = stand.read_text().strip()
    run(["git", "fetch", "-q", o["repo"], o["zweig"]])
    neu = bis or run(["git", "rev-parse", "FETCH_HEAD"], capture=True).stdout.strip()
    if neu == alt:
        print(f"Original unverändert ({alt[:7]}).")
        return 0
    apps = set()
    for rev in (alt, neu):
        out = run(["git", "ls-tree", "--name-only", rev, "apps/"], capture=True).stdout.split()
        apps |= {p.split("/", 1)[1] for p in out}
    ohne = set(o.get("ohne", []))
    specs = [f"apps/{a}" for a in sorted(apps) if f"apps/{a}" not in ohne] + [f"tests/e2e_{a}.js" for a in sorted(apps) if f"apps/{a}" not in ohne]
    specs += o.get("dazu", [])                          # Test-Helfer der Apps, z. B. tests/lib/
    vorschau_specs = [f"dist/vorschau/{a}.jpg" for a in sorted(apps) if f"apps/{a}" not in ohne]   # → <bereich>/vorschau/
    log = run(["git", "log", "--oneline", f"{alt}..{neu}", "--"] + specs + [f"dist/vorschau/{a}.jpg" for a in sorted(apps)], capture=True).stdout.strip()
    if not log:
        print(f"Original {alt[:7]} → {neu[:7]}: keine Änderung an Apps oder App-Tests.")
        if not pruefen:
            stand.write_text(neu + "\n")
            run(["git", "add", stand])
        return 0
    print(f"Original {alt[:7]} → {neu[:7]}, Commits mit App-Änderungen:\n{log}")
    if pruefen:
        return 0
    diff = run(["git", "diff", "--binary", "--no-renames", f"--src-prefix=a/{o['bereich']}/", f"--dst-prefix=b/{o['bereich']}/",
                alt, neu, "--"] + specs, capture=True).stdout
    diff += run(["git", "diff", "--binary", "--no-renames", "--relative=dist/", f"--src-prefix=a/{o['bereich']}/",
                 f"--dst-prefix=b/{o['bereich']}/", alt, neu, "--"] + vorschau_specs, capture=True).stdout
    r = subprocess.run(["git", "apply", "--3way", "--index", "-"], cwd=ROOT, input=diff, text=True, capture_output=True)
    print(r.stdout + r.stderr)
    stand.write_text(neu + "\n")
    run(["git", "add", stand])
    if r.returncode:
        print("Konflikte – Konfliktmarken in den genannten Dateien auflösen, dann committen.")
        return 2
    print("Übernommen. Prüfen mit: python3 tools/sammlung.py test --engine grundschule --e2e")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("bauen", "links", "test", "original"):
        print(__doc__)
        return 1
    cmd, argv = argv[0], argv[1:]
    if cmd == "original":
        return original(take(argv, "--bis"), "--pruefen" in argv)
    eng = engine(take(argv, "--engine", default_engine()))
    if cmd == "links":
        links(eng)
    elif cmd == "bauen":
        bauen(eng, [a for a in argv if not a.startswith("--")], "--scorm" in argv)
    else:
        apps = [a for a in argv if not a.startswith("--")]
        test(eng, apps[0] if apps else None, "--e2e" in argv, [a for a in argv if a in ("--webkit", "--shots")])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
