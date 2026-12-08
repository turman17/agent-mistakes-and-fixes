#!/bin/sh
# Project checks: unit tests + public API docs check.
set -e
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests -t . -q
python3 tools/check_api.py
