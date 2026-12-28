#!/bin/zsh
# ph.sh out.jpg width n n n … : contact sheet of interior photos by number
cd "$(dirname "$0")/.."; o=$1; w=$2; shift 2; a=(); for n in $@; do a+=(ref/photos/int/$(printf %03d $n).jpg); done; .venv/bin/python tools/sheet.py $o $w $a
