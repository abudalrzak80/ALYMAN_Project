#!/usr/bin/env bash
# ===== Build ALYMAN Service Tool (Linux/macOS binary) =====
# NOTE: To produce a Windows .exe, run build.bat on Windows.
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
python3 -m pip install pyinstaller
python3 -m PyInstaller --noconfirm alyman.spec
echo
echo "Done. Binary at: dist/ALYMAN_Service_Tool"
echo "Place adb/fastboot in a 'platform-tools' folder next to it, or on PATH."
