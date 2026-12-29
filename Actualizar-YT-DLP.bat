@echo off
setlocal
title Actualizar yt-dlp

cd /d "C:\YT-DLP"
if errorlevel 1 (
    echo ERROR: No existe la carpeta C:\YT-DLP
    pause
    exit /b 1
)

echo Cerrando procesos que puedan bloquear yt-dlp...
taskkill /f /im YTAudio.exe >nul 2>nul
taskkill /f /im "YT Audio Extractor.exe" >nul 2>nul
taskkill /f /im yt-dlp.exe >nul 2>nul

echo.
echo Intentando actualizar con el propio yt-dlp...
yt-dlp.exe -U
if not errorlevel 1 goto show_version

echo.
echo La actualizacion automatica fallo.
echo Descargando la ultima version oficial desde GitHub...

if exist yt-dlp_new.exe del /q yt-dlp_new.exe

where curl >nul 2>nul
if errorlevel 1 (
    echo ERROR: No se encontro curl.
    echo Windows 11 normalmente trae curl incluido.
    pause
    exit /b 1
)

curl -L -o yt-dlp_new.exe "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
if errorlevel 1 (
    echo ERROR: No se pudo descargar yt-dlp.exe
    pause
    exit /b 1
)

move /y yt-dlp_new.exe yt-dlp.exe
if errorlevel 1 (
    echo ERROR: No se pudo reemplazar yt-dlp.exe
    echo Probá ejecutar este BAT como administrador.
    pause
    exit /b 1
)

:show_version
echo.
echo Version actual:
yt-dlp.exe --version

echo.
echo Listo. Volve a abrir YTAudio.exe y proba de nuevo.
pause