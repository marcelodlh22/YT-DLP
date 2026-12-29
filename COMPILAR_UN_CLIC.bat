@echo off
chcp 65001 >nul
title YT Audio Extractor - Compilador Automatico
color 0B
cls

echo.
echo  ============================================
echo   YT Audio Extractor - Compilador Automatico
echo  ============================================
echo.

:: Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [X] ERROR: Python no esta instalado o no esta en el PATH.
    echo.
    echo  Descarga Python desde: https://www.python.org/downloads/
    echo  IMPORTANTE: Marca "Add Python to PATH" durante la instalacion.
    echo.
    pause
    exit /b 1
)

echo  [OK] Python detectado.
python --version

:: Verificar e instalar PyInstaller
echo.
echo  [INFO] Verificando PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Instalando PyInstaller (puede tardar un minuto)...
    pip install pyinstaller
    if errorlevel 1 (
        echo  [X] ERROR: No se pudo instalar PyInstaller.
        pause
        exit /b 1
    )
) else (
    echo  [OK] PyInstaller ya esta instalado.
)

:: Verificar yt-dlp
echo.
echo  [INFO] Verificando yt-dlp...
set "YTDLP_FOUND=0"
if exist "C:\Program Files\YT-DLP\yt-dlp.exe" set "YTDLP_FOUND=1"
if exist "C:\Program Files (x86)\YT-DLP\yt-dlp.exe" set "YTDLP_FOUND=1"
if exist "C:\YT-DLP\yt-dlp.exe" set "YTDLP_FOUND=1"
python -c "import shutil; print('found' if shutil.which('yt-dlp') else 'not')" 2>nul | findstr "found" >nul && set "YTDLP_FOUND=1"

if "%YTDLP_FOUND%"=="1" (
    echo  [OK] yt-dlp detectado.
) else (
    echo  [!] ADVERTENCIA: yt-dlp no detectado en las ubicaciones conocidas.
    echo      Asegurate de tener yt-dlp.exe en C:\Program Files\YT-DLP\
    echo      o en el PATH del sistema.
    echo.
    choice /C SN /M "  Deseas continuar de todos modos"
    if errorlevel 2 exit /b 1
)

:: Compilar
echo.
echo  [INFO] Compilando ejecutable...
echo  (Esto puede tardar 1-2 minutos...)
echo.

pyinstaller --onefile --windowed --version-file version_info.txt yt_audio_extractor.py --name YT_Audio_Extractor --clean

if errorlevel 1 (
    echo.
    echo  [X] ERROR: La compilacion fallo.
    echo  Revisa los mensajes de error arriba.
    pause
    exit /b 1
)

:: Verificar resultado
if not exist "dist\YT_Audio_Extractor.exe" (
    echo  [X] ERROR: No se encontro el ejecutable.
    pause
    exit /b 1
)

:: Exito
echo.
echo  ============================================
echo   COMPILACION EXITOSA!
echo  ============================================
echo.
echo  Tu ejecutable esta listo en:
echo  %CD%\dist\YT_Audio_Extractor.exe
echo.
echo  Puedes:
echo   1. Ejecutarlo directamente desde distecho   2. Copiarlo a donde quieras (es portable)
echo   3. Crear un acceso directo en el escritorio
echo.
echo  Presiona cualquier tecla para abrir la carpeta...
pause >nul
start explorer.exe "%CD%\dist"
