#!/bin/sh
# Rebuild the trainer app (site/app) from the packs and engine3. The full pipeline in rebuild.sh needs
# files that are not in this repo (src/, events/); this builds from the finished packs instead and was
# checked to reproduce the deployed files byte for byte before any change.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(dirname "$HERE")"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
cp -r "$HERE/engine3" "$HERE/build_open.py" "$HERE/apex-merged.json" "$HERE/quanta-physics.json" "$W/"
mkdir -p "$W/src" "$W/vendor"; cp -r "$REPO/site/app/katex" "$W/vendor/katex"
echo '{"sites":{"Axiom":{"pri":"#BC4749","tint":"#F7E9D7","gold":"#E9B44C","acc":"#0F4C5C"}}}' > "$W/src/brand.json"
( cd "$W" && HUBNAME=Axiom APPNAME=Axiom python3 build_open.py out apex=apex-merged.json quanta=quanta-physics.json )
for d in apex quanta; do
  rm -f "$REPO"/site/app/$d/app.*.js "$REPO"/site/app/$d/app.*.css
  cp "$W"/out/$d/app.* "$W/out/$d/index.html" "$W/out/$d/icon.svg" "$REPO/site/app/$d/"
done
cp "$W/out/sw.js" "$REPO/site/app/sw.js"
echo "app rebuilt: $(ls "$REPO"/site/app/apex/app.*.js)"
