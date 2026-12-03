#!/usr/bin/env python3
"""Build both skins from src/.

    src/images/    raw material, untouched (the icon sources included)
    src/layouts/   one set of subskins, no literal colours - fills reference
                   names defined in the skin definition
    src/skindef.txt  the same file for every theme, colours as @placeholders@

    python generate.py            writes dark/ and light/

Everything else is derived here: the thinning of the radio and network
glyphs, the pressed state of the transport buttons, the seek bar and its
knob, both page gradients and the artwork shadow.  The light skin is the
dark one inverted, except for the page and the shadow which are drawn for
light directly.
"""

import os
import re
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
IMAGES = SRC / "images"
LAYOUTS = SRC / "layouts"

BOM, NL = b"\xff\xfe", "\r\n"

DARK = "dark"
LIGHT = "light"

# ----------------------------------------------------------------- colour ---
# every theme fills the same placeholders; nothing else differs between them
PALETTE = {
    # filled into skindef.txt for each theme
    # (author and version are the same for both, set once below)
    DARK: {
        "name": "Eclipse Dark",
        "background": "13,13,18",
        "panel": "50,50,58",
        "rule": "120,120,120",
        "text": "240,240,240",
        "dim": "175,175,175",
    },
    LIGHT: {
        "name": "Eclipse Light",
        "background": "252,252,255",
        "panel": "238,238,242",
        "rule": "135,135,135",
        "text": "15,15,15",
        "dim": "110,110,110",
    },
}

# page gradient, top -> bottom, R == G in both themes
PAGE = {
    DARK: ((46, 46, 52), (18, 18, 21)),
    LIGHT: ((252, 252, 255), (247, 247, 251)),
}

SHADOW = {
    DARK:  {"alpha": 100, "blur": 30, "offset": 18, "radius": 26},
    LIGHT: {"alpha": 40, "blur": 30, "offset": 12, "radius": 26},
}
SHADOW_MARGIN = 96

SEEKBAR = {  # played, track, knob
    DARK: ((255, 255, 255), (70, 70, 70), (255, 255, 255)),
    LIGHT: ((0, 0, 0), (185, 185, 185), (0, 0, 0)),
}

HOT_SCALE, HOT_DIM = 0.9, 0.7
HOT_SOURCES = ("play-500", "pause-500", "skipback-500", "skipnext-500",
               "shuffle-off-500", "shuffle-on-500", "repeat-off-500", "repeat-on-500",
               "onetrack-off-500", "onetrack-on-500")

ICON_SIZE = 268          # the browse icons are drawn at 268 within 250 units
THIN_AMOUNT = 1          # erosion radius in output pixels

SEP = "//"


# ---------------------------------------------------------------- helpers ---
def read_text(path):
    raw = Path(path).read_bytes()
    return raw[2:].decode("utf-16-le") if raw[:2] == BOM else raw.decode("utf-8-sig")


def write_text(path, text):
    Path(path).write_bytes(BOM + text.encode("utf-16-le"))


def clean(im):
    """zero the colour of fully transparent pixels - keeps edges from bleeding"""
    a = np.array(im.convert("RGBA"))
    a[a[:, :, 3] == 0] = 0
    return Image.fromarray(a, "RGBA")


def as_rgba(im):
    return im.convert("RGBA")


def multiply(im, factor):
    a = np.array(im).astype(np.float32)
    a[:, :, :3] = np.clip(a[:, :, :3] * factor, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def invert(im):
    a = np.array(im).astype(np.uint8)
    out = 255 - a[:, :, :3]
    return Image.fromarray(np.dstack([out, a[:, :, 3]]), "RGBA")


def pressed(im):
    """the glyph shrinks a notch and dims - used for every transport button"""
    w, h = im.size
    small = im.resize((max(1, round(w * HOT_SCALE)), max(1, round(h * HOT_SCALE))),
                      Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(small, ((w - small.width) // 2, (h - small.height) // 2), small)
    return multiply(canvas, HOT_DIM)


def thin(im, amount=THIN_AMOUNT):
    """erode the alpha a little so a bold glyph matches our lighter weight"""
    im = im.resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    alpha = a[:, :, 3]
    for _ in range(amount):
        # 3x3 minimum: every stroke loses one pixel on each side
        padded = np.pad(alpha, 1, mode="edge")
        stack = [padded[dy:dy + alpha.shape[0], dx:dx + alpha.shape[1]]
                 for dy in range(3) for dx in range(3)]
        alpha = np.minimum.reduce(stack)
    a[:, :, 3] = np.clip(alpha, 0, 255)
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    return out.filter(ImageFilter.GaussianBlur(0.6))


def supersampled_line(size, rgb, thickness, ss=8):
    w, h = size
    big = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    top = (h - thickness) * ss // 2
    d.rounded_rectangle([0, top, w * ss - 1, top + thickness * ss - 1],
                        radius=thickness * ss // 2, fill=rgb + (255,))
    return big.resize((w, h), Image.LANCZOS)


def supersampled_dot(size, rgb, ss=8):
    w, h = size
    big = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.ellipse([0, (h - w) * ss // 2, w * ss - 1, (h - w) * ss // 2 + w * ss - 1],
              fill=rgb + (255,))
    return big.resize((w, h), Image.LANCZOS)


# 8x8 ordered dither matrix, values 0..63
BAYER = np.array([
    [0, 32, 8, 40, 2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21],
], dtype=np.float32) / 64.0


def page_image(theme, side=2500):
    """The page ramp, ordered-dithered.

    A straight 8-bit ramp from 46 to 18 covers 28 levels over 2500 rows: one
    step every 90 rows, which the eye sees as bands. Dithering mixes the two
    nearest levels in an ordered pattern instead, and a browser that scales
    the picture down averages the mix back into more levels than 8 bits hold.
    """
    top, bottom = PAGE[theme]
    top = np.array(top, dtype=np.float32)
    bottom = np.array(bottom, dtype=np.float32)
    out = np.empty((side, side, 3), dtype=np.uint8)
    for y in range(side):
        v = top + (bottom - top) * (y / (side - 1))
        thr = np.tile(BAYER[y % 8], side // 8 + 1)[:side]
        out[y] = np.clip(np.floor(v[None, :] + thr[:, None]), 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def shadow_image(theme, art=1000):
    margin = SHADOW_MARGIN
    side = art + 2 * margin
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([margin, margin + SHADOW[theme]["offset"], margin + art,
                         margin + art + SHADOW[theme]["offset"]],
                        radius=SHADOW[theme]["radius"], fill=(0, 0, 0, SHADOW[theme]["alpha"]))
    img = img.filter(ImageFilter.GaussianBlur(SHADOW[theme]["blur"]))
    # 投影画在框之上，所以封面会露出的那块必须挖空：洞的形状直接取框的 alpha，
    # 不猜圆角半径——框长什么样，洞就是什么样。
    frame = as_rgba(Image.open(IMAGES / "artwork-frame-1200-1200-black.png")).resize((art, art), Image.LANCZOS)
    fa = np.array(frame)[:, :, 3].astype(np.float32) / 255.0
    a = np.array(img, dtype=np.float32)
    a[margin:margin + art, margin:margin + art, 3] *= fa
    return Image.fromarray(a.astype(np.uint8), "RGBA")


# ----------------------------------------------------------------- build ---

def placeholder_image(theme, side, frame_file):
    """panelcol 色的圆角方块：用框的 alpha 当遮罩，角上就是透明的。
    这样占位图自己带圆角，和封面共用同一套圆角比例。"""
    frame = as_rgba(Image.open(IMAGES / frame_file)).resize((side, side), Image.LANCZOS)
    fa = np.array(frame)[:, :, 3].astype(np.float32) / 255.0
    rgb = tuple(int(v) for v in PALETTE[theme]["panel"].split(","))
    arr = np.zeros((side, side, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = rgb
    arr[:, :, 3] = np.clip((1.0 - fa) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def derived_images(theme):
    """every image that is computed rather than taken from src/images.

    The glyph-like ones are drawn once for the dark page and inverted for the
    light one; the seek bar, page and shadow are drawn per theme instead.
    """
    out = {}
    flip = (lambda im: invert(im)) if theme == LIGHT else (lambda im: im)
    for base in HOT_SOURCES:
        src = IMAGES / f"{base}.png"
        if src.is_file():
            out[f"{base}-hot.png"] = clean(flip(pressed(as_rgba(Image.open(src)))))

    played, track, knob = SEEKBAR[theme]
    out["position-1000-75-dawn.png"] = supersampled_line((1000, 75), played, 6)
    out["position-1000-75-black.png"] = supersampled_line((1000, 75), track, 6)
    out["position-marker-75.png"] = supersampled_dot((26, 75), knob)

    radio = IMAGES / "source-radio.png"
    if radio.is_file():
        out["Icon-Radio-250.png"] = clean(flip(thin(as_rgba(Image.open(radio)))))
    network = IMAGES / "source-network.png"
    if network.is_file():
        out["Icon-Network-250.png"] = clean(flip(thin(as_rgba(Image.open(network)))))

    out["background-gradient.png"] = page_image(theme)
    out["artwork-shadow.png"] = shadow_image(theme)
    out["artwork-default-1000-1000.png"] = placeholder_image(theme, 1000, "artwork-frame-1200-1200-black.png")
    out["artwork-default-1200-1200.png"] = placeholder_image(theme, 1200, "artwork-frame-1200-1200-black.png")
    out["artwork-default-next-150-150.png"] = placeholder_image(theme, 150, "artwork-frame-next2-950-950-black.png")
    return out


# ----------------------------------------------------------------- strings ---
# Every visible word lives here, not in the layouts: the same subskins build both
# languages. Values may contain markup, which keeps the styling the same across
# languages without splitting the layouts.
STRINGS = {
    "en": {
        "album_artwork": "Album Artwork",
        "no_artwork": "No Artwork",
        "track_title": "Track Title",
        "artist_name": "Artist Name",
        "technical_info": "- Technical Information -",
        "replaygain_info": "- ReplayGain Information -",
        "next_artist_hint": "Next Artist (artwork displayed if available)",
        "next_prefix": "[b][i]Next[-i] ►",
        "hint_next_title": "[infosource-nextplaying][b][i]Next[-i] ► Next Title[-b] (see Settings > Advanced)",
        "hint_next_artist": "[infosource-nextplaying][b][i]Next[-i] ► Next Title[-b] - [font-artist]Next Artist [font-artist](see Settings > Advanced)",
        "hint_album_radio": "[font-info][b][i]Album Title[-i][-b] / [i]Radio Station Name[-i]",
        "hint_album_year_radio": "[font-info][b][i]Album Title[-i][-b] (Year) / [b][i]Radio Station Name[-i][-b]",
        "hint_radio_station": "[font-label]Radio Station",
        "h_album_title": "Album Title",
        "h_album_artist": "Album Artist",
        "h_year": "Year",
        "h_disc": "Disc Number",
        "h_track": "Track Number",
        "h_track_artist": "Track Artist",
        "h_composer": "Composer / Performer",
        "h_quality": "Source Quality",
        "h_rg_album": "ReplayGain Album Gain / Peak",
        "h_rg_track": "ReplayGain Track Gain / Peak",
        "rg_line": '$if($or(%replaygain_album_gain%, %replaygain_track_gain%),ReplayGain   [Album: %replaygain_album_gain%   ][Track: %replaygain_track_gain%],)',
        "size_line": "$if2(Size %filesize_natural%,-) / $if2(Last modified at %last_modified%,-)",
        "h_url": "URL",
        "hires_word": "Hi-Res Lossless",
        "lossless_word": "Lossless",
        "lossy_word": "Lossy",
        "h_location": "Location",
        "h_other": "Other",
    },
    "zh": {
        "album_artwork": "专辑封面",
        "no_artwork": "无封面",
        "track_title": "标题",
        "artist_name": "艺术家",
        "technical_info": "- 技术信息 -",
        "replaygain_info": "- 播放增益信息 -",
        "next_artist_hint": "下一首艺术家（有封面时显示）",
        "next_prefix": "[b][i]下一首[-i] ►",
        "hint_next_title": "[infosource-nextplaying][b][i]下一首[-i] ► 下一首标题[-b]（见 设置 > 高级）",
        "hint_next_artist": "[infosource-nextplaying][b][i]下一首[-i] ► 下一首标题[-b] - [font-artist]下一首艺术家 [font-artist]（见 设置 > 高级）",
        "hint_album_radio": "[font-info][b][i]专辑[-i][-b] / [i]电台名[-i]",
        "hint_album_year_radio": "[font-info][b][i]专辑[-i][-b]（年份）/ [b][i]电台名[-i][-b]",
        "hint_radio_station": "[font-label]电台",
        "h_album_title": "专辑",
        "h_album_artist": "专辑艺术家",
        "h_year": "年份",
        "h_disc": "碟片编号",
        "h_track": "音轨号",
        "h_track_artist": "艺术家",
        "h_composer": "作曲 / 表演者",
        "h_quality": "音质",
        "h_rg_album": "专辑增益 / 峰值",
        "h_rg_track": "音轨增益 / 峰值",
        "tech_line": "$upper(%__codec%)$if(%__bitrate%,$ifgreater(%__bitrate%,320,, '('%__bitrate% kbps')' ),)   $if2(%__bitspersample%,16) bit / $insert($div($if2(%samplerate%,44100),100),.,$sub($len($div($if2(%samplerate%,44100),100)),1)) kHz$if($strcmp(%__encoding%,lossless),$ifgreater(%samplerate%,44100,$ifgreater(%__bitspersample%,15,   Hi-Res 无损,   无损),   无损),$if(%__encoding%,   有损,))",
        "rg_line": '$if($or(%replaygain_album_gain%, %replaygain_track_gain%),播放增益   [专辑: %replaygain_album_gain%   ][音轨: %replaygain_track_gain%],)',
        "tech_line_value": "$upper(%__codec%)$ifgreater(%__bitrate%,320,, '('[%codec_profile% ]%__bitrate% kbps')' )  $if2(%__bitspersample%,16) bit / $insert($div($if2(%samplerate%,44100),100),.,$sub($len($div($if2(%samplerate%,44100),100)),1)) kHz$if($strcmp(%__encoding%,lossless),$ifgreater(%samplerate%,44100,$ifgreater(%__bitspersample%,15,   Hi-Res 无损,   无损),   无损),$if(%__encoding%,   有损,))",
        "size_line": "$if2(大小 %filesize_natural%,-) / $if2(修改于 %last_modified%,-)",
        "h_url": "网址",
        "hires_word": "Hi-Res 无损",
        "lossless_word": "无损",
        "lossy_word": "有损",
        "h_location": "位置",
        "h_other": "其他",
    },
}

LANGS = ("en", "zh")

AUTHOR = "Jiayu"
VERSION = "1.0"



# ---------------------------------------------------------------- frames ---

# 每个“框”都是四角贴片：只在角上保留 alpha，把方角“切”成圆角。
# 框画在上层，所以它要涂的是**被切掉那一层后面**的东西：
#   - 封面 / 缩略图：页面渐变在角点处的颜色（压暗交给上层投影）
#   - 信息表：框盖在 panelcol 面板上，切掉角后露出的是页面渐变
# 同组布局的渐变位置差不到 2 级，所以一个主题几张就够。
ALBUM_PORTRAIT = (0.075, 0.530)
ALBUM_LANDSCAPE = (0.009, 0.853)
THUMB_TOP = (0.045, 0.045)
THUMB_BOTTOM = (0.833, 0.833)
INFO_LARGE = (0.033, 0.567)
INFO_MID = (0.600, 0.800)
INFO_SMALL = (0.833, 0.967)


def page_colour(theme, frac):
    top, bottom = PAGE[theme]
    return tuple(round(a + (b - a) * frac) for a, b in zip(top, bottom))


def recolour(im, top_rgb, bottom_rgb):
    """保留 alpha；上半涂 top_rgb，下半涂 bottom_rgb。"""
    a = np.array(im.convert("RGBA"), dtype=np.uint8)
    half = a.shape[0] // 2
    a[:half, :, 0], a[:half, :, 1], a[:half, :, 2] = top_rgb
    a[half:, :, 0], a[half:, :, 1], a[half:, :, 2] = bottom_rgb
    return Image.fromarray(a, "RGBA")


def frame_images(theme):
    out = {}
    album = as_rgba(Image.open(IMAGES / "artwork-frame-1200-1200-black.png"))
    for name, span in (("frame-album-portrait.png", ALBUM_PORTRAIT),
                       ("frame-album-landscape.png", ALBUM_LANDSCAPE)):
        out[name] = recolour(album, page_colour(theme, span[0]), page_colour(theme, span[1]))
    thumb = as_rgba(Image.open(IMAGES / "artwork-frame-next2-950-950-black.png")).resize((150, 150), Image.LANCZOS)
    for name, span in (("frame-next-top.png", THUMB_TOP), ("frame-next-bottom.png", THUMB_BOTTOM)):
        c = page_colour(theme, span[0])
        out[name] = recolour(thumb, c, c)
    for name, src_name, span in (
            ("frame-info-large.png", "infotable-frame-1550-950-black.png", INFO_LARGE),
            ("frame-info-mid.png", "infotable-frame-1550-350-black.png", INFO_MID),
            ("frame-info-small.png", "infotable-frame-1550-240-black.png", INFO_SMALL)):
        out[name] = recolour(as_rgba(Image.open(IMAGES / src_name)),
                             page_colour(theme, span[0]), page_colour(theme, span[1]))
    return out


TABLET = ("landscape-16-12", "landscape-18-12")


def layout_tokens(name):
    landscape_wide = name.startswith("landscape") and not name.startswith(TABLET)
    return {
        "@artwork-frame@": "frame-album-landscape.png" if landscape_wide else "frame-album-portrait.png",
        "@next-frame@": "frame-next-bottom.png" if name.startswith(TABLET) else "frame-next-top.png",
        "@info-frame-large@": "frame-info-large.png",
        "@info-frame-mid@": "frame-info-mid.png",
        "@info-frame-small@": "frame-info-small.png",
    }


def build(theme, lang):
    target = ROOT / "build" / lang / theme
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True, exist_ok=True)

    # raw images: dark ships them as-is, light inverts them
    for src in sorted(IMAGES.iterdir()):
        if not src.is_file() or src.name.startswith("source-"):
            continue
        if src.name.startswith(("artwork-frame", "infotable-frame", "artwork-default")):
            continue
        if src.suffix.lower() != ".png":
            shutil.copyfile(src, target / src.name)
            continue
        im = as_rgba(Image.open(src))
        (invert(im) if theme == LIGHT else im).save(target / src.name, optimize=True)

    # computed images
    for name, im in derived_images(theme).items():
        im.save(target / name, optimize=True)

    # corner frames, coloured for this theme
    for name, im in frame_images(theme).items():
        im.save(target / name, optimize=True)

    # the licence rides along in every package, as the original skin does
    if (ROOT / "LICENSE").is_file():
        shutil.copyfile(ROOT / "LICENSE", target / "LICENSE")

    # one set of subskins for both themes, frame names filled in per layout
    for src in sorted(LAYOUTS.iterdir()):
        text = read_text(src)
        for token, name in layout_tokens(src.name).items():
            text = text.replace(token, name)
        for key, value in STRINGS[lang].items():
            text = text.replace(f"@{key}@", value)
        write_text(target / src.name, text)

    # the skin definition, placeholders filled
    text = read_text(SRC / "skindef.txt").replace("\r\n", "\n").replace("\n", NL)
    for key, value in PALETTE[theme].items():
        text = text.replace(f"@{key}@", value)
    text = text.replace("@author@", AUTHOR).replace("@version@", VERSION)
    write_text(target / "skindef.txt", text.rstrip(NL))

    files = [f for f in target.iterdir() if f.is_file()]
    print(f"{lang}/{theme:6} {len(files)} files")


def main():
    for lang in LANGS:
        build(DARK, lang)
        build(LIGHT, lang)


if __name__ == "__main__":
    main()
