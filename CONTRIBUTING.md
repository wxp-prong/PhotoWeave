# Development

Use a Python 3.13 virtual environment as described in the README. From the project root in PowerShell run

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m unittest discover -v
```

The default suite skips GPU tests. On a machine with desktop OpenGL set `$env:SHIYING_GPU='1'` and rerun the tests. This encodes and decodes a temporary 61-frame clip and compares its endpoints against the generated images. Also set `$env:SHIYING_PREVIEW='1'` to save the synthetic test sheet as `test-preview.png` in the working directory. This does not overwrite the README demo.

To replace the public demo, update `docs/preview.webp` and `docs/preview.png`, then check both README captions and the source credits in THIRD_PARTY.md.

## How it works

- `shiying/gui.py` owns the Tk window, preview, selection state and export cancellation.
- `photos.py` applies EXIF orientation and framing. `mosaic.py` matches mean RGB colors in batches with deterministic variation and assigns alternating row offsets.
- `renderer.py` uploads the instance buffer and textures. The GLSL files in `shiying/shaders` control trajectory, focus timing, color and final blending.
- `video.py` streams RGB frames to FFmpeg. The UI replaces the chosen output only after a successful encode.

## Windows build

Run `.\.venv\Scripts\python.exe -m PyInstaller PhotoWeave.spec`. Keep `dist/PhotoWeave/PhotoWeave.exe` together with its `_internal` folder. Test on a clean desktop using the example files. Check preview, cancel, export and playback. Review [third-party components](THIRD_PARTY.md) before distributing the bundle.

Submit small changes with tests. Use generated images for bug reports and remove private paths or photos from logs and screenshots.
