#!/usr/bin/env bash
# يجهّز Blender الرسمي (فيه مزيل التشويش) والمجسمات الحرة. bash setup.sh
set -e; cd "$(dirname "$0")"; mkdir -p tools/bin assets out
if [ ! -x tools/bin/blender/blender ]; then
  B=https://download.blender.org/release/Blender4.5
  F=$(curl -fsSL $B/ | grep -o 'blender-4\.5\.[0-9]*-linux-x64\.tar\.xz' | sort -Vu | tail -1); echo "$F"
  curl -fL --progress-bar -o /tmp/b.tar.xz "$B/$F"
  V=${F%-linux-x64.tar.xz}; S=$(curl -fsSL "$B/$V.sha256" | grep "$F" | cut -d' ' -f1); echo "$S  /tmp/b.tar.xz" | sha256sum -c -
  mkdir -p tools/bin/blender; tar -xf /tmp/b.tar.xz -C tools/bin/blender --strip-components=1; rm /tmp/b.tar.xz
fi
python3 tools/assets.py
tools/bin/blender/blender --version | head -1; du -sh tools/bin assets
