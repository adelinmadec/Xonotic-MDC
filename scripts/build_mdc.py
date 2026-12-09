#!/usr/bin/env python3
import os
import shutil
import stat
import sys
import zipfile
from pathlib import Path

MAX_FILES = 20000
MAX_TOTAL = 4 * 1024**3
MAX_SINGLE = 2 * 1024**3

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
    total = 0
    for path in sorted(game_root.rglob("*")):
        rel_path = path.relative_to(game_root)
        # The macOS app bundle contains framework symlinks and is irrelevant to
        # this Linux x86-64 GeniOS package.
        if rel_path.parts and rel_path.parts[0] == "Xonotic.app":
            continue
        source_path = path
        if path.is_symlink():
            # GeniOS .MDC deliberately rejects symlink entries. Resolve safe
            # in-tree file links and store their target bytes as regular files.
            source_path = path.resolve(strict=True)
            if not source_path.is_relative_to(game_root):
                raise SystemExit(f"Symlink escapes the Xonotic package root: {path}")
        if source_path.is_file():
            rel = rel_path.as_posix()
            size = source_path.stat().st_size
            if size > MAX_SINGLE:
                raise SystemExit(f"File exceeds GeniOS MDC per-file limit: {rel}")
            total += size
            entries.append((source_path, rel))
    # Add GeniOS app metadata and a local-only launcher.
    app_dir = Path(__file__).resolve().parents[1] / "app"
    for rel in ("manifest.txt", "launch.sh", "launch.py", "ui/index.html", "ui/styles.css", "ui/app.js"):
        path = app_dir / rel
        entries.append((path, rel))
        total += path.stat().st_size
    if len(entries) > MAX_FILES:
        raise SystemExit(f"Too many files for GeniOS MDC: {len(entries)}")
    if total > MAX_TOTAL:
        raise SystemExit(f"Expanded package exceeds GeniOS MDC limit: {total} bytes")

    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output, "w", allowZip64=True, compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        # Xonotic .pk3 files are already ZIP archives; recompressing them wastes
        # CPU and can increase size. Keep media/archives and native binaries
        # stored, while deflating text/config/script files to reduce the MDC.
        already_compressed = {".pk3", ".zip", ".jpg", ".jpeg", ".png", ".webp", ".ogg", ".mp3", ".mp4", ".7z", ".gz", ".xz", ".so", ".dll", ".exe"}
        for path, rel in entries:
            info = zipfile.ZipInfo(rel)
            info.compress_type = zipfile.ZIP_STORED if path.suffix.lower() in already_compressed else zipfile.ZIP_DEFLATED
            mode = path.stat().st_mode
            info.external_attr = (stat.S_IMODE(mode) & 0o777) << 16
            if rel == "launch.sh":
                info.external_attr = (0o755 << 16)
            with path.open("rb") as source, zf.open(info, "w", force_zip64=True) as target:
                shutil.copyfileobj(source, target, length=8 * 1024 * 1024)
    with zipfile.ZipFile(output, "r") as zf:
        names = set(zf.namelist())
        required = {"manifest.txt", "launch.sh", "xonotic-linux-sdl.sh"}
        missing = required - names
        if missing:
            raise SystemExit(f"Package missing required files: {sorted(missing)}")
        bad = zf.testzip()
        if bad:
            raise SystemExit(f"Corrupt package member: {bad}")
    print(f"Built {output} ({output.stat().st_size} bytes; {len(entries)} files; {total} expanded bytes)")

if __name__ == "__main__":
    main()
