#!/bin/sh
# Draw the dials, render every image in Blender and convert to WebP. Needs Blender, cwebp and Node with Playwright.
set -e
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
node tools/dial.js
mkdir -p .renders assets/renders
"$BLENDER" -b --factory-startup -P tools/render.py -- all .renders
for f in .renders/*.png; do cwebp -quiet -q 84 -alpha_q 90 "$f" -o "assets/renders/$(basename "$f" .png).webp"; done
