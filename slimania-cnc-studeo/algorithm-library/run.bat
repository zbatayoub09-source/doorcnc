@echo off
title Ayoub CNC - Prompt to DXF
cd /d "%~dp0"
echo ==========================================
echo   AYOUB CNC - PROMPT TO DXF (ASPIRE R12)
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.10+ and enable Add Python to PATH.
  pause
  exit /b 1
)
py generate.py
echo.
echo DXF and separate SVG preview are in the output folder.
pause
