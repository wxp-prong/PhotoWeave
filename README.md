# 拾影 · PhotoWeave

[English](README.en.md) · [开发与测试](CONTRIBUTING.md) · [第三方组件](THIRD_PARTY.md)

从一张照片开始，镜头持续拉远。小照片成排交错移动，先拼出主体，再填满背景，最后过渡到另一张高清图片。拾影是一个在 Windows 本机运行的中文桌面工具，适合制作相册片头、毕业纪念和活动回顾短片。

![开场、照片墙、汇聚、高清结尾四个阶段](docs/preview.webp)

上图为 12.67 秒成片的缩小预览。镜头从湖畔森林拉远，照片从两侧交错滑入，拼成人物肖像。[查看四个关键帧](docs/preview.png) · [素材来源](THIRD_PARTY.md#preview)

应用在本地处理照片。下方教程使用[脚本生成的山景练习素材](examples/generate.py)，可换成自己的照片。

## 在 Windows 上启动

已在 Windows 11 x64、Python 3.13 和 AMD Radeon 780M 上测试。请使用带 Tcl/Tk 的 64 位 Python 3.13 和支持 OpenGL 3.3 的显卡驱动。首次安装需要联网。在项目根目录打开 PowerShell 运行

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe examples\generate.py
.\.venv\Scripts\python.exe -m shiying
```

已有照片时可跳过第三条命令。安装完成后只需运行最后一条。程序会通过 imageio-ffmpeg 调用本地编码器。

## 做第一条短片

1. 在「开场」中选择 `examples/generated/opening.png`。
2. 在「照片墙」中点击「选文件夹」，选择 `examples/generated/tiles`。也可以多选自己的图片。
3. 在「结尾」中选择 `examples/generated/target.png`。开场和结尾要用不同文件。
4. 点「生成预览」，拖动时间轴。点「结尾」后在画面里点击想先拼合的位置。使用肖像时可以点两眼之间。
5. 点「播放」检查运动。修改参数后重新生成预览。点「导出 MP4」选择输出位置。

## 调整画面

| 控件 | 默认值 | 效果 |
| --- | --- | --- |
| 每行照片数 | 85 | 85 × 85 个位置。调小后更容易看清小照片 |
| 汇聚幅度 | 100% | 控制左右移动距离。调低会让画面更平稳 |
| 小照片纹理 | 59% | 调高可保留更多小照片细节，调低可突出主体 |
| 肖像裁剪位置 | 40% | 竖图转横屏时选择取景高度，0% 靠上、100% 靠下 |
| 时长 | 12.67 秒 | 在 6 至 30 秒的预设中选择，保持相同的动画顺序 |
| 输出 | 1080p / 30 fps | 可选 720p 或 1080p，24、25、30、50、60 fps |

## 限制与排查

- 开场、小照片和结尾均支持 HEIC / HEIF、JPG / JPEG、PNG、WebP、BMP 和 TIFF。多图 HEIF 仅读取主图。旧版源码用户需重新安装依赖，旧版 EXE 需要换用新版程序文件夹。

- 目前仅支持 16:9、无声 H.264 MP4。界面为中文。其他系统未验证。
- 文件夹只读取第一层。按文件路径去重并排除首尾文件，最多按排序均匀抽取 512 张。小图可重复使用，无法读取的小图会跳过。不同路径下的同一内容不会自动识别。
- 图片会裁剪成横屏。建议保留原片，先用少量 JPG 或 PNG 测试。若显存不足或纹理层数超限，减少导入数量并改用 720p。
- 预览报 OpenGL 上下文错误时，检查显卡驱动及当前桌面会话是否支持 OpenGL 3.3。编码失败时检查输出目录权限和可用空间。
- [MIT](LICENSE) 适用于本项目原创代码。发布打包程序前请阅读[组件清单](THIRD_PARTY.md)。
