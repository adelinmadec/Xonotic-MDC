#!/usr/bin/env python3
import importlib.util
import inspect
import stat
import sys
import zipfile
from pathlib import Path

if len(sys.argv) != 3:
    raise SystemExit("usage: test_genios_compat.py <package.MDC> <genios_mdc.py>")

package_path = Path(sys.argv[1]).resolve()
engine_path = Path(sys.argv[2]).resolve()
spec = importlib.util.spec_from_file_location("genios_mdc", engine_path)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)

if engine.MAX_ARCHIVE_FILES < 2791:
    raise SystemExit("GeniOS engine file-count limit is too low for this package")
if engine.MAX_ARCHIVE_BYTES < 4 * 1024**3:
    raise SystemExit("GeniOS engine expanded-size limit is too low")
if engine.MAX_FILE_BYTES < 2 * 1024**3:
    raise SystemExit("GeniOS engine per-file limit is too low")
engine_source = inspect.getsource(engine.run_mdc)
if 'elif entry.endswith(".py")' not in engine_source:
    raise SystemExit("GeniOS engine does not support Python application entrypoints")

engine.validate_archive(str(package_path))
with zipfile.ZipFile(package_path, "r") as archive:
    names = set(archive.namelist())
    manifest = engine.read_archive_manifest(archive)
    if manifest.get("TYPE") != "PYTHON":
        raise SystemExit("Package does not declare TYPE=PYTHON")
    if manifest.get("ENTRY") != "launch.py":
        raise SystemExit("Package entrypoint is not launch.py")
    required = {
        "manifest.txt", "launch.py", "launch.sh", "ui/index.html",
        "ui/styles.css", "ui/app.js", "xonotic-local-sdl",
        "xonotic-linux-sdl.sh"
    }
    missing = required - names
    if missing:
        raise SystemExit(f"Package is missing required files: {sorted(missing)}")
    launch_mode = (archive.getinfo("launch.sh").external_attr >> 16) & 0o777
    engine_mode = (archive.getinfo("xonotic-local-sdl").external_attr >> 16) & 0o777
    if not launch_mode & stat.S_IXUSR or not engine_mode & stat.S_IXUSR:
        raise SystemExit("Native launcher or engine lost its executable permission")
    if not any(name.startswith("data/") and name.endswith(".pk3") for name in names):
        raise SystemExit("Xonotic game data archives are missing")
    launcher = archive.read("launch.py").decode("utf-8")
    compile(launcher, "launch.py", "exec")
    if "curl " in launcher or "wget " in launcher:
        raise SystemExit("Launcher must not download files at runtime")
    html = archive.read("ui/index.html").decode("utf-8")
    js = archive.read("ui/app.js").decode("utf-8")
    if "messageHandlers.genios" not in js or "id=\"play\"" not in html:
        raise SystemExit("GeniOS HTML/JavaScript launch bridge is missing")

print(f"GeniOS MDC validation passed: {package_path.stat().st_size} bytes, {len(names)} files")
