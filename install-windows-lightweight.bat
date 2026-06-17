@echo off
echo 🚀 Installing Interview Tool (Windows - Lightweight Version)
echo This version provides scoring without heavy AI dependencies
echo.

echo 📦 Installing Python dependencies...
pip install -r requirements-lightweight.txt

echo.
echo ✅ Installation complete!
echo.
echo 💡 If you want full AI analysis (DeepFace, Whisper), run:
echo    pip install -r requirements.txt
echo.
echo    But the lightweight version provides scoring that works reliably on Windows!
echo.
pause