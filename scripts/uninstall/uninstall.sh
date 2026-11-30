#!/usr/bin/env bash
# Thin wrapper: all logic lives in ../install/installer.py.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    exec "$c" "$ROOT/../install/installer.py" uninstall "$@"
  fi
done
echo "Python 3.8+ not found. Install it, then run this again." >&2
exit 1
