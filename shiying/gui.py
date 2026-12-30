"""Tk front end. Importing this module does not create a window."""

import datetime
import gc
import os
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog as fd
from tkinter import messagebox, ttk

import moderngl as gl
from PIL import Image, ImageTk

from .photos import IMAGE_PATTERN, MAX_TILES, folder_images, load
from .renderer import TIMELINE_SECONDS, build
from .video import encoder


def main():
    root = tk.Tk()
    root.title("拾影 · PhotoWeave   /   照片汇聚工作室")
    bg = "#10151e"
    panel = "#1b2330"
    ink = "#edf3fc"
    mint = "#79e4c7"
    dim = "#aab9ce"
    root.configure(bg=bg)
    root.option_add("*Font", ("Microsoft YaHei UI", 10))
    dest = Path.home() / "Videos"
    if not dest.is_dir():
        dest = Path.home()
    files = []
    first = last = None
    assets = render = ctx = None
    playing = busy = cancel = False
    start = 0

    def label(parent, s, color=ink, size=10):
        return tk.Label(
            parent,
            text=s,
            bg=parent["bg"],
            fg=color,
            font=("Microsoft YaHei UI", size),
            anchor="w",
        )

    def btn(parent, s, fn, accent=False):
        return tk.Button(
            parent,
            text=s,
            command=fn,
            relief="flat",
            bd=0,
            pady=6,
            padx=12,
            bg=mint if accent else "#303e53",
            fg=bg if accent else ink,
            activebackground="#a6f1dd",
            activeforeground=bg,
            cursor="hand2",
        )

    side = tk.Frame(root, bg=panel, padx=18, pady=14)
    side.pack(side="left", fill="y")
    main = tk.Frame(root, bg=bg, padx=20, pady=16)
    main.pack(side="left", expand=True, fill="both")
    label(side, "拾影 · PhotoWeave", mint, 16).pack(fill="x", pady=(0, 12))
    label(main, "动画预览     ·     16 : 9", ink, 14).pack(fill="x", pady=(0, 12))
    view = tk.Label(
        main,
        bg="#070c14",
        fg=dim,
        text="选择三组素材后，点击「生成预览」",
        font=("Microsoft YaHei UI", 13),
    )
    box = tk.Frame(main, width=672, height=378, bg=bg)
    box.pack()
    box.pack_propagate(False)
    view.pack(fill="both", expand=True)
    status = label(
        main,
        "支持 HEIC、HEIF、JPG、PNG、WEBP、BMP、TIFF。最多抽取 512 张小照片。",
        dim,
        9,
    )

    def report(s):
        status.config(text=s)
        root.update_idletasks()

    def invalidate(*args):
        nonlocal render, playing
        if busy:
            return
        playing = False
        render = None
        play.config(text="播放")
        view.config(image="", text="点击「生成预览」更新画面")
        view.image = None

    def choose(k):
        nonlocal first, last, files, assets
        if busy:
            return
        opts = {"filetypes": [("图片", IMAGE_PATTERN)]}
        if k == 3:
            folder = fd.askdirectory()
            if not folder:
                return
            chosen = folder_images(Path(folder))
            if not chosen:
                messagebox.showinfo(
                    "拾影", "这个文件夹中没有支持的图片，请选择直接存放照片的文件夹。"
                )
                return
        elif k == 1:
            chosen = list(map(Path, fd.askopenfilenames(**opts)))
        else:
            f = fd.askopenfilename(**opts)
            if not f:
                return
            chosen = Path(f)
        if not chosen:
            return
        if k in (1, 3):
            files = chosen
        elif k == 0:
            first = chosen
        else:
            last = chosen
        update_names()
        assets = None
        invalidate()

    def update_names():
        for b, s in zip(
            picks,
            [
                first.name if first else "选择开场照片",
                f"小照片  ·  {len(files)} 张" if files else "多选小照片",
                last.name if last else "选择最终肖像",
            ],
        ):
            b.config(text=s if len(s) < 19 else s[:9] + "…" + s[-7:])

    picks = []
    for i, title in enumerate(["01    开场", "02    照片墙", "03    结尾"]):
        label(side, title, dim, 9).pack(fill="x", pady=(3, 3))
        row = tk.Frame(side, bg=panel)
        row.pack(fill="x")
        b = btn(row, "", lambda i=i: choose(i))
        b.pack(side="left", expand=True, fill="x")
        picks.append(b)
        if i == 1:
            btn(row, "选文件夹", lambda: choose(3)).pack(side="left", padx=(5, 0))
    update_names()
    settings = []

    def field(name, choices, default):
        row = tk.Frame(side, bg=panel)
        row.pack(fill="x", pady=4)
        label(row, name).pack(side="left")
        b = ttk.Combobox(row, values=choices, state="readonly", width=13)
        b.set(default)
        b.pack(side="right")
        settings.append(b)
        b.bind("<<ComboboxSelected>>", invalidate)
        return b

    label(side, "动画与输出", mint, 11).pack(fill="x", pady=(11, 2))
    grid = field("每行照片数", [45, 65, 85, 105, 125], 85)
    strength = field("汇聚幅度 (%)", [40, 60, 80, 100, 120, 140], 100)
    detail = field("小照片纹理 (%)", [20, 40, 59, 75, 95], 59)
    crop = field(
        "肖像裁剪位置 (%)", [0, 15, 25, 35, 40, 45, 50, 55, 60, 65, 75, 85, 100], 40
    )
    duration = field("时长 (秒)", [6, 8, 10, 12.67, 15, 18, 20, 25, 30], 12.67)
    height = field("分辨率", ["1280 × 720", "1920 × 1080"], "1920 × 1080")
    fps = field("帧率", [24, 25, 30, 50, 60], 30)
    focus = (0.047, -0.047)

    def release():
        nonlocal render
        render = None
        gc.collect()
        if ctx:
            ctx.gc()

    def prepare(w, h):
        nonlocal ctx, render, assets
        if not first or not last or not files:
            raise ValueError("请先选择开场照片、小照片和最终肖像。")
        if first == last:
            raise ValueError("开场与结尾请使用不同文件。")
        release()
        if ctx is None:
            ctx = gl.create_standalone_context()
            ctx.gc_mode = "auto"
        key = (first, last, tuple(files), crop.get())
        if not assets or key != assets[0]:
            assets = (key, load(files, first, last, float(crop.get()) / 100, report))
        render = build(
            ctx,
            assets[1],
            int(grid.get()),
            float(strength.get()) / 100,
            float(detail.get()) / 100,
            focus,
            w,
            h,
        )
        total = len(set(files) - {first, last})
        loaded = len(assets[1][0])
        failed = min(MAX_TILES, total) - loaded
        summary = f"已载入 {loaded} 张小照片 · 读取失败 {failed} 张 · 已排除首尾文件"
        if total > MAX_TILES:
            summary += f" · 从 {total} 张中抽取 {MAX_TILES} 张"
        report(summary)

    def lock(on):
        nonlocal busy, playing
        busy = on
        playing = False
        play.config(text="播放")
        for b in settings:
            b.config(state="disabled" if on else "readonly")
        for b in [preview, play, save, *picks, reset]:
            b.config(state="disabled" if on else "normal")
        timeline.config(state="disabled" if on else "normal")

    def error(e):
        report("未完成，请检查素材与输出路径。")
        messagebox.showerror("拾影", str(e))

    def preview_now():
        if busy:
            return
        lock(True)
        try:
            prepare(672, 378)
        except Exception as e:
            error(e)
        finally:
            lock(False)
        show()

    def show(*args):
        if busy:
            return
        u = timeline.get() / 1000
        stamp.config(
            text=f"{u * float(duration.get()):05.2f}  /  {float(duration.get()):05.2f} s"
        )
        if render:
            img = ImageTk.PhotoImage(
                Image.frombytes("RGB", (672, 378), render(u * TIMELINE_SECONDS))
            )
            view.config(image=img, text="")
            view.image = img

    def locate(e):
        nonlocal focus
        if busy or not render:
            return
        focus = (e.x / 672 - 0.5, e.y / 378 - 0.5)
        preview_now()

    view.bind("<Button-1>", locate)

    def tick():
        if playing:
            u = (time.perf_counter() - start) / float(duration.get())
            timeline.set(min(1000, round(u * 1000)))
            if u >= 1:
                toggle()
            else:
                root.after(30, tick)

    def toggle():
        nonlocal playing, start
        if busy:
            return
        if not render:
            preview_now()
        if not render:
            return
        playing = not playing
        play.config(text="暂停" if playing else "播放")
        if playing:
            start = time.perf_counter() - (timeline.get() % 1000) / 1000 * float(
                duration.get()
            )
            tick()

    def jump(v):
        if busy:
            return
        if playing:
            toggle()
        timeline.set(v)
        show()

    def defaults():
        nonlocal focus
        if busy:
            return
        for b, v in zip(settings, [85, 100, 59, 40, 12.67, "1920 × 1080", 30]):
            b.set(v)
        focus = (0.047, -0.047)
        invalidate()
        jump(0)

    reset = btn(side, "恢复默认参数", defaults)
    reset.pack(fill="x", pady=(9, 0))
    timeline = tk.Scale(
        main,
        from_=0,
        to=1000,
        showvalue=False,
        orient="horizontal",
        command=show,
        bg=bg,
        troughcolor="#344055",
        activebackground=mint,
        highlightthickness=0,
        bd=0,
        sliderlength=13,
    )
    timeline.pack(fill="x", pady=(12, 6))
    timeline.bind("<Button-1>", lambda e: toggle() if playing else None)
    row = tk.Frame(main, bg=bg)
    row.pack(fill="x")
    preview = btn(row, "生成预览", preview_now, True)
    preview.pack(side="left")
    play = btn(row, "播放", toggle)
    play.pack(side="left", padx=6)
    for s, v in [("开场", 0), ("汇聚", 665), ("结尾", 1000)]:
        btn(row, s, lambda v=v: jump(v)).pack(side="left", padx=2)
    stamp = label(row, "00.00  /  12.67 s", mint)
    stamp.pack(side="right")
    label(
        main,
        "定位人脸   ·   预览后点「结尾」，再点击脸部中心设置汇聚位置。裁剪位置从顶部 0% 到底部 100%。",
        dim,
        9,
    ).pack(fill="x", pady=(11, 5))
    status.pack(fill="x")
    bar = ttk.Progressbar(main, maximum=100)
    bar.pack(fill="x", pady=10)
    actions = tk.Frame(main, bg=bg)
    actions.pack(fill="x")

    def stop():
        nonlocal cancel
        cancel = True

    def export(target=None):
        nonlocal cancel, dest
        if busy:
            return
        if not target:
            f = fd.asksaveasfilename(
                initialdir=str(dest),
                initialfile=datetime.datetime.now().strftime("拾影-%Y%m%d-%H%M%S.mp4"),
                defaultextension=".mp4",
                filetypes=[("MP4", "*.mp4")],
            )
            if not f:
                return
            target = Path(f)
        if target.suffix.lower() != ".mp4":
            return messagebox.showerror("拾影", "文件名请以 .mp4 结尾")
        dest = target.parent
        tmp = target.with_name(f".shiying-{time.time_ns()}.mp4")
        lock(True)
        cancel = False
        abort.config(state="normal")
        bar["value"] = 0
        proc = None
        try:
            h = int(height.get().split()[-1])
            w = h * 16 // 9
            rate = int(fps.get())
            count = round(rate * float(duration.get()))
            prepare(w, h)
            proc = encoder(tmp, w, h, rate)
            for j in range(count):
                if j % 3 == 0:
                    report(f"正在导出    {j + 1} / {count} 帧")
                    bar["value"] = 100 * j / count
                    root.update()
                if cancel:
                    break
                proc.stdin.write(render(j / (count - 1) * TIMELINE_SECONDS))
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("编码失败，请检查输出目录权限和磁盘空间。")
            if cancel:
                report("已取消导出")
                bar["value"] = 0
            else:
                tmp.replace(target)
                bar["value"] = 100
                report("已保存   " + target.name)
                openfolder.config(state="normal")
        except Exception as e:
            error(e)
        finally:
            if proc and proc.poll() is None:
                proc.kill()
                proc.wait()
            if tmp.exists():
                tmp.unlink(missing_ok=True)
            release()
            lock(False)
            abort.config(state="disabled")

    save = btn(actions, "导出 MP4…", export, True)
    save.pack(side="right")
    abort = btn(actions, "取消导出", stop)
    abort.pack(side="right", padx=8)
    abort.config(state="disabled")
    openfolder = btn(actions, "打开输出目录", lambda: os.startfile(dest))
    openfolder.pack(side="left")
    root.protocol("WM_DELETE_WINDOW", lambda: stop() if busy else root.destroy())
    root.resizable(False, False)
    root.mainloop()
