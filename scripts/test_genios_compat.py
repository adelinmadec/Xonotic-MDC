#!/usr/bin/env python3
import importlib.util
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
if 'runtime in ("NATIVE", "LINUX", "EXECUTABLE")' not in engine.run_mdc.__code__.co_consts:
    # Nested source text can be stored as a constant; inspect the function source
    import inspect
    if 'NATIVE' not in inspect.getsource(engine.run_mdc):
        raise SystemExit("GeniOS engine does not support TYPE=NATIVE")

engine.validate_archive(str(package_path))
with zipfile.ZipFile(package_path, "r") as archive:
    names = set(archive.namelist())
    manifest = engine.read_archive_manifest(archive)
    if manifest.get("TYPE") != "NATIVE":
        raise SystemExit("Package does not declare TYPE=NATIVE")
    if manifest.get("ENTRY") != "launch.sh":
        raise SystemExit("Package entrypoint is not launch.sh")
    required = {"manifest.txt", "launch.py", "launch.sh", "xonotic-local-sdl", "xonotic-linux-sdl.sh"}
    missing = required - names
    if missing:
        raise SystemExit(f"Package is missing required files: {sorted(missing)}")
    launch_mode = (archive.getinfo("launch.sh").external_attr >> 16) & 0o777
    engine_mode = (archive.getinfo("xonotic-local-sdl").external_attr >> 16) & 0o777
    if not launch_mode & stat.S_IXUSR or not engine_mode & stat.S_IXUSR:
        raise SystemExit("Native launcher or engine lost its executable permission")
    if not any(name.startswith("data/") and name.endswith(".pk3") for name in names):
        raise SystemExit("Xonotic game data archives are missing")
    launcher = archive.read("launch.sh").decode("utf-8")
    if "curl " in launcher or "wget " in launcher:
        raise SystemExit("Launcher must not download files at runtime")

print(f"GeniOS MDC validation passed: {package_path.stat().st_size} bytes, {len(names)} files")
