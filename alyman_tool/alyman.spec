# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for ALYMAN Service Tool.

Build:
    pip install pyinstaller
    pyinstaller alyman.spec

Produces a single-file, windowed executable in dist/:
    Windows -> dist/ALYMAN_Service_Tool.exe
    Linux   -> dist/ALYMAN_Service_Tool
    macOS   -> dist/ALYMAN_Service_Tool

NOTE: PyInstaller builds for the OS it runs on. To get a Windows .exe,
run this on Windows (or under Wine). Put the platform-tools (adb/fastboot)
next to the produced executable, or keep them on the system PATH.
"""
import sys
from pathlib import Path

block_cipher = None

icon_file = "assets/app.ico"
if not Path(icon_file).exists():
    icon_file = None

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[],
    datas=[("assets/app.ico", "assets")] if Path("assets/app.ico").exists() else [],
    hiddenimports=["serial.tools.list_ports"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter", "matplotlib", "numpy", "PIL"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="ALYMAN_Service_Tool",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,           # windowed GUI app (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_file,
)
