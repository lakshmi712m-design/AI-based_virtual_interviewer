@echo off
echo ========================================
echo   Starting Interview Tool on Windows
echo ========================================

echo.
echo Activating virtual environment...
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found
    echo Please run setup-windows.bat first
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo.
echo Starting application...
python run-windows.py

echo.
echo Application stopped
pause