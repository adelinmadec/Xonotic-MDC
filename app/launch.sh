#!/bin/sh
set -eu
APP_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
cd "$APP_DIR"
# Conservative defaults for older integrated GPUs; users can adjust them in-game.
PERFORMANCE_ARGS="
+set cl_maxfps 60
+set vid_vsync 0
+set r_shadow_realtime_world 0
+set r_shadow_realtime_dlight 0
+set r_hdr 0
+set r_bloom 0
+set r_motionblur 0
+set r_coronas 0
+set cl_particles_quality 0.5
+set cl_decals 0
"
# Prefer the engine rebuilt by CI. The fallback is the official generic x86-64 launcher.
if [ -x "$APP_DIR/xonotic-local-sdl" ]; then
    # Intentional word splitting converts the fixed list above into arguments.
    # shellcheck disable=SC2086
    exec "$APP_DIR/xonotic-local-sdl" $PERFORMANCE_ARGS "$@"
fi
if [ ! -x "$APP_DIR/xonotic-linux-sdl.sh" ]; then
    printf '%s\n' "Xonotic launcher is missing or not executable." >&2
    exit 127
fi
# shellcheck disable=SC2086
exec "$APP_DIR/xonotic-linux-sdl.sh" $PERFORMANCE_ARGS "$@"
