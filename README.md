# 🎵 YT Audio Extractor

Aplicación de escritorio para Windows 11 que extrae audio de videos de YouTube usando **yt-dlp**.

## ✨ Características

- ✅ Interfaz gráfica moderna y sencilla (tema oscuro)
- ✅ Extrae audio en múltiples formatos: MP3, M4A, WAV, FLAC, OGG, OPUS
- ✅ Selección de calidad de audio (mejor, 320k, 192k, 128k)
- ✅ Carpeta de descargas configurable
- ✅ Recuerda la última carpeta utilizada
- ✅ Por defecto usa la carpeta `Downloads` del usuario
- ✅ Incrusta metadatos y miniatura en el archivo de audio
- ✅ Barra de progreso en tiempo real
- ✅ Detecta automáticamente yt-dlp en múltiples ubicaciones
- ✅ Permite seleccionar manualmente la ruta de yt-dlp
- ✅ Instalable en Windows 11

## 📋 Requisitos previos

- **Windows 10/11**
- **yt-dlp** instalado (ya lo tienes en `C:\Program Files\YT-DLP\yt-dlp.exe`)
- **ffmpeg** (opcional pero recomendado para conversión de formatos)
- **Python 3.10+** (solo para compilar desde código fuente)

## 📁 Estructura del proyecto

```
yt_audio_extractor/
├── yt_audio_extractor.py    # Código principal de la aplicación
├── build.bat                # Script para compilar con PyInstaller
├── build.py                 # Script Python alternativo
├── YT_Audio_Extractor.spec  # Archivo de especificación de PyInstaller
├── installer.nsi            # Script del instalador NSIS
├── version_info.txt         # Metadatos de versión para Windows
├── requirements.txt         # Dependencias de Python
└── README.md                # Este archivo
```

## 🚀 Cómo compilar e instalar

### Requisitos para compilar

1. **Python 3.10+** instalado en Windows
2. **PyInstaller**: `pip install pyinstaller`
3. **NSIS** (para crear el instalador .exe): https://nsis.sourceforge.io/Download

### Paso 1: Compilar el ejecutable

Abre una terminal (cmd o PowerShell) en esta carpeta y ejecuta:

```bash
build.bat
```

O manualmente:

```bash
pyinstaller --onefile --windowed --version-file version_info.txt yt_audio_extractor.py --name YT_Audio_Extractor --clean
```

El ejecutable se generará en la carpeta `dist/YT_Audio_Extractor.exe`.

### Paso 2: Crear el instalador

1. Instala **NSIS** si aún no lo tienes
2. Abre el archivo `installer.nsi` con NSIS (clic derecho → "Compile NSIS Script")
3. Se generará `YT_Audio_Extractor_Setup.exe`

## 🖥️ Uso

### Como usuario final (instalador)

1. Ejecuta `YT_Audio_Extractor_Setup.exe`
2. Sigue el asistente de instalación
3. Encuentra el acceso directo en el escritorio o menú inicio
4. Pega la URL de YouTube, selecciona formato y calidad
5. ¡Descarga tu audio!

### Como script Python (desarrollo)

```bash
pip install -r requirements.txt
python yt_audio_extractor.py
```

## 🔍 Dónde busca yt-dlp

La aplicación busca `yt-dlp` automáticamente en este orden:

1. **Ruta guardada en configuración** (si seleccionaste una manualmente)
2. **PATH del sistema** (si yt-dlp está en el PATH)
3. **`C:\Program Files\YT-DLP\yt-dlp.exe`** ← ¡Ya lo tienes aquí!
4. `C:\Program Files (x86)\YT-DLP\yt-dlp.exe`
5. `C:\YT-DLP\yt-dlp.exe`
6. `C:\tools\yt-dlp\yt-dlp.exe`
7. **Carpeta de la aplicación** (para portabilidad)

Si no lo encuentra en ninguna ubicación, puedes hacer **clic en el estado de yt-dlp** en la interfaz para seleccionarlo manualmente.

## ⚙️ Configuración

La aplicación guarda la configuración en:
```
C:\Users\<TuUsuario>\.yt_audio_extractor.json
```

Contiene:
- Última carpeta de descargas utilizada
- Ruta personalizada de yt-dlp (si la configuraste)

## 📝 Notas

- **ffmpeg**: yt-dlp requiere ffmpeg para extraer audio en formatos específicos. Si no está instalado, la descarga funcionará pero el audio puede no convertirse al formato deseado. Descarga ffmpeg desde https://ffmpeg.org/download.html y añádelo al PATH de Windows.
- La aplicación guarda automáticamente la última carpeta de descargas utilizada.
- Si no se ha establecido ninguna carpeta, usa por defecto `C:\Users\<TuUsuario>\Downloads`.

## 📄 Licencia

MIT License - Libre para uso personal y comercial.
