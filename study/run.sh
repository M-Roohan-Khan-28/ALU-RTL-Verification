#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
: "${SKY130A:?Set SKY130A to your installed sky130A directory}"
out="$(realpath -m "${1:?Supply an unused output path relative to study/ or absolute}")"
mkdir "$out"
python3 -B run.py "$out/map"
python3 -B route.py "$out/map" "$out/route"
python3 -B rc.py "$out/extract" "$out/route" "$out/route"
python3 -B tune.py "$out/route" "$out/size"
python3 -B route.py "$out/size" "$out/balanced" tuned
python3 -B rc.py "$out/final" "$out/balanced"
