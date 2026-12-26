#!/bin/sh
# Open the VM in its own window. Guest changes are discarded on close.
set -eu
cd "$(dirname "$0")"
exec python3 tools/preview.py "$@"
