@echo off
echo ========================================
echo   Interview Tool - Windows Setup
echo ========================================

echo.
echo 1. Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)
python --version

echo.
echo 2. Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

echo.
echo 3. Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo 4. Upgrading pip...
python -m pip install --upgrade pip

echo.
echo 5. Installing dependencies...
pip install -r requirements-windows.txt

echo.
echo 6. Creating necessary directories...
if not exist "uploads" mkdir uploads
if not exist "recordings" mkdir recordings

echo.
echo 7. Initializing database...
python -c "from backend.config.database_sqlite import init_db; init_db(); print('Database initialized successfully')"

echo.
echo ========================================
echo   Setup completed successfully!
echo ========================================
echo.
echo To run the application:
echo   1. Activate virtual environment: venv\Scripts\activate.bat
echo   2. Run the application: python run-windows.py
echo.
echo Or simply double-click 'start-windows.bat'
echo.
pause