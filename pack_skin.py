#!/usr/bin/env python3
"""Zip skin folders into .fbskin files (store mode, skindef.txt first).

The archive name comes from the `name:` line in each folder's skindef.txt.

    python pack_skin.py                      pack dark/ and light/ into dist/
    python pack_skin.py dark                 pack one folder
    python pack_skin.py light -o build       choose the output folder
    python pack_skin.py dark -o "D:/x.fbskin"    exact target (one source only)
"""

import argparse
import zipfile
from pathlib import Path

BOM = b"\xff\xfe"
DEFAULT_SOURCES = ("dark", "light")


def read_text(path):
    raw = path.read_bytes()
    return raw[2:].decode("utf-16-le") if raw[:2] == BOM else raw.decode("utf-8-sig")


def skin_name(folder):
    skindef = folder / "skindef.txt"
    if not skindef.is_file():
        raise SystemExit(f"{folder} is not a skin folder (no skindef.txt)")
    for line in read_text(skindef).splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    raise SystemExit(f"no `name:` line in {skindef}")


def pack(src, out):
    target = out if out.suffix.lower() == ".fbskin" else out / f"{skin_name(src)}.fbskin"
    target.parent.mkdir(parents=True, exist_ok=True)
    files = sorted((p for p in src.iterdir() if p.is_file()),
                   key=lambda p: (p.name != "skindef.txt", p.name))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as z:
        for f in files:
            z.write(f, f.name)
    print(f"{target}  ({len(files)} entries, {target.stat().st_size:,} bytes)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sources", nargs="*",
                    help="skin folders (default: %s)" % " and ".join(DEFAULT_SOURCES))
    ap.add_argument("-o", "--out", default="dist",
                    help="output folder, or a full .fbskin path (default: dist)")
    args = ap.parse_args()

    sources = [Path(s) for s in (args.sources or DEFAULT_SOURCES)]
    out = Path(args.out)
    if out.suffix.lower() == ".fbskin" and len(sources) > 1:
        raise SystemExit("-o names a single file, so pass exactly one source folder")
    for src in sources:
        pack(src, out)


if __name__ == "__main__":
    main()
