@echo off
REM ===== Build ALYMAN Service Tool into a Windows .exe =====
cd /d "%~dp0"
where python >nul 2>nul || (echo Python not found. Install Python 3.10+ first. & pause & exit /b 1)

echo Installing build dependencies...
python -m pip install -r requirements.txt
python -m pip install pyinstaller

echo Building executable...
python -m PyInstaller --noconfirm alyman.spec

echo.
echo ============================================================
echo  Done. Your app is at:  dist\ALYMAN_Service_Tool.exe
echo  Put adb.exe / fastboot.exe (and their DLLs) either in a
echo  "platform-tools" folder next to the .exe, or on PATH.
echo ============================================================
pause
