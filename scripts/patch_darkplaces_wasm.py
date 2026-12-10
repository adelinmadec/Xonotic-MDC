#!/usr/bin/env python3
"""Apply the small GLES2/WebAssembly compatibility adjustments needed by DarkPlaces."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: patch_darkplaces_wasm.py <darkplaces-root>")

root = Path(sys.argv[1])
source = root / "gl_backend.c"
text = source.read_text()

callback_start = "static void GLAPIENTRY GL_DebugOutputCallback("
callback_end = "\n#define BACKENDACTIVECHECK"
if callback_start not in text or callback_end not in text:
    raise SystemExit("DarkPlaces GL debug callback layout changed; refusing an unsafe patch")
start = text.index(callback_start)
end = text.index(callback_end, start)
callback = text[start:end]
if not callback.startswith("#ifndef USE_GLES2"):
    text = text[:start] + "#ifndef USE_GLES2\n" + callback + "\n#endif // !USE_GLES2\n" + text[end:]

debug_start = "\t\t// set up debug output early"
debug_end = "\t\t\tqglDebugMessageCallbackARB(GL_DebugOutputCallback, NULL);"
if debug_start not in text or debug_end not in text:
    raise SystemExit("DarkPlaces GL debug setup layout changed; refusing an unsafe patch")
start = text.index(debug_start)
end = text.index(debug_end, start) + len(debug_end)
block = text[start:end]
if not text[max(0, start - 32):start].endswith("#ifndef USE_GLES2\n"):
    text = text[:start] + "#ifndef USE_GLES2\n" + block + "\n#endif // !USE_GLES2" + text[end:]

source.write_text(text)
print("Applied GLES2 guards to desktop-only GL debug callback/setup.")

# snd_main.c also references the optional capturevideo member unconditionally.
# That member is omitted from client_static_s when CONFIG_VIDEO_CAPTURE is off.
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
