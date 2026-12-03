# Eclipse — a skin for foobar2000 mobile

Dark and light themes generated from a single set of sources. Modified from [NewMoon 2.0 by TAOKA-Daiki](https://hydrogenaudio.org/index.php?topic=125642.0).

| Portrait | Portrait (light) | Browse |
| --- | --- | --- |
| <img src="screenshots/portrait-dark.png" width="260" alt="Eclipse, portrait, dark"> | <img src="screenshots/portrait-light.png" width="260" alt="Eclipse, portrait, light"> | <img src="screenshots/browse-dark.png" width="325" alt="Eclipse, browse view"> |

| Landscape | Tablet |
| --- | --- |
| <img src="screenshots/landscape-dark.png" width="511" alt="Eclipse, landscape, dark"> | <img src="screenshots/tablet-light.png" width="345" alt="Eclipse, tablet, light"> |

## Features

- Dark and light variants
- Gradient background on the playback screen
- Rounded corners and a drop shadow on the album art
- Pressed states for the transport buttons
- Inherits every screen size NewMoon 2.0 supports

## Layouts

19 in total, registered by aspect ratio:

- **Portrait:** 9:16, 9:18, 9:19.5, 9:20, 9:21, 9:22 · status-bar-hidden 9:16, 9:19.5 · tablet 12:16, 12:18
- **Landscape:** 16:9, 17:9, 19.5:9, 20:9, 21:9, 22:9, 23:9 · tablet 16:12, 18:12

## Install

1. Download a package from Releases: `Eclipse-Dark.fbskin` / `Eclipse-Light.fbskin`, or the `-zh` builds for a Chinese interface.
2. In foobar2000 mobile: Tools → Choose Skin → Browse for skin file…, then pick the file.
3. Tools → Choose Skin → **Eclipse Dark** / **Eclipse Light**.

Requires a foobar2000 mobile build with format 2 support (v1.5 or newer).

## Build

Python 3 and Pillow.

```
python generate.py        # writes build/{en,zh}/{dark,light}/
python pack.py [outdir]   # packs each theme into a .fbskin
```

`build/` holds the generated skins, two languages by two themes. To customize the skin, edit `src/` and `generate.py`; every visible word lives in the `STRINGS` table there, not in the layouts.

To see a layout change without repacking, I wrote a tool that previews the skin directly: [fb2km Skin Viewer](https://github.com/JiayuYangX/fb2km-skin-viewer). It is a Windows executable; it opens a skin folder or a `.fbskin`, renders the layouts the way the app does, can open audio files and a playlist so the labels show real values, and reloads when you save - no more packing and copying to the phone.

## Theming

Colors live in four constants at the top of `generate.py`:

```
PALETTE      text and panel colours, per theme
PAGE         page background gradient
SHADOW       album art drop shadow (alpha, blur, offset)
PLACEHOLDER  album art placeholder tint
```

The tokens `@artwork-frame@`, `@next-frame@`, `@info-frame-*@`, `@panel@` and
`@rule@` in the layouts are replaced per theme at build time.

## Status

Made with AI assistance - the layouts, the generator and this document. The skin is
finished rather than abandoned: it is not under active development, but reports of
something sitting in the wrong place are welcome.

## Licence

Based on NewMoon 2.0 (Copyright (c) 2024 TAOKA-Daiki) and released under its MIT
terms, including the non-commercial restriction. A copy of the licence ships
inside every skin package; see [LICENSE](LICENSE).

---
# Eclipse — foobar2000 移动版皮肤

提供深色与浅色两套主题，使用同一组源文件生成。基于 [NewMoon 2.0（TAOKA-Daiki）](https://hydrogenaudio.org/index.php?topic=125642.0)修改而成。

| 竖屏 | 竖屏（浅色） | 浏览视图 |
| --- | --- | --- |
| <img src="screenshots/portrait-dark.png" width="260" alt="Eclipse 竖屏（深色）"> | <img src="screenshots/portrait-light.png" width="260" alt="Eclipse 竖屏（浅色）"> | <img src="screenshots/browse-dark.png" width="325" alt="Eclipse 浏览视图"> |

| 横屏 | 平板 |
| --- | --- |
| <img src="screenshots/landscape-dark.png" width="511" alt="Eclipse 横屏（深色）"> | <img src="screenshots/tablet-light.png" width="345" alt="Eclipse 平板（浅色）"> |

## 特色

- 提供深浅双色版本
- 播放页渐变色背景
- 封面图圆角与投影
- 播放控制按钮按下效果
- 继承 NewMoon 2.0 全部分辨率支持

## 布局

共 19 种布局，按宽高比注册：

- **竖屏：** 9:16、9:18、9:19.5、9:20、9:21、9:22 · 无状态栏版 9:16、9:19.5 · 平板 12:16、12:18
- **横屏：** 16:9、17:9、19.5:9、20:9、21:9、22:9、23:9 · 平板 16:12、18:12

## 安装

1. 从 Release 下载：`Eclipse-Dark.fbskin` / `Eclipse-Light.fbskin`，或带 `-zh` 后缀的中文界面版。
2. 打开 foobar2000 移动版，Tools → Choose Skin → Browse for skin file... 导入皮肤文件。
3. Tools → Choose Skin → **Eclipse Dark** / **Eclipse Light**。

需要支持 format 2 的 foobar2000 移动版版本（v1.5 及以上）。

## 构建

需要 Python 3 和 Pillow。

```
python generate.py        # 生成 build/{en,zh}/{dark,light}/
python pack.py [输出目录]  # 每个主题打成一个 .fbskin
```

`build/` 是生成产物，按语言和主题各一份。要自定义皮肤请修改 `src/` 和 `generate.py`；界面上所有文字都在那里的 `STRINGS` 表里，不在布局文件中。

改完布局想看效果，我写了一个工具可以直接预览皮肤：[fb2km Skin Viewer](https://github.com/JiayuYangX/fb2km-skin-viewer)。它是一个 Windows 可执行文件，打开皮肤目录或 `.fbskin`，按 App 的方式渲染各布局，可以打开音频文件和播放列表让标签显示真实数据，保存后自动重载，省得反复打包拷到手机。

## 修改主题

颜色集中在 `generate.py` 顶部四个常量：

```
PALETTE      各主题的文字与面板颜色
PAGE         页面背景渐变
SHADOW       封面投影（透明度、模糊、下移）
PLACEHOLDER  封面占位图颜色
```

布局里的 `@artwork-frame@`、`@next-frame@`、`@info-frame-*@`、`@panel@`、`@rule@`
由构建时按主题替换。

## 状态

本皮肤（布局、生成脚本与本文档）由 AI 协助完成。它属于「已完成」而非「已弃坑」：
不再持续开发，但发现哪里摆错了仍欢迎反馈。

## 许可

基于 NewMoon 2.0（Copyright (c) 2024 TAOKA-Daiki），按其 MIT 条款（含非商业限制）发布，
许可证随每个皮肤包附带，见 [LICENSE](LICENSE)。

