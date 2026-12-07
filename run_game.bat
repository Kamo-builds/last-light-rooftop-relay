@echo off
setlocal
cd /d "%~dp0"
python main.py
if errorlevel 1 (
  echo.
  echo Launch failed. Run this file from your activated lastlight terminal.
  pause
)
