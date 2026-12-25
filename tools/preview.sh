#!/usr/bin/env bash
# معاينة صغيرة على هذا الجهاز: bash tools/preview.sh watch 192 33 16
cd "$(dirname "$0")/.."; M=$1; N=$2; P=${3:-33}; S=${4:-16}; D=out/pre_$M; rm -rf "$D"; mkdir -p "$D" out/show
tools/bin/blender/blender -b -P scenes/$M.py -- still "$(seq -s, 1 2 "$N")" "$D/%.jpg" "$P" "$S" 2>&1 | grep --line-buffered -E "TIME|rror"
i=0; for f in $(seq 1 2 "$N"); do [ -f "$D/$f.jpg" ] && { mv "$D/$f.jpg" "$D/$(printf s%04d $i).jpg"; i=$((i+1)); }; done
ffmpeg -y -v error -framerate 12 -i "$D/s%04d.jpg" -vf "minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc,scale=720:-2:flags=lanczos" -c:v libx264 -crf 16 -pix_fmt yuv420p "$D/v.mp4" && python3 tools/ticks.py "$D/v.mp4" "out/show/$M.mp4" $((N/24)) && echo "READY $i"
