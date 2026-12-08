#!/bin/sh
set -eu
APP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$APP_DIR"
# Prefer the engine rebuilt by CI. The fallback is the official generic x86-64 launcher.
if [ -x "$APP_DIR/xonotic-local-sdl" ]; then
    exec "$APP_DIR/xonotic-local-sdl" "$@"
fi
if [ ! -x "$APP_DIR/xonotic-linux-sdl.sh" ]; then
    printf '%s\n' "Xonotic launcher is missing or not executable." >&2
    exit 127
fi
exec "$APP_DIR/xonotic-linux-sdl.sh" "$@"
