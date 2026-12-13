#!/usr/bin/env python3
"""Inventory DarkPlaces source dependencies before a native PSP port.

This is an audit tool, not a compatibility claim or a PSP engine backend.
It uses only Python's standard library and emits deterministic JSON.
"""
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "darkplaces")
SKIP = {".git", "build", "obj", "bin"}
SOURCE_SUFFIXES = {".c", ".h", ".cpp", ".hpp", ".cc", ".hh", ".m", ".mm"}
PATTERNS = {
    "SDL": r"\bSDL_[A-Za-z0-9_]+",
    "OpenGL_or_GLES": r"\b(gl[A-Z][A-Za-z0-9_]*|GL[A-Z0-9_]+)\b",
    "POSIX_threads": r"\b(pthread_[A-Za-z0-9_]+|pthread_t)\b",
    "POSIX_filesystem": r"\b(open|close|read|write|lseek|stat|fstat|opendir|readdir|mkdir|unlink)\s*\(",
    "sockets": r"\b(socket|connect|accept|bind|listen|sendto|recvfrom|getaddrinfo)\s*\(",
    "dynamic_loading": r"\b(dlopen|dlsym|dlclose|LoadLibrary|GetProcAddress)\s*\(",
    "audio_backends": r"\b(SNDDMA|SndSys|snd_|SDL_Audio)\w*",
    "desktop_windowing": r"\b(XOpenDisplay|XCreateWindow|wl_display|Cocoa|WinMain|WndProc)\w*",
    "memory_and_vm": r"\b(mmap|munmap|VirtualAlloc|VirtualFree|aligned_alloc|posix_memalign)\s*\(",
}
INCLUDE_RE = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.M)

def main() -> int:
    if not ROOT.is_dir():
        print(f"error: source directory not found: {ROOT}", file=sys.stderr)
        return 2
    files = []
    includes = Counter()
    hits = {name: Counter() for name in PATTERNS}
    total_lines = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        if any(part in SKIP for part in path.parts):
            continue
        try:
            data = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(ROOT).as_posix()
        files.append(rel)
        total_lines += data.count("\n") + 1
        for inc in INCLUDE_RE.findall(data):
            includes[inc] += 1
        for name, pattern in PATTERNS.items():
            count = len(re.findall(pattern, data))
            if count:
                hits[name][rel] = count
    report = {
        "source_root": str(ROOT),
        "source_files": len(files),
        "source_lines_approx": total_lines,
        "headers": sum(1 for f in files if Path(f).suffix.lower() in {".h", ".hpp", ".hh"}),
        "translation_units": sum(1 for f in files if Path(f).suffix.lower() in {".c", ".cpp", ".cc", ".m", ".mm"}),
        "top_external_includes": [
            {"include": name, "occurrences": count}
            for name, count in includes.most_common(100)
        ],
        "platform_dependency_hits": {
            name: {
                "files": len(counter),
                "occurrences": sum(counter.values()),
                "top_files": [
                    {"file": file, "occurrences": count}
                    for file, count in counter.most_common(40)
                ],
            }
            for name, counter in hits.items()
        },
        "limitations": [
            "Textual inventory only; it does not prove APIs are reachable or required at runtime.",
            "A PSP port still needs platform implementations, renderer adaptation, memory profiling and emulator testing.",
            "No Xonotic game data is included in this report."
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
