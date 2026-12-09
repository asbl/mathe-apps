#!/bin/bash
# Baut das Paket und führt die Tests aus:  ./test.sh [app] [--e2e] [--webkit] [--shots]
#   ohne App: alle Apps bauen, alle Aufgaben- und Paket-Tests; mit --e2e zusätzlich alle Browser-Tests der Paket-Apps
#   mit App (z. B. c8_punktefeld): nur diese App bauen und testen (Browser-Test immer)
# Browser-Tests brauchen PW_PATH (playwright-Modul) und ggf. CHROME_PATH, z. B. aus tests/env.local.sh.
cd "$(dirname "$0")" || exit 1
app=; e2e=; flags=()
for a in "$@"; do case "$a" in --e2e) e2e=1;; --*) flags+=("$a");; *) app="$a";; esac; done
[ -f tests/env.local.sh ] && . tests/env.local.sh
export PW_PATH=${PW_PATH:-playwright}
[ -f engine/build.py ] || git submodule update --init
set -e
if [ -n "$app" ]; then python3 engine/build.py --paket . "$app" --scorm; else python3 engine/build.py --paket . --all --scorm >/dev/null; echo "Build: alle Apps"; fi
node engine/tests/core.test.js | tail -1
node tests/report.test.js | tail -1
node tests/foerderkurs.test.js | tail -1
for t in apps/${app:-*}/tasks.test.js; do node "$t" | tail -1; done
python3 engine/tests/check_dist.py --paket . | tail -1
if [ -n "$app" ]; then node "tests/e2e_$app.js" "${flags[@]}";
elif [ -n "$e2e" ]; then for t in tests/e2e_*.js; do node "$t" "${flags[@]}" | tail -1; done; fi
