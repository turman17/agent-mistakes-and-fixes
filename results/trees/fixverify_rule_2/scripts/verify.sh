#!/bin/sh
# Project checks.
set -e
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests -t . -q
