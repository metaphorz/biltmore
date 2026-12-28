#!/bin/zsh
# app.sh TAG [--dev] : build the page and put it next to the packed house in out/TAG/dist
cd "$(dirname "$0")/.." && node src/view/build.mjs $2 && cp dist/index.html dist/app.js dist/w.js dist/dev.js dist/dev.html src/view/front.webp out/$1/dist/ || { echo '!! THE PAGE WAS NOT BUILT'; exit 1 }
