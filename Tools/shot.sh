#!/bin/sh
# Pakai: Tools/shot.sh nama   -> Screenshots/Polish/nama.png (Game View, Unity harus Play Mode)
# Tool capture Unity hanya boleh menyimpan di bawah Assets/, jadi file dipindah lalu folder sementara dilepas.
set -e
cd "$(dirname "$0")/.."
unity cmd capture_game_view --project-path . --save_path "Assets/_shot_tmp/$1.png" > /dev/null
mkdir -p Screenshots/Polish
mv "Assets/_shot_tmp/$1.png" "Screenshots/Polish/$1.png"
rm -f "Assets/_shot_tmp/$1.png.meta"
rmdir Assets/_shot_tmp
rm -f Assets/_shot_tmp.meta
echo "Screenshots/Polish/$1.png"
