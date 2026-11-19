#!/usr/bin/env python3
"""Generate light/ from dark/.

The dark skin is white ink on a black page, so the light variant is the same
skin with every colour inverted: 240 text becomes 15, the black page becomes
white, and whatever was invisible (black on black - corner marks, the seekbar
pill body) stays invisible (white on white).  Layout geometry is never touched,
only colour tokens, so the two variants cannot drift apart.

    python generate_light_skin.py                 rebuild light/
    python generate_light_skin.py --invert-dawn   invert the colour gradient too
    python generate_light_skin.py --system-theme white   force match-system-theme

Pack the result with pack_skin.py.
"""

import argparse
import re
import shutil
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DARK, LIGHT = ROOT / "dark", ROOT / "light"

BOM, NL = b"\xff\xfe", "\r\n"
RGB = re.compile(r"\d+,\d+,\d+")
COLOUR = re.compile(r"\d+,\d+,\d+(;\w+)?")

# colour artwork, copied verbatim: inverting a gradient gives a negative
COLOUR_IMAGES = {"position-1000-75-dawn.png"}


def load(path):
    raw = Path(path).read_bytes()
    return raw[2:].decode("utf-16-le") if raw[:2] == BOM else raw.decode("utf-8-sig")


def save(path, text):
    Path(path).write_bytes(BOM + text.encode("utf-16-le"))


def flip(value):
    return ",".join(str(255 - int(v)) for v in value.split(","))


def flip_skindef(text, system_theme=None):
    out, seen = [], False
    for line in text.split(NL):
        key, sep, value = line.partition(": ")
        if sep and key == "name":
            # "NewMoon 2.1 Dark" -> "NewMoon 2.1 Light"; otherwise append
            line = f"{key}: " + (value.replace("Dark", "Light") if "Dark" in value
                                 else f"{value} Light")
        elif sep and key == "match-system-theme":
            seen = True
            line = f"{key}: {system_theme}" if system_theme else line
        elif sep and COLOUR.fullmatch(value.strip()):
            body, _, style = value.strip().partition(";")
            line = f"{key}: {flip(body)}" + (f";{style}" if style else "")
        out.append(line)
    if system_theme and not seen:
        out.insert(next(i for i, l in enumerate(out) if l.startswith("backgroundcol")),
                   f"match-system-theme: {system_theme}")
    return NL.join(out)


def flip_layout(text):
    out = []
    for line in text.split(NL):
        if out and out[-1].strip() in ("[rectangle]", "[line]") and RGB.fullmatch(line.strip()):
            line = flip(line.strip())
        out.append(line)
    text = NL.join(out)
    return re.sub(r"\[rgb-(\d+)-(\d+)-(\d+)\]",
                  lambda m: "[rgb-" + "-".join(str(255 - int(v)) for v in m.groups()) + "]",
                  text)


def flip_image(src, dst):
    im = Image.open(src).convert("RGBA")
    out = ImageOps.invert(im.convert("RGB"))
    out.putalpha(im.getchannel("A"))
    out.save(dst, optimize=True)


def build(invert_dawn=False, system_theme=None):
    shutil.rmtree(LIGHT, ignore_errors=True)
    LIGHT.mkdir()
    for src in sorted(DARK.iterdir()):
        if not src.is_file():
            continue
        dst = LIGHT / src.name
        if src.suffix.lower() == ".txt":
            text = load(src)
            save(dst, flip_skindef(text, system_theme) if src.name == "skindef.txt"
                 else flip_layout(text))
        elif src.suffix.lower() == ".png" and (src.name in COLOUR_IMAGES and not invert_dawn):
            shutil.copyfile(src, dst)
        elif src.suffix.lower() == ".png":
            flip_image(src, dst)
        else:
            shutil.copyfile(src, dst)
    print(f"light/ rebuilt from {len(list(DARK.iterdir()))} files")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--invert-dawn", action="store_true",
                    help="invert the colour progress gradient too")
    ap.add_argument("--system-theme", choices=("white", "black", "none"),
                    help="force match-system-theme instead of leaving the key out")
    args = ap.parse_args()
    build(args.invert_dawn, args.system_theme)


if __name__ == "__main__":
    main()
