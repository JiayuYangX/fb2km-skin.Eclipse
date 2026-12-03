#!/usr/bin/env python3
"""Zip the dark and light skin folders into .fbskin files (store mode).

    python pack.py                        write both packages into dist/
    python pack.py "D:/share/Download"    ... into that folder instead

Archive names come from the `name:` line in each folder's skindef.txt, with spaces
turned into hyphens: GitHub replaces spaces in release assets with dots, so a file
uploaded as "Eclipse Dark.fbskin" comes back down as "Eclipse.Dark.fbskin".
"""

import argparse
import zipfile
from pathlib import Path

BOM = b"\xff\xfe"
ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
THEMES = ("dark", "light")
LANGS = ("en", "zh")


def read_text(path):
    raw = path.read_bytes()
    return raw[2:].decode("utf-16-le") if raw[:2] == BOM else raw.decode("utf-8-sig")


def skin_name(folder):
    skindef = folder / "skindef.txt"
    for line in read_text(skindef).splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    raise SystemExit(f"no `name:` line in {skindef}")


def pack(src, out, suffix=""):
    target = out / f"{skin_name(src).replace(' ', '-')}{suffix}.fbskin"
    files = sorted((p for p in src.iterdir() if p.is_file()),
                   key=lambda p: (p.name != "skindef.txt", p.name))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as z:
        for f in files:
            z.write(f, f.name)
    print(f"{target}  ({len(files)} entries, {target.stat().st_size:,} bytes)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("output", nargs="?", default="dist",
                    help="folder to write the .fbskin files into (default: dist)")
    args = ap.parse_args()

    out = Path(args.output)
    if out.suffix.lower() == ".fbskin":
        raise SystemExit("give a folder, not a file - two packages are written")
    out.mkdir(parents=True, exist_ok=True)

    for lang in LANGS:
        for theme in THEMES:
            src = BUILD / lang / theme
            if not (src / "skindef.txt").is_file():
                raise SystemExit(f"{src} has no skindef.txt - run generate.py first")
            pack(src, out, "" if lang == "en" else f"-{lang}")


if __name__ == "__main__":
    main()

