# 图片尺寸修改工具 / Image Resizer

> 一个基于 **Python + PyQt5 + Pillow** 的批量图片尺寸修改桌面应用，支持中文与英文界面，提供预设尺寸（证件照、照片打印、社交媒体、海报、屏幕）与自定义尺寸，支持像素 / 厘米 / 毫米单位换算、保持宽高比、批量缩放、格式与质量控制、实时预览与导出。

A cross-platform desktop batch image resizer built with **Python + PyQt5 + Pillow**. It ships with both **Chinese and English** interfaces, offers preset sizes (ID photo, photo print, social media, poster, screen) plus custom sizes, unit conversion (px / cm / mm), aspect-ratio lock, batch resizing, format/quality control, live preview and export.

---

## 功能特性 / Features

- **双语言界面 / Bilingual UI**：中文 / English 一键切换，所有预设尺寸文本同步本地化。
- **预设尺寸库 / Preset Library**：证件照（1寸/2寸）、照片打印（5/6/7寸）、社交媒体（微信/微博头像与封面）、海报（A4/A3）、屏幕（手机/电脑）。
- **自定义尺寸 / Custom Size**：可输入宽高并选择 `px` / `cm` / `mm`，按 300 DPI 自动换算为像素。
- **保持宽高比 / Aspect Ratio Lock**：勾选后任意一边输入即联动计算另一边。
- **批量处理 / Batch Processing**：后台线程处理，进度条实时显示，不阻塞界面。
- **格式与质量 / Format & Quality**：输出 JPG / PNG / BMP 或保持原格式；JPEG 支持 1–100 质量调节。
- **实时预览 / Live Preview**：防抖刷新，输入尺寸即时预览缩放效果，可导出预览图。
- **透明图兼容 / Transparency Handling**：PNG 转 JPEG 时自动 RGBA→RGB，避免崩溃。

---

## 截图 / Screenshot

| 中文界面 / Chinese | English UI |
| --- | --- |
| 选择图片 → 选择预设/自定义尺寸 → 实时预览 → 开始处理 | Select Images → Preset/Custom Size → Live Preview → Start |

> 界面布局：左侧为文件操作、尺寸设置、输出设置与控制栏；右侧为实时预览区。
> Layout: left panel for files/size/output/controls; right panel for live preview.

---

## 下载与安装 / Download & Install

### 方式一：运行源码 / Run from Source（推荐用于开发）

要求 **Python 3.8+**。

```bash
# 1. 克隆仓库 / Clone the repository
git clone https://github.com/jnwjannajw/image-resizer.git
cd image-resizer

# 2. 创建并激活虚拟环境（可选）/ Create & activate a venv (optional)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. 安装依赖 / Install dependencies
pip install -r requirements.txt

# 4. 运行 / Run
python image_resizer.py                 # 中文界面 / Chinese
python image_resizer_en.py              # 英文界面 / English
# 或 / Or
python image_resizer.py --lang en
```

### 方式二：打包为可执行文件 / Build a Standalone Executable

使用 PyInstaller 打包为单文件 EXE（无需安装 Python 即可运行）。

```bash
# 中文版 / Chinese
pyinstaller image_resizer.spec

# 英文版 / English
pyinstaller image_resizer_en.spec
```

打包产物位于 `dist/` 目录：`ImageResizer.exe`（中文）、`ImageResizerEN.exe`（英文）。

Build artifacts are placed in `dist/`: `ImageResizer.exe` (Chinese) and `ImageResizerEN.exe` (English).

---

## 使用说明 / Usage

1. **选择图片 / Select Images**：点击「选择图片」可多选 JPG/JPEG/PNG/BMP。
2. **设置尺寸 / Set Size**：
   - 预设：选择分类（如「证件照」）→ 选择尺寸（如「1寸照 25x35mm」）。
   - 自定义：在「自定义尺寸」输入宽高并选择单位；输入后预设下拉框自动禁用（互斥）。
3. **保持宽高比 / Keep Ratio**：勾选后单边长联动；预览区实时更新。
4. **输出设置 / Output**：选择格式（原格式/JPG/PNG/BMP）与质量（JPEG）。
5. **开始处理 / Start**：选择输出目录 → 可自定义文件名前缀 → 后台批量处理并在完成时提示。

---

## 项目结构 / Project Structure

```
image-resizer/
├── image_resizer.py         # 主程序（中文入口，支持 --lang en）/ Main (Chinese entry, --lang en supported)
├── image_resizer_en.py      # 英文入口 / English entry
├── image_resizer.spec       # 中文版 PyInstaller 配置 / Chinese PyInstaller spec
├── image_resizer_en.spec    # 英文版 PyInstaller 配置 / English PyInstaller spec
├── requirements.txt         # 依赖锁定 / Pinned dependencies
├── down_arrow.png           # 下拉箭头资源 / ComboBox arrow asset
├── icon.ico                 # 应用图标 / App icon
├── installer.iss           # 中文 Inno Setup 脚本 / Chinese Inno Setup script
├── installer_en.iss        # 英文 Inno Setup 脚本 / English Inno Setup script
└── README.md               # 本文件 / This file
```

---

## 技术栈 / Tech Stack

| 模块 / Module | 用途 / Purpose |
| --- | --- |
| **PyQt5** | 桌面 GUI（主窗口、下拉框、线程、定时器、文件对话框） |
| **Pillow (PIL)** | 图像读取、缩放（LANCZOS）、格式转换与保存 |
| **PyInstaller** | 单文件可执行打包 |
| **Inno Setup** | Windows 安装包生成 |

---

## 常见问题 / FAQ

**Q：PNG 转 JPG 为什么会失败？**
A：旧版本未处理透明通道。当前版本在保存 JPEG 前自动将 RGBA/P 模式转为 RGB，已修复。

**Q: Why does PNG→JPG fail?**
A: Older builds did not handle the alpha channel. The current version converts RGBA/P to RGB before saving JPEG.

**Q：为什么要删除安装版，改用源码/便携版发布？**
A：安装版依赖特定环境，便携 EXE 与源码更便于跨机器分发与 GitHub 发布。

---

## 许可 / License

本项目基于 MIT License 发布。The project is released under the MIT License.

---

## 贡献 / Contributing

欢迎提交 Issue 与 Pull Request。Please feel free to open issues and pull requests.
