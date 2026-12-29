#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para compilar YT Audio Extractor a ejecutable Windows
"""

import PyInstaller.__main__
import os

APP_NAME = "YT Audio Extractor"

def build():
    print(f"=== Building {APP_NAME} ===")

    args = [
        "yt_audio_extractor.py",
        "--name", "YT_Audio_Extractor",
        "--onefile",
        "--windowed",
        "--noconfirm",
        "--clean",
        "--version-file", "version_info.txt",
    ]

    print(f"Ejecutando PyInstaller...")
    PyInstaller.__main__.run(args)

    print("\n=== Build completado ===")
    print("Ejecutable en: dist/YT_Audio_Extractor.exe")
    print("\n[NOTA] Asegurate de tener yt-dlp.exe en una de estas ubicaciones:")
    print("       - C:\Program Files\YT-DLP\yt-dlp.exe")
    print("       - En el PATH del sistema")
    print("       - En la misma carpeta que el ejecutable")

if __name__ == "__main__":
    build()
