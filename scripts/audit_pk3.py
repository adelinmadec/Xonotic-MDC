#!/usr/bin/env python3
"""Audit Xonotic PK3 contents without changing or removing any game assets."""
import collections
import hashlib
import sys
import zipfile
from pathlib import Path

def human(n):
    return f"{n / (1024 ** 2):.1f} MiB"

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: audit_pk3.py <Xonotic game root>")
    root = Path(sys.argv[1]).resolve()
    archives = sorted((root / "data").glob("*.pk3"))
    if not archives:
        raise SystemExit("No data/*.pk3 archives found")
    totals = collections.Counter()
    ext_totals = collections.Counter()
    archive_rows = []
    members = []
    hashes = {}
    duplicate_bytes = 0
    for archive in archives:
        st = archive.stat()
        archive_rows.append((st.st_size, archive.name))
        with zipfile.ZipFile(archive) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                suffix = Path(info.filename).suffix.lower() or "[no extension]"
                ext_totals[suffix] += info.file_size
                category = info.filename.split("/", 1)[0] if "/" in info.filename else "[root]"
                totals[category] += info.file_size
                members.append((info.file_size, info.compress_size, archive.name, info.filename))
                # Hash only files that are small enough to keep the audit bounded.
                if info.file_size <= 32 * 1024 * 1024:
                    with zf.open(info) as stream:
                        digest = hashlib.sha256(stream.read()).hexdigest()
                    if digest in hashes:
                        duplicate_bytes += info.file_size
                        hashes[digest].append(f"{archive.name}:{info.filename}")
                    else:
                        hashes[digest] = [f"{archive.name}:{info.filename}"]
    out = []
    out.append("XONOTIC PK3 CONTENT AUDIT")
    out.append(f"Archives: {len(archives)} | Stored archive total: {human(sum(x[0] for x in archive_rows))}")
    out.append(f"Indexed members: {len(members)} | Expanded content: {human(sum(x[0] for x in members))}")
    out.append(f"Exact duplicate payload estimate (files <=32 MiB): {human(duplicate_bytes)}")
    out.append("")
    out.append("ARCHIVES BY STORED SIZE")
    for size, name in sorted(archive_rows, reverse=True):
        out.append(f"{human(size):>10}  {name}")
    out.append("")
    out.append("TOP 80 MEMBERS BY EXPANDED SIZE")
    for size, compressed, archive, name in sorted(members, reverse=True)[:80]:
        out.append(f"{human(size):>10} expanded | {human(compressed):>9} packed | {archive} :: {name}")
    out.append("")
    out.append("CONTENT EXTENSIONS BY EXPANDED SIZE")
    for ext, size in ext_totals.most_common():
        out.append(f"{human(size):>10}  {ext}")
    out.append("")
    out.append("TOP CONTENT FOLDERS BY EXPANDED SIZE")
    for folder, size in totals.most_common(40):
        out.append(f"{human(size):>10}  {folder}")
    report = "\n".join(out) + "\n"
    print(report)
    Path("dist").mkdir(exist_ok=True)
    Path("dist/PK3-AUDIT.txt").write_text(report, encoding="utf-8")

if __name__ == "__main__":
    main()
