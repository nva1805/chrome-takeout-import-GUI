@echo off
REM Chay GUI de import Takeout vao Chrome

echo Starting GUI...
echo.

python gui.py

if errorlevel 1 (
    echo.
    echo ERROR: Cannot run GUI
    echo Please check if Python is installed correctly
    pause
)
