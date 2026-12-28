#!/bin/zsh
# safari.sh OUTDIR [WIDTH HEIGHT] [phone] : walks through the public page (out/all/site) in the Mac's own Safari engine and watches its memory. PAGE=<address> tests a page on the web, STEPS=<file> other steps than tools/tests/safari.json.
# Safari stops a page that needs too much memory; Chrome lets it pass. Prints the memory of the page and of its graphics process over time (seconds=memory).
cd "$(dirname "$0")/.." || exit 1; O=$1; W=${2:-1280}; H=${3:-800}; mkdir -p "$O" || exit 1
[ out/safari -nt tools/tests/safari.swift ] || swiftc -O tools/tests/safari.swift -o out/safari || exit 1
A=$PAGE; if [ -z "$A" ]; then P=$((20000 + RANDOM)); python3 -m http.server $P --bind 127.0.0.1 --directory out/all/site >/dev/null 2>&1 & SRV=$!; trap 'kill $SRV 2>/dev/null' EXIT INT TERM; A=http://127.0.0.1:$P/; sleep .7; fi
OLD=" $(pgrep -f 'com.apple.WebKit.(WebContent|GPU)' | tr '\n' ' ') "; T0=$SECONDS; : > "$O/mem.txt"
out/safari "$A" ${STEPS:-tools/tests/safari.json} $W $H "$O" $4 > "$O/log.txt" 2>&1 & T=$!
while kill -0 $T 2>/dev/null; do for p in $(pgrep -f 'com.apple.WebKit.(WebContent|GPU)'); do case "$OLD" in *" $p "*) continue;; esac; k=page; ps -o command= -p $p | grep -q GPU && k=graphics; echo "$((SECONDS - T0)) $k $(top -l 1 -pid $p -stats mem 2>/dev/null | tail -1)" >> "$O/mem.txt"; done; sleep .5; done
wait $T; R=$?; cut -c1-300 "$O/log.txt"; for k in page graphics; do echo "$k: $(awk -v k=$k '$2 == k && $3 != "" { printf "%s=%s ", $1, $3 }' "$O/mem.txt")"; done; echo "ended with $R"; exit $R
