@echo off
title Ayoub CNC - Slimania DXF Generator
cd /d "%~dp0"
echo ==========================================
echo   AYOUB CNC - SLIMANIA DXF GENERATOR
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Install Python 3.10+ and enable Add Python to PATH.
  pause
  exit /b 1
)
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install required Python package.
  pause
  exit /b 1
)
py generate.py
echo.
echo Your DXF files are saved in the output folder.
pause
