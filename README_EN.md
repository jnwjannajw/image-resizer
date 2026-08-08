# Image Resizer

> A batch image resizer desktop app built with **Python + PyQt5 + Pillow**.
> Provides bilingual (Chinese / English) UI, preset sizes, custom sizes, unit
> conversion, aspect-ratio lock, batch resizing, format/quality control, live
> preview and export.

---

## Features

- **Bilingual UI** – Chinese / English with fully localized preset labels.
- **Preset Library** – ID photo (1"/2"), photo print (5"/6"/7"), social media
  (WeChat/Weibo avatars & covers), poster (A4/A3), screen (phone/PC).
- **Custom Size** – enter width/height in `px` / `cm` / `mm` (auto-converted at 300 DPI).
- **Aspect Ratio Lock** – typing one dimension auto-computes the other.
- **Batch Processing** – background thread with live progress bar (UI stays responsive).
- **Format & Quality** – output JPG / PNG / BMP or keep original; JPEG quality 1–100.
- **Live Preview** – debounced preview refresh; export preview image.
- **Transparency Handling** – RGBA→RGB auto-conversion when saving JPEG (no crash).

---

## Download & Install

### Option A: Run from Source (recommended for development)

Requires **Python 3.8+**.

```bash
git clone https://github.com/jnwjannajw/image-resizer.git
cd image-resizer

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

python image_resizer.py           # Chinese UI
python image_resizer_en.py        # English UI
# or
python image_resizer.py --lang en
```

### Option B: Build a Standalone Executable

```bash
pyinstaller image_resizer.spec      # -> dist/ImageResizer.exe  (Chinese)
pyinstaller image_resizer_en.spec   # -> dist/ImageResizerEN.exe (English)
```

---

## Usage

1. **Select Images** – click "Select Images" to choose multiple JPG/JPEG/PNG/BMP files.
2. **Set Size** – pick a category then a preset, or enter custom width/height with a unit.
3. **Keep Ratio** – check to auto-link the other dimension; preview updates live.
4. **Output** – choose format (original/JPG/PNG/BMP) and JPEG quality.
5. **Start** – pick an output folder, optionally a filename prefix, then batch process.

---

## Project Structure

```
image-resizer/
├── image_resizer.py         # Main (Chinese entry, supports --lang en)
├── image_resizer_en.py      # English entry
├── image_resizer.spec       # Chinese PyInstaller spec
├── image_resizer_en.spec    # English PyInstaller spec
├── requirements.txt         # Pinned dependencies
├── down_arrow.png           # ComboBox arrow asset
├── icon.ico                 # App icon
├── installer.iss           # Chinese Inno Setup script
├── installer_en.iss        # English Inno Setup script
└── README.md / README_EN.md # Docs
```

---

## Tech Stack

| Module | Purpose |
| --- | --- |
| **PyQt5** | Desktop GUI (window, combo boxes, thread, timer, dialogs) |
| **Pillow (PIL)** | Image read, LANCZOS resize, format conversion & save |
| **PyInstaller** | Single-file executable packaging |
| **Inno Setup** | Windows installer generation |

---

## FAQ

**Q: Why does PNG→JPG fail?**
A: Older builds did not handle the alpha channel. The current version converts
RGBA/P to RGB before saving JPEG.

---

## License

Released under the MIT License.
