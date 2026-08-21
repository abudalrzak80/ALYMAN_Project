@echo off
REM ALYMAN Service Tool launcher for Windows
cd /d "%~dp0"
where python >nul 2>nul || (echo Python not found. Install Python 3.10+ first. & pause & exit /b 1)
python -m pip install -r requirements.txt
python main.py
pause
