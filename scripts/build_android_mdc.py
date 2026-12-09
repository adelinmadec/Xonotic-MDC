#!/usr/bin/env python3
"""Package the Emscripten standalone Xonotic build as a WebView-compatible MDC."""
import shutil
import stat
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID = ROOT / "android"

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: build_android_mdc.py <darkplaces-root> <output.MDC>")
    dp = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    candidates = [
        dp / "darkplaces-wasm.html",
        dp / "darkplaces-wasm-standalone.html",
        dp / "darkplaces-wasm-standalone.htm",
        dp / "darkplaces-wasm-standalone",
    ]
    engine = next((p for p in candidates if p.is_file()), None)
    if engine is None:
        matches = [p for p in dp.rglob("*.html") if "wasm" in p.name.lower() and "standalone" in p.name.lower()]
        engine = matches[0] if len(matches) == 1 else None
    if engine is None:
        raise SystemExit("Standalone DarkPlaces WebAssembly HTML output not found; refusing to package a non-playable shell.")
    for path in (ANDROID / "index.html", ANDROID / "touch.css", ANDROID / "touch.js"):
        if not path.is_file():
            raise SystemExit(f"Missing Android touch UI resource: {path}")
    output.parent.mkdir(parents=True, exist_ok=True)
    members = [
        (ANDROID / "manifest.txt", "manifest.txt"),
        (ANDROID / "index.html", "index.html"),
        (ANDROID / "touch.css", "touch.css"),
        (ANDROID / "touch.js", "touch.js"),
        (engine, "engine.html"),
    ]
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
        for source, name in members:
            zf.write(source, name)
    with zipfile.ZipFile(output) as zf:
        if zf.testzip():
            raise SystemExit("Corrupt MDC archive")
        required = {"manifest.txt", "index.html", "touch.css", "touch.js", "engine.html"}
        if not required.issubset(zf.namelist()):
            raise SystemExit("Android MDC missing required resources")
    print(f"Created {output} ({output.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
