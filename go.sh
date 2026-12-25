#!/usr/bin/env bash
# bash go.sh المشهد [وسائط]: يحدّث ويرسم ويضع الصور حيث أراها
cd "$(dirname "$0")"; git pull -q --ff-only; M=$1; shift
tools/bin/blender/blender -b -P scenes/$M.py -- "$@" 2>&1 | grep -E "ASSET|TIME|Error|error|line [0-9]|TABLE" | cut -c1-150; cp out/*.jpg ../Thka/data/check/ 2>/dev/null
