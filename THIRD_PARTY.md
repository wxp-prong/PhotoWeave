# Third-party components

The repository contains source and a preview of a rendered photo mosaic. Its MIT license covers the project’s own work. The following components are installed separately. Version pins are in requirements.txt and requirements-dev.txt.

| Component | Role | License metadata or reference |
| --- | --- | --- |
| [Python](https://www.python.org/) and Tcl/Tk | Runtime and GUI | PSF and included license notices |
| [NumPy](https://numpy.org/) | Matching and layout | BSD-3-Clause and bundled notices |
| [pillow-heif](https://github.com/bigcat88/pillow_heif) | HEIC / HEIF loading | BSD-3-Clause for the binding. Check bundled libheif, libde265, x265 and runtime licenses separately before binary distribution. |
| [Pillow](https://python-pillow.org/) | Image processing | MIT-CMU |
| [ModernGL](https://github.com/moderngl/moderngl) and [glcontext](https://github.com/moderngl/glcontext) | GPU rendering | MIT |
| [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) | Encoder wrapper | BSD-2-Clause |
| [PyInstaller](https://pyinstaller.org/) | Windows build | GPL with bootloader exception |
| [Ruff](https://github.com/astral-sh/ruff) | Development checks | MIT |

## Preview

The README animation and stills are derived from the same video. The portrait comes from [Unsplash](https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=1920). The opening [landscape](https://picsum.photos/id/10/info) and tiles were obtained through [Lorem Picsum](https://picsum.photos/). The source photos are not included as individual files or offered under the code license. The offline tutorial uses separate procedural illustrations.

## Binary distribution

The local PyInstaller recipe collects imageio-ffmpeg, including the FFmpeg executable supplied by the Windows wheel. PhotoWeave requests libx264. The wrapper license does not describe that executable. Before publishing a binary, inspect the exact bundled build with `ffmpeg -version`, `ffmpeg -buildconf` and `ffmpeg -L`, collect all required notices and review corresponding source requirements for the shipped components. See [FFmpeg licensing](https://ffmpeg.org/legal.html) and [x264](https://www.videolan.org/developers/x264.html). This source repository does not provide a reviewed binary release.
