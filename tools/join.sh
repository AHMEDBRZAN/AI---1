#!/usr/bin/env bash
# يجمع معاينات المشاهد بفيلم واحد: bash tools/join.sh film1 watch boy
cd "$(dirname "$0")/../out/show"; O=$1; shift; I=(); F=""; n=0
for m in "$@"; do I+=(-i "$m.mp4"); F+="[$n:v]fps=24,scale=720:1280,setsar=1[v$n];"; n=$((n+1)); done
for ((k=0;k<n;k++)); do F+="[v$k][$k:a]"; done
ffmpeg -y -v error "${I[@]}" -filter_complex "$F concat=n=$n:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$O.mp4" && echo "JOINED $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O.mp4") s"
