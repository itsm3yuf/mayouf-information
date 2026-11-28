#!/bin/sh
# Build the published files from the sources. Usage: ./build.sh 1.0.0
set -e
cd "$(dirname "$0")"
V="${1:?version}"
# Arabic: the nine base chapter files, then every later batch in number order
{ echo "// Built by build.sh from data/ar-*.js. Do not edit."; echo "const AR = {};"; cat data/ar-ships.js data/ar-tugs.js data/ar-signals.js data/ar-buoys.js data/ar-equipment.js data/ar-distress.js data/ar-evacuation.js data/ar-fire.js data/ar-duties.js $(ls data/ar-z*.js | sort -V); } > data/ar.js
# English: every batch in number order
{ echo "// Built by build.sh from data/en1.js, en2.js ... Do not edit."; cat $(ls data/en[0-9]*.js | sort -V); } > data/en.js
sed "s/__VERSION__/$V/" src.html > index.html
printf '{"v":"%s"}\n' "$V" > version.json
sed -i "s/^const CACHE = .*/const CACHE = \"mayouf-$V\";/" sw.js
node check.js
