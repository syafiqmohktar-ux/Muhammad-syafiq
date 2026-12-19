#!/usr/bin/env bash
# Apply the colour grade to every footage clip (run after tools/build.py).
set -e
cd "$(dirname "$0")/../proj"
DAY='{"preset":"skin-soft","intensity":0.72,"adjust":{"exposure":0.04,"contrast":0.08,"highlights":-0.14,"shadows":0.12,"whites":0.02,"blacks":-0.05,"temperature":0.04,"tint":0.01,"vibrance":0.06,"saturation":0.05},"details":{"vignette":0.05}}'
COUNTER='{"preset":"skin-soft","intensity":0.7,"adjust":{"exposure":0.06,"contrast":0.07,"highlights":-0.12,"shadows":0.16,"blacks":-0.04,"temperature":-0.04,"tint":0.01,"vibrance":0.05,"saturation":0.03},"details":{"vignette":0.05}}'
npx hyperframes media-treatment --project . --file index.html --selector 'video.grade-day' --grading "$DAY" --apply --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('day',d.get('ok'),d.get('count'))"
npx hyperframes media-treatment --project . --file index.html --selector 'video.grade-counter' --grading "$COUNTER" --apply --json | python3 -c "import json,sys;d=json.load(sys.stdin);print('counter',d.get('ok'),d.get('count'))"
