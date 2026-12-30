# PhotoWeave · Photo mosaic animation

[中文](README.md) · [Development](CONTRIBUTING.md) · [Dependencies](THIRD_PARTY.md)

Start on one photo, pull back into a wall of pictures, then watch alternating rows slide into place around a focus point. A second image fills the frame at the end. PhotoWeave is a Windows desktop app with a Chinese interface. It processes images locally.

![Opening, wall, assembly and final frame](docs/preview.webp)

This scaled preview shows a 12.67-second pullback from a lakeside forest into a wall of photos that assemble into a portrait. [Four key frames](docs/preview.png) · [Photo sources](THIRD_PARTY.md#preview)

The quick start uses a separate set of 96 generated landscape tiles for offline practice. You can substitute your own photos.

## Quick start

Use Windows x64, Python 3.13 with Tcl/Tk, and an OpenGL 3.3 driver. Tested on Windows 11 with a Radeon 780M. From the repository root in PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe examples\generate.py
.\.venv\Scripts\python.exe -m shiying
```

1. Under 开场 select `examples/generated/opening.png`.
2. Under 照片墙 choose 选文件夹 and select `examples/generated/tiles`.
3. Under 结尾 select `examples/generated/target.png`. Use distinct opening and closing files.
4. Click 生成预览 to preview. Jump to 结尾 and click the subject to set the focus. Press 播放 to play. Regenerate after changing parameters.
5. Click 导出 MP4 to save a silent 16:9 H.264 video. Choose 720p or 1080p and 24–60 fps.

All three inputs accept HEIC / HEIF (primary still image), JPEG, PNG, WebP, BMP and TIFF. Reinstall dependencies after upgrading the source or replace the complete application folder if using a packaged build.

Controls from top to bottom set grid width, travel distance, tile texture, vertical crop, duration, resolution and frame rate. The default grid has 7,225 positions. The app samples up to 512 unique file paths from one folder level, excludes the opening and closing paths, skips unreadable tiles and reuses tiles. Reduce the collection size if GPU texture allocation fails.

The original code uses the [MIT license](LICENSE). Review [third-party components](THIRD_PARTY.md) before distributing binaries.
