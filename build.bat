@echo off
chcp 65001 >nul
echo ==========================================
echo   YT Audio Extractor - Build Script
echo ==========================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en el PATH.
    pause
    exit /b 1
)

REM Verificar PyInstaller
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Instalando PyInstaller...
    pip install pyinstaller
)

echo [INFO] Compilando ejecutable...
pyinstaller --onefile --windowed --version-file version_info.txt yt_audio_extractor.py --name YT_Audio_Extractor --clean

if errorlevel 1 (
    echo [ERROR] La compilacion fallo.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo   Compilacion exitosa!
echo   Ejecutable: dist\YT_Audio_Extractor.exe
echo ==========================================
echo.
echo [NOTA] Asegurate de tener yt-dlp.exe en una de estas ubicaciones:
echo        - C:\Program Files\YT-DLP\yt-dlp.exe  (ya lo tienes)
echo        - En el PATH del sistema
echo        - En la misma carpeta que el ejecutable
echo.
pause
