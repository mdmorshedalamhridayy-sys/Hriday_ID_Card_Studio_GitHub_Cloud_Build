@echo off
setlocal
py -3.8 -m pip install --upgrade pip
py -3.8 -m pip install -r requirements.txt
py -3.8 -m PyInstaller --noconfirm --clean --windowed --name HridayIDCardStudio --onedir main.py
echo.
echo Build complete. Install Inno Setup 6 and compile installer.iss
pause
