#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YT Audio Extractor - Extrae audio de videos de YouTube usando yt-dlp
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
import json
import subprocess
import threading
import webbrowser
import shutil

# Configuración de rutas
APP_NAME = "YT Audio Extractor"
CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".yt_audio_extractor.json")
DEFAULT_DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads")

# Ubicaciones donde buscar yt-dlp (en orden de prioridad)
YT_DLP_SEARCH_PATHS = [
    r"C:\Program Files\YT-DLP\yt-dlp.exe",
    r"C:\Program Files (x86)\YT-DLP\yt-dlp.exe",
    r"C:\YT-DLP\yt-dlp.exe",
    r"C:\tools\yt-dlp\yt-dlp.exe",
]


def get_resource_path(relative_path):
    """Obtiene la ruta correcta para archivos empaquetados con PyInstaller."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def load_config():
    """Carga la configuración guardada."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "download_dir": DEFAULT_DOWNLOAD_DIR,
        "yt_dlp_path": None
    }


def save_config(config):
    """Guarda la configuración."""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Error guardando config: {e}")


def find_yt_dlp(config_path=None):
    """
    Busca yt-dlp en múltiples ubicaciones:
    1. Ruta guardada en config
    2. PATH del sistema
    3. Ubicaciones conocidas (C:\Program Files\YT-DLP, etc.)
    4. Carpeta de la aplicación (para portabilidad)
    """
    # 1. Ruta guardada en config
    if config_path and os.path.exists(config_path):
        return config_path

    # 2. Buscar en PATH
    yt_dlp_in_path = shutil.which("yt-dlp")
    if yt_dlp_in_path:
        return yt_dlp_in_path

    # 3. Ubicaciones conocidas
    for path in YT_DLP_SEARCH_PATHS:
        if os.path.exists(path):
            return path

    # 4. Carpeta de la aplicación (bundle o script)
    bundled_path = get_resource_path("yt-dlp.exe")
    if os.path.exists(bundled_path):
        return bundled_path

    return None


class YTAudioExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("620x480")
        self.root.minsize(520, 400)
        self.root.resizable(True, False)

        # Configurar estilo oscuro
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Colores del tema
        self.bg_color = "#1e1e2e"
        self.fg_color = "#cdd6f4"
        self.accent_color = "#89b4fa"
        self.surface_color = "#313244"
        self.subtext_color = "#a6adc8"

        self.style.configure("TFrame", background=self.bg_color)
        self.style.configure("TLabel", background=self.bg_color, foreground=self.fg_color, font=("Segoe UI", 10))
        self.style.configure("TButton", font=("Segoe UI", 10), padding=6)
        self.style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground=self.accent_color)
        self.style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground=self.subtext_color)
        self.style.configure("Status.TLabel", font=("Segoe UI", 9), foreground=self.subtext_color)
        self.style.configure("Error.TLabel", font=("Segoe UI", 9), foreground="#f38ba8")
        self.style.configure("Success.TLabel", font=("Segoe UI", 9), foreground="#a6e3a1")
        self.style.configure("TEntry", fieldbackground=self.surface_color, foreground=self.fg_color)
        self.style.configure("TCombobox", fieldbackground=self.surface_color, foreground=self.fg_color)

        self.root.configure(bg=self.bg_color)

        # Cargar configuración
        self.config = load_config()
        self.download_dir = self.config.get("download_dir", DEFAULT_DOWNLOAD_DIR)
        self.yt_dlp_path = find_yt_dlp(self.config.get("yt_dlp_path"))

        # Actualizar config con la ruta encontrada
        if self.yt_dlp_path:
            self.config["yt_dlp_path"] = self.yt_dlp_path
            save_config(self.config)

        # Variables
        self.url_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Listo")
        self.progress_var = tk.DoubleVar(value=0)
        self.yt_dlp_status_var = tk.StringVar()
        self.is_downloading = False

        self.build_ui()
        self.update_yt_dlp_status()

    def build_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="25")
        main_frame.pack(fill=tk.BOTH, expand=True)
        main_frame.configure(style="TFrame")

        # Título
        title_label = ttk.Label(main_frame, text="🎵 YT Audio Extractor", style="Title.TLabel")
        title_label.pack(pady=(0, 2))

        subtitle = ttk.Label(main_frame, text="Extrae audio de videos de YouTube en alta calidad", style="Subtitle.TLabel")
        subtitle.pack(pady=(0, 20))

        # === Sección URL ===
        url_frame = tk.Frame(main_frame, bg=self.bg_color)
        url_frame.pack(fill=tk.X, pady=(0, 15))

        url_label = tk.Label(url_frame, text="URL de YouTube:", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 10, "bold"))
        url_label.pack(anchor=tk.W, pady=(0, 6))

        url_input_frame = tk.Frame(url_frame, bg=self.bg_color)
        url_input_frame.pack(fill=tk.X)

        self.url_entry = tk.Entry(
            url_input_frame,
            textvariable=self.url_var,
            font=("Segoe UI", 11),
            bg=self.surface_color,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT,
            bd=8
        )
        self.url_entry.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 8))
        self.url_entry.bind("<Return>", lambda e: self.start_download())

        paste_btn = tk.Button(
            url_input_frame,
            text="📋 Pegar",
            font=("Segoe UI", 10),
            bg=self.surface_color,
            fg=self.fg_color,
            activebackground=self.accent_color,
            activeforeground=self.bg_color,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.paste_url
        )
        paste_btn.pack(side=tk.RIGHT)

        # === Sección Carpeta de descargas ===
        folder_frame = tk.Frame(main_frame, bg=self.bg_color)
        folder_frame.pack(fill=tk.X, pady=(0, 15))

        folder_label = tk.Label(folder_frame, text="Carpeta de descargas:", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 10, "bold"))
        folder_label.pack(anchor=tk.W, pady=(0, 6))

        folder_input_frame = tk.Frame(folder_frame, bg=self.bg_color)
        folder_input_frame.pack(fill=tk.X)

        self.folder_var = tk.StringVar(value=self.download_dir)
        folder_entry = tk.Entry(
            folder_input_frame,
            textvariable=self.folder_var,
            font=("Segoe UI", 10),
            bg=self.surface_color,
            fg=self.subtext_color,
            state="readonly",
            relief=tk.FLAT,
            bd=8
        )
        folder_entry.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 8))

        folder_btn = tk.Button(
            folder_input_frame,
            text="📁 Cambiar",
            font=("Segoe UI", 10),
            bg=self.surface_color,
            fg=self.fg_color,
            activebackground=self.accent_color,
            activeforeground=self.bg_color,
            relief=tk.FLAT,
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.select_folder
        )
        folder_btn.pack(side=tk.RIGHT)

        # === Sección Opciones ===
        options_frame = tk.Frame(main_frame, bg=self.bg_color)
        options_frame.pack(fill=tk.X, pady=(0, 15))

        # Formato
        format_frame = tk.Frame(options_frame, bg=self.bg_color)
        format_frame.pack(side=tk.LEFT, padx=(0, 25))

        format_label = tk.Label(format_frame, text="Formato:", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 10, "bold"))
        format_label.pack(anchor=tk.W, pady=(0, 4))

        self.format_var = tk.StringVar(value="mp3")
        format_combo = ttk.Combobox(
            format_frame,
            textvariable=self.format_var,
            values=["mp3", "m4a", "wav", "flac", "ogg", "opus"],
            state="readonly",
            width=10,
            font=("Segoe UI", 10)
        )
        format_combo.pack()

        # Calidad
        quality_frame = tk.Frame(options_frame, bg=self.bg_color)
        quality_frame.pack(side=tk.LEFT, padx=(0, 25))

        quality_label = tk.Label(quality_frame, text="Calidad:", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 10, "bold"))
        quality_label.pack(anchor=tk.W, pady=(0, 4))

        self.quality_var = tk.StringVar(value="0")
        quality_combo = ttk.Combobox(
            quality_frame,
            textvariable=self.quality_var,
            values=["Mejor (recomendado)", "Alta (320k)", "Media (192k)", "Baja (128k)"],
            state="readonly",
            width=18,
            font=("Segoe UI", 10)
        )
        quality_combo.pack()
        quality_combo.bind("<<ComboboxSelected>>", self.on_quality_change)
        self.quality_map = {
            "Mejor (recomendado)": "0",
            "Alta (320k)": "320",
            "Media (192k)": "192",
            "Baja (128k)": "128"
        }

        # Estado yt-dlp
        yt_dlp_frame = tk.Frame(options_frame, bg=self.bg_color)
        yt_dlp_frame.pack(side=tk.LEFT, fill=tk.Y)

        yt_dlp_label = tk.Label(yt_dlp_frame, text="yt-dlp:", bg=self.bg_color, fg=self.fg_color, font=("Segoe UI", 10, "bold"))
        yt_dlp_label.pack(anchor=tk.W, pady=(0, 4))

        self.yt_dlp_status_label = tk.Label(
            yt_dlp_frame,
            textvariable=self.yt_dlp_status_var,
            bg=self.bg_color,
            fg=self.subtext_color,
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        self.yt_dlp_status_label.pack(anchor=tk.W)
        self.yt_dlp_status_label.bind("<Button-1>", lambda e: self.browse_yt_dlp())

        # === Botón de descarga ===
        self.download_btn = tk.Button(
            main_frame,
            text="⬇️  DESCARGAR AUDIO",
            font=("Segoe UI", 13, "bold"),
            bg=self.accent_color,
            fg=self.bg_color,
            activebackground="#b4befe",
            activeforeground=self.bg_color,
            relief=tk.FLAT,
            bd=0,
            padx=30,
            pady=12,
            cursor="hand2",
            command=self.start_download
        )
        self.download_btn.pack(pady=(10, 12))

        # === Barra de progreso ===
        self.progress = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100, mode='determinate', length=400)
        self.progress.pack(fill=tk.X, pady=(0, 10))

        # === Estado ===
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var, style="Status.TLabel")
        self.status_label.pack()

        # === Frame inferior ===
        bottom_frame = tk.Frame(main_frame, bg=self.bg_color)
        bottom_frame.pack(fill=tk.X, pady=(20, 0), side=tk.BOTTOM)

        open_folder_btn = tk.Button(
            bottom_frame,
            text="📂 Abrir carpeta",
            font=("Segoe UI", 9),
            bg=self.surface_color,
            fg=self.fg_color,
            activebackground=self.accent_color,
            activeforeground=self.bg_color,
            relief=tk.FLAT,
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.open_download_folder
        )
        open_folder_btn.pack(side=tk.LEFT)

        yt_dlp_info = tk.Label(
            bottom_frame,
            text="Powered by yt-dlp",
            bg=self.bg_color,
            fg="#6c7086",
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        yt_dlp_info.pack(side=tk.RIGHT)
        yt_dlp_info.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/yt-dlp/yt-dlp"))

    def on_quality_change(self, event=None):
        """Maneja el cambio de calidad."""
        pass

    def update_yt_dlp_status(self):
        """Actualiza el estado de yt-dlp en la interfaz."""
        if self.yt_dlp_path:
            self.yt_dlp_status_var.set(f"✅ {os.path.basename(self.yt_dlp_path)}")
            self.yt_dlp_status_label.config(fg="#a6e3a1")
        else:
            self.yt_dlp_status_var.set("❌ No encontrado (clic para buscar)")
            self.yt_dlp_status_label.config(fg="#f38ba8")
            self.download_btn.config(state=tk.DISABLED)

    def browse_yt_dlp(self):
        """Permite al usuario seleccionar manualmente la ruta de yt-dlp."""
        path = filedialog.askopenfilename(
            title="Seleccionar yt-dlp.exe",
            filetypes=[("Ejecutable", "yt-dlp.exe"), ("Todos los archivos", "*.*")],
            initialdir=r"C:\Program Files"
        )
        if path:
            self.yt_dlp_path = path
            self.config["yt_dlp_path"] = path
            save_config(self.config)
            self.update_yt_dlp_status()
            self.download_btn.config(state=tk.NORMAL)

    def paste_url(self):
        """Pega la URL desde el portapapeles."""
        try:
            url = self.root.clipboard_get()
            self.url_var.set(url.strip())
        except tk.TclError:
            pass

    def select_folder(self):
        """Selecciona la carpeta de descargas."""
        folder = filedialog.askdirectory(
            initialdir=self.download_dir,
            title="Seleccionar carpeta de descargas"
        )
        if folder:
            self.download_dir = folder
            self.folder_var.set(folder)
            self.config["download_dir"] = folder
            save_config(self.config)

    def open_download_folder(self):
        """Abre la carpeta de descargas en el explorador."""
        if os.path.exists(self.download_dir):
            os.startfile(self.download_dir)
        else:
            messagebox.showwarning("Carpeta no encontrada", f"La carpeta no existe: {self.download_dir}")

    def get_quality_value(self):
        """Obtiene el valor numérico de calidad."""
        display = self.quality_var.get()
        return self.quality_map.get(display, "0")

    def start_download(self):
        """Inicia la descarga del audio."""
        if self.is_downloading:
            return

        if not self.yt_dlp_path or not os.path.exists(self.yt_dlp_path):
            messagebox.showerror("Error", "yt-dlp no encontrado. Haz clic en el estado de yt-dlp para seleccionarlo manualmente.")
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("URL vacía", "Por favor ingresa una URL de YouTube.")
            return

        if not ("youtube.com" in url or "youtu.be" in url):
            if not messagebox.askyesno(
                "URL no reconocida",
                "La URL no parece ser de YouTube. ¿Deseas continuar de todos modos?"
            ):
                return

        # Crear carpeta si no existe
        os.makedirs(self.download_dir, exist_ok=True)

        # Configurar calidad
        quality = self.get_quality_value()

        # Construir comando
        output_template = os.path.join(self.download_dir, "%(title)s.%(ext)s")

        cmd = [
            self.yt_dlp_path,
            "-x",  # Extract audio
            "--audio-format", self.format_var.get(),
            "--audio-quality", quality,
            "--embed-thumbnail",
            "--add-metadata",
            "--no-warnings",
            "--newline",
            "--progress",
            "-o", output_template,
            url
        ]

        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED, text="⏳ Descargando...")
        self.status_var.set("Iniciando descarga...")
        self.progress_var.set(0)
        self.status_label.config(style="Status.TLabel")

        # Ejecutar en thread separado
        thread = threading.Thread(target=self.download_worker, args=(cmd,), daemon=True)
        thread.start()

    def download_worker(self, cmd):
        """Worker thread para la descarga."""
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            last_status = "Descargando..."

            for line in process.stdout:
                line = line.strip()
                if not line:
                    continue

                last_status = line[:80]
                self.root.after(0, lambda l=line: self.status_var.set(l[:80]))

                # Intentar extraer progreso
                if "%" in line:
                    try:
                        parts = line.split()
                        for part in parts:
                            if "%" in part:
                                pct_str = part.replace("%", "").strip()
                                pct = float(pct_str)
                                self.root.after(0, lambda p=pct: self.progress_var.set(p))
                                break
                    except ValueError:
                        pass

            process.wait()

            if process.returncode == 0:
                self.root.after(0, self.download_success)
            else:
                self.root.after(0, lambda: self.download_error(
                    f"Error en la descarga (código {process.returncode}). Revisa la URL e intenta de nuevo."
                ))

        except Exception as e:
            self.root.after(0, lambda: self.download_error(str(e)))

    def download_success(self):
        """Maneja la descarga exitosa."""
        self.is_downloading = False
        self.download_btn.config(state=tk.NORMAL, text="⬇️  DESCARGAR AUDIO")
        self.status_var.set("✅ ¡Descarga completada!")
        self.progress_var.set(100)
        self.status_label.config(style="Success.TLabel")
        self.url_var.set("")
        messagebox.showinfo(
            "Éxito",
            f"Audio descargado exitosamente en:
{self.download_dir}"
        )

    def download_error(self, message):
        """Maneja errores de descarga."""
        self.is_downloading = False
        self.download_btn.config(state=tk.NORMAL, text="⬇️  DESCARGAR AUDIO")
        self.status_var.set(f"❌ Error: {message}")
        self.progress_var.set(0)
        self.status_label.config(style="Error.TLabel")
        messagebox.showerror("Error", message)


def main():
    root = tk.Tk()

    # Intentar tema oscuro en Windows
    try:
        import ctypes
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            ctypes.windll.user32.GetForegroundWindow(),
            20,
            ctypes.byref(ctypes.c_int(1)),
            ctypes.sizeof(ctypes.c_int(1))
        )
    except Exception:
        pass

    app = YTAudioExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
