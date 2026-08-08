# -*- mode: python ; coding: utf-8 -*-
# 英文版打包配置（用于 GitHub 发布版本），入口为 image_resizer_en.py

a = Analysis(
    ['image_resizer_en.py'],
    pathex=[],
    binaries=[],
    datas=[('down_arrow.png', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    exclude_binaries=False,
    name='ImageResizerEN',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
