#!/bin/sh
set -eu
APP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$APP_DIR"
if [ ! -x "$APP_DIR/xonotic-linux-sdl.sh" ]; then
    printf '%s\n' "Xonotic launcher is missing or not executable." >&2
    exit 127
fi
# Starts the already-packaged local game. No updater or download is invoked.
exec "$APP_DIR/xonotic-linux-sdl.sh" "$@"
