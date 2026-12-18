#!/usr/bin/env bash
# Gera o instalador do Windows: desktop/inst/Reiatsu Atelie Setup X.Y.Z.exe
# Precisa de: python3, node 20+, makensis (pacote nsis)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$ROOT/app/build.py"
cd "$ROOT/desktop"
VER=$(node -p "require('./package.json').version")
cp "$ROOT/dist-html/Reiatsu Atelie.html" index.html
[ -d node_modules ] || npm ci
rm -rf dist inst && mkdir inst
npx @electron/packager . "Reiatsu Atelie" --platform=win32 --arch=x64 --asar --out=dist --overwrite \
  --ignore="^/dist" --ignore="^/inst" --ignore="seticon.mjs" --ignore="installer.nsi"
node seticon.mjs
mv "dist/Reiatsu Atelie-win32-x64" "dist/Reiatsu Atelie"
makensis -V2 -DVERSION="$VER" installer.nsi
ls -la inst
