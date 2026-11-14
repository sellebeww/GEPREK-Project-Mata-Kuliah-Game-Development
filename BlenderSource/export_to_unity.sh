#!/bin/sh
# Salin hasil render final (bukan pratinjau/uji) ke folder aset Unity.
# Unity lalu mengimpornya lewat Assets/_Project/Editor/BlenderArtImporter.cs.
set -e
cd "$(dirname "$0")"
DEST=../Assets/_Project/Art/Blender
mkdir -p "$DEST"
for f in renders/*.png; do
  n=$(basename "$f")
  case "$n" in _*|test_*) continue;; esac
  cp "$f" "$DEST/$n"
done
echo "Disalin ke $DEST"
