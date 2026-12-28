#!/bin/sh
cd "$(dirname "$0")/.." && exec .venv/bin/python -I tools/pc.py "$@"
