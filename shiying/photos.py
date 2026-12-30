"""Decode, orient and crop input files before allocating GPU textures."""

import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()

EXTENSIONS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".tif",
    ".tiff",
    ".heic",
    ".heif",
)
IMAGE_PATTERN = " ".join("*" + suffix for suffix in EXTENSIONS)
MAX_TILES = 512


def folder_images(folder):
    return sorted(
        p for p in folder.iterdir() if p.suffix.lower() in EXTENSIONS and p.is_file()
    )


def fit(path, size, y=0.5):
    with Image.open(path) as im:
        im.draft("RGB", (size[0] * 2, size[1] * 2))
        return ImageOps.fit(
            ImageOps.exif_transpose(im).convert("RGB"), size, centering=(0.5, y)
        )


def load(files, first, last, crop, report):
    if first == last:
        raise ValueError("开场与结尾请使用不同文件。")
    files = sorted(set(files) - {first, last})
    if not files:
        raise ValueError("请添加开场和结尾以外的小照片。")
    if len(files) > MAX_TILES:
        files = [files[i] for i in np.linspace(0, len(files) - 1, MAX_TILES, dtype=int)]
    photos = []
    for i, file in enumerate(files):
        if i % 8 == 0:
            report(f"正在读取照片  {i + 1} / {len(files)}")
        try:
            photos.append(fit(file, (320, 180)))
        except (OSError, ValueError, EOFError, SyntaxError):
            continue
    if not photos:
        raise ValueError("找不到能读取的小照片。")
    return photos, fit(first, (1920, 1080)), fit(last, (1920, 1080), crop)
