#!/bin/sh
# s.sh name n n n ... : 4x3 contact sheet of interior photos (SET=ext for exterior)
cd "$(dirname "$0")/.."
o=$1; shift
exec .venv/bin/python -I tools/sheet2.py ref/sheets/$o.jpg ${C:-4} ${W:-480} ${H:-400} "$@"
