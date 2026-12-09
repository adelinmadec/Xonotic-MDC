#!/usr/bin/env python3
"""Build a lean, offline Xonotic MDC while preserving all game data."""
import fnmatch
import os
import shutil
import stat
import sys
import zipfile
from pathlib import Path

MAX_FILES = 20000
MAX_TOTAL = 4 * 1024**3
MAX_SINGLE = 2 * 1024**3

# These are development or non-target-platform payloads, not game content.
EXCLUDED_DIRS = {
    "Xonotic.app", "source", "sources", "src", "bin32", "server",
    ".git", "__pycache__", "debug", "obj", "objects",
}
EXCLUDED_SUFFIXES = {
    ".o", ".a", ".d", ".c", ".cc", ".cpp", ".h", ".hpp",
    ".m", ".mm", ".s", ".asm", ".pdb", ".ilk", ".dSYM",
    ".dmg", ".pkg", ".appimage",
}
EXCLUDED_NAMES = {
    "xonotic-windows-sdl.exe", "xonotic-windows-glx.exe",
    "xonotic-osx-sdl", "xonotic-osx-glx",
}

def excluded(rel: Path) -> bool:
    parts = rel.parts
    if any(part in EXCLUDED_DIRS for part in parts):
        return True
    name = rel.name.lower()
    if name in EXCLUDED_NAMES:
        return True
    if rel.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    # Documentation and crash/debug artifacts are not needed to run the game.
    if name in {"readme.txt", "changelog.txt", "todo.txt", "crash.log"}:
        return True
    return False

def find_game_root(base: Path) -> Path:
    matches = list(base.rglob("xonotic-linux-sdl.sh"))
    if len(matches) != 1:
        raise SystemExit(f"Expected one xonotic-linux-sdl.sh, found {len(matches)}")
    return matches[0].parent

def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: build_mdc.py <unzipped-release-dir> <output.MDC>")
    unpacked = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    game_root = find_game_root(unpacked)
    if not (game_root / "xonotic-linux-sdl.sh").is_file():
        raise SystemExit("Official SDL launcher missing")
    if not (game_root / "data").is_dir():
        raise SystemExit("Xonotic data directory missing; refusing to create an incomplete package")

    output.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    expanded = 0
    excluded_count = 0
    for path in sorted(game_root.rglob("*")):
        rel_path = path.relative_to(game_root)
        if excluded(rel_path):
            excluded_count += 1
            continue
        source_path = path
        if path.is_symlink():
            source_path = path.resolve(strict=True)
            if not source_path.is_relative_to(game_root):
                raise SystemExit(f"Symlink escapes the Xonotic package root: {path}")
        if source_path.is_file():
            rel = rel_path.as_posix()
            size = source_path.stat().st_size
            if size > MAX_SINGLE:
                raise SystemExit(f"File exceeds GeniOS MDC per-file limit: {rel}")
            expanded += size
            entries.append((source_path, rel))

    # Add the launcher files, but do not duplicate a path from the release.
    app_dir = Path(__file__).resolve().parents[1] / "app"
    for rel in ("manifest.txt", "launch.sh", "launch.py", "ui/index.html", "ui/styles.css", "ui/app.js"):
        path = app_dir / rel
        if not path.is_file():
            raise SystemExit(f"Missing GeniOS launcher resource: {path}")
        entries.append((path, rel))
        expanded += path.stat().st_size

    if len(entries) > MAX_FILES:
        raise SystemExit(f"Too many files for GeniOS MDC: {len(entries)}")
    if expanded > MAX_TOTAL:
        raise SystemExit(f"Expanded package exceeds GeniOS MDC limit: {expanded} bytes")

    if output.exists():
        output.unlink()
    # Do not waste CPU trying to recompress PK3/ZIP, media, or native binaries.
    stored_suffixes = {
        ".pk3", ".zip", ".jpg", ".jpeg", ".png", ".webp", ".ogg",
        ".mp3", ".mp4", ".7z", ".gz", ".xz", ".so", ".dll", ".exe",
    }
    with zipfile.ZipFile(output, "w", allowZip64=True, compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path, rel in entries:
            info = zipfile.ZipInfo(rel)
            info.compress_type = zipfile.ZIP_STORED if path.suffix.lower() in stored_suffixes else zipfile.ZIP_DEFLATED
            info.compresslevel = 9
            info.external_attr = (stat.S_IMODE(path.stat().st_mode) & 0o777) << 16
            if rel == "launch.sh":
                info.external_attr = (0o755 << 16)
            with path.open("rb") as source, zf.open(info, "w", force_zip64=True) as target:
                shutil.copyfileobj(source, target, length=8 * 1024 * 1024)

    with zipfile.ZipFile(output, "r") as zf:
        names = set(zf.namelist())
        required = {"manifest.txt", "launch.sh", "xonotic-linux-sdl.sh", "data"}
        missing = required - names
        if missing:
            raise SystemExit(f"Package missing required files: {sorted(missing)}")
        if not any(name.startswith("data/") and name.endswith(".pk3") for name in names):
            raise SystemExit("No Xonotic PK3 game archives found; refusing incomplete package")
        bad = zf.testzip()
        if bad:
            raise SystemExit(f"Corrupt package member: {bad}")

    print(
        f"Built {output} ({output.stat().st_size} bytes; {len(entries)} files; "
        f"{expanded} expanded bytes; {excluded_count} excluded paths; "
        f"compression level 9)"
    )

if __name__ == "__main__":
    main()
