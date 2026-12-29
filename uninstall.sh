#!/bin/sh
# Yunvari Agent Skills: uninstall (Linux, macOS). Example: ./uninstall.sh --help
dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd) || exit 1
for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
        exec "$py" "$dir/installer/yas.py" uninstall "$@"
    fi
done
echo "Python 3.9 or newer is required. macOS: brew install python   Debian/Ubuntu: sudo apt install python3 python3-venv" >&2
exit 1
