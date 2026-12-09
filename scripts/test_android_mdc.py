#!/usr/bin/env python3
"""Structural validation for the Android WebAssembly MDC package."""
import sys
import zipfile
from pathlib import PurePosixPath

if len(sys.argv) != 2:
    raise SystemExit("usage: test_android_mdc.py <package.MDC>")
path = sys.argv[1]
with zipfile.ZipFile(path) as zf:
    names = set(zf.namelist())
    required = {"manifest.txt", "index.html", "touch.css", "touch.js", "engine.html"}
    missing = required - names
    if missing:
        raise SystemExit(f"Missing Android resources: {sorted(missing)}")
    if zf.testzip():
        raise SystemExit("MDC archive integrity check failed")
    manifest = zf.read("manifest.txt").decode()
    html = zf.read("index.html").decode()
    js = zf.read("touch.js").decode()
    engine = zf.read("engine.html").decode(errors="replace")
    if "TYPE=HTML" not in manifest or "ENTRY=index.html" not in manifest:
        raise SystemExit("Android manifest entrypoint is invalid")
    for marker in ("stick-zone", "look-zone", 'data-key="CTRL"', 'data-key=" "'):
        if marker not in html:
            raise SystemExit(f"Touch UI missing {marker}")
    for marker in ("pointerdown", "pointermove", "landscape", "keydown", "keyup"):
        if marker not in js:
            raise SystemExit(f"Touch input bridge missing {marker}")
    if "WebAssembly" not in engine and "wasm" not in engine.lower():
        raise SystemExit("Embedded engine does not appear to be a WebAssembly build")
    if len(engine) < 100_000:
        raise SystemExit("Standalone engine output is unexpectedly small")
print(f"Android MDC structural validation passed: {path} ({len(names)} files)")
