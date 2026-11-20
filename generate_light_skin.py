#!/usr/bin/env python3
"""Generate light/ from dark/.

The dark skin is white ink on a black page, so the light variant is the same
skin with every image inverted: white glyphs become black, the black page
becomes white.  Text colours are not inverted but picked by hand - flipping a
secondary grey leaves it far too heavy on white.

    python generate_light_skin.py

dark/ holds the master assets; light/ is wiped and rebuilt on every run.
Pack the result with pack_skin.py.
"""

import re
import shutil
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DARK, LIGHT = ROOT / "dark", ROOT / "light"

BOM, NL = b"\xff\xfe", "\r\n"
COLOUR = re.compile(r"\d+,\d+,\d+(;\w+)?")
RGB = re.compile(r"\d+,\d+,\d+")

# dark value -> light value; anything not listed falls back to plain inversion
LIGHT_COLOURS = {
    "0,0,0": "255,255,255",        # page
    "240,240,240": "15,15,15",     # primary text
    "175,175,175": "110,110,110",  # secondary text
}


def load(path):
    raw = Path(path).read_bytes()
    return raw[2:].decode("utf-16-le") if raw[:2] == BOM else raw.decode("utf-8-sig")


def save(path, text):
    Path(path).write_bytes(BOM + text.encode("utf-16-le"))


def flip(value):
    if value.strip() in LIGHT_COLOURS:
        return LIGHT_COLOURS[value.strip()]
    return ",".join(str(255 - int(v)) for v in value.split(","))


def flip_skindef(text):
    out = []
    for line in text.split(NL):
        key, sep, value = line.partition(": ")
        if sep and key == "name":
            line = f"{key}: " + (value.replace("Dark", "Light") if "Dark" in value
                                 else f"{value} Light")
        elif sep and COLOUR.fullmatch(value.strip()):
            body, _, style = value.strip().partition(";")
            line = f"{key}: {flip(body)}" + (f";{style}" if style else "")
        out.append(line)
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


def build():
    shutil.rmtree(LIGHT, ignore_errors=True)
    LIGHT.mkdir()
    for src in sorted(DARK.iterdir()):
        if not src.is_file():
            continue
        dst = LIGHT / src.name
        if src.suffix.lower() == ".txt":
            text = load(src)
            save(dst, flip_skindef(text) if src.name == "skindef.txt" else flip_layout(text))
        elif src.suffix.lower() == ".png":
            flip_image(src, dst)
        else:
            shutil.copyfile(src, dst)
    print(f"light/ rebuilt from {len(list(DARK.iterdir()))} files")


if __name__ == "__main__":
    build()
