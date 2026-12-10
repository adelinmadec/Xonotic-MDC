#!/usr/bin/env python3
"""Apply GLES2/WebAssembly compatibility guards to the current DarkPlaces source."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch_darkplaces_wasm.py <darkplaces-root>")

root = Path(sys.argv[1])
source = root / "gl_backend.c"
text = source.read_text()

def guard_region(data, start_marker, end_marker, label):
    if start_marker not in data or end_marker not in data:
        raise SystemExit(f"DarkPlaces {label} layout changed; refusing an unsafe patch")
    start = data.index(start_marker)
    end = data.index(end_marker, start) + len(end_marker)
    region = data[start:end]
    if not data[max(0, start - 40):start].endswith("#ifndef USE_GLES2\n"):
        data = data[:start] + "#ifndef USE_GLES2\n" + region + "\n#endif // !USE_GLES2" + data[end:]
    return data

# The callback and its setup use desktop-only ARB debug output symbols.
text = guard_region(
    text,
    "static void GLAPIENTRY GL_DebugOutputCallback(",
    "\n#define BACKENDACTIVECHECK",
    "GL debug callback",
)
# Include the closing brace of the if block; leaving it outside the guard breaks
# the switch statement when compiling USE_GLES2.
text = guard_region(
    text,
    "\t\t// set up debug output early",
    "\t\t}\n\t\tCHECKGLERROR",
    "GL debug setup",
)

# GL_BGRA is not defined by the GLES2 headers. Keep the desktop GL32 case only
# in non-GLES builds; GLES2 uses the RGBA readback + channel swap below.
text = guard_region(
    text,
    "\tcase RENDERPATH_GL32:\n\t\tCHECKGLERROR\n\t\tqglReadPixels(x, y, width, height, GL_BGRA, GL_UNSIGNED_BYTE, outpixels);CHECKGLERROR\n\t\tbreak;",
    "\t\tbreak;",
    "GL_BGRA readback",
)

source.write_text(text)
print("Applied GLES2 guards to desktop-only GL debug and BGRA readback code.")

# Optional capturevideo state is absent when CONFIG_VIDEO_CAPTURE is disabled.
sound = root / "snd_main.c"
sound_text = sound.read_text()
old_cond = "if (!soundtimehack && snd_blocked && !cls.capturevideo.active)"
new_cond = """#ifdef CONFIG_VIDEO_CAPTURE
\tif (!soundtimehack && snd_blocked && !cls.capturevideo.active)
#else
\tif (!soundtimehack && snd_blocked)
#endif"""
if old_cond in sound_text:
    sound_text = sound_text.replace(old_cond, new_cond, 1)
elif new_cond not in sound_text:
    raise SystemExit("DarkPlaces snd_main.c capturevideo condition changed; refusing an unsafe patch")
sound.write_text(sound_text)
print("Guarded the optional capturevideo reference for WebAssembly.")
