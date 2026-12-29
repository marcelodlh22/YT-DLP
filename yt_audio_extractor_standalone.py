#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YT Audio Extractor v2 - Con logging de errores detallado
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import os
import sys
import json
import subprocess
import threading
import webbrowser
import shutil
from datetime import datetime

APP_NAME = "YT Audio Extractor"
CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".yt_audio_extractor.json")
LOG_FILE = os.path.join(os.path.expanduser("~"), ".yt_audio_extractor.log")
DEFAULT_DOWNLOAD_DIR = os.path.join(os.path.expanduser("~"), "Downloads")

YT_DLP_SEARCH_PATHS = [
    r"C:\Program Files\YT-DLP\yt-dlp.exe",
    r"C:\Program Files (x86)\YT-DLP\yt-dlp.exe",
    r"C:\YT-DLP\yt-dlp.exe",
    r"C:\tools\yt-dlp\yt-dlp.exe",
]


def log(msg):
    """Escribe en el archivo de log."""
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log(f"Error cargando config: {e}")
    return {"download_dir": DEFAULT_DOWNLOAD_DIR, "yt_dlp_path": None}


def save_config(config):
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        log(f"Error guardando config: {e}")


def find_yt_dlp(config_path=None):
    if config_path and os.path.exists(config_path):
        return config_path
    yt_dlp_in_path = shutil.which("yt-dlp")
    if yt_dlp_in_path:
        return yt_dlp_in_path
    for path in YT_DLP_SEARCH_PATHS:
        if os.path.exists(path):
            return path
    return None


class YTAudioExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("680x520")
        self.root.minsize(560, 440)
        self.root.resizable(True, False)

        self.bg_color = "#1e1e2e"
        self.fg_color = "#cdd6f4"
        self.accent_color = "#89b4fa"
        self.surface_color = "#313244"
        self.subtext_color = "#a6adc8"
        self.error_color = "#f38ba8"
        self.success_color = "#a6e3a1"

        self.root.configure(bg=self.bg_color)

        self.config = load_config()
        self.download_dir = self.config.get("download_dir", DEFAULT_DOWNLOAD_DIR)
        self.yt_dlp_path = find_yt_dlp(self.config.get("yt_dlp_path"))
        if self.yt_dlp_path:
            self.config["yt_dlp_path"] = self.yt_dlp_path
            save_config(self.config)

        self.url_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Listo")
        self.progress_var = tk.DoubleVar(value=0)
        self.yt_dlp_status_var = tk.StringVar()
        self.is_downloading = False
        self.last_error_output = ""

        self.build_ui()
        self.update_yt_dlp_status()
        log("Aplicacion iniciada")

    def build_ui(self):
        main_frame = tk.Frame(self.root, bg=self.bg_color, padx=25, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(main_frame, text="🎵 YT Audio Extractor", bg=self.bg_color, fg=self.accent_color,
                 font=("Segoe UI", 20, "bold")).pack(pady=(0, 2))
        tk.Label(main_frame, text="Extrae audio de videos de YouTube en alta calidad",
                 bg=self.bg_color, fg=self.subtext_color, font=("Segoe UI", 10)).pack(pady=(0, 15))

        # URL
        tk.Label(main_frame, text="URL de YouTube:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 4))

        url_frame = tk.Frame(main_frame, bg=self.bg_color)
        url_frame.pack(fill=tk.X, pady=(0, 12))

        self.url_entry = tk.Entry(url_frame, textvariable=self.url_var, font=("Segoe UI", 11),
                                   bg=self.surface_color, fg=self.fg_color, insertbackground=self.fg_color,
                                   relief=tk.FLAT, bd=8)
        self.url_entry.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 8))
        self.url_entry.bind("<Return>", lambda e: self.start_download())
        self.url_entry.focus()

        tk.Button(url_frame, text="📋 Pegar", font=("Segoe UI", 10), bg=self.surface_color, fg=self.fg_color,
                  activebackground=self.accent_color, activeforeground=self.bg_color,
                  relief=tk.FLAT, bd=0, padx=12, pady=6, cursor="hand2",
                  command=self.paste_url).pack(side=tk.RIGHT)

        # Carpeta
        tk.Label(main_frame, text="Carpeta de descargas:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 4))

        folder_frame = tk.Frame(main_frame, bg=self.bg_color)
        folder_frame.pack(fill=tk.X, pady=(0, 12))

        self.folder_var = tk.StringVar(value=self.download_dir)
        tk.Entry(folder_frame, textvariable=self.folder_var, font=("Segoe UI", 10),
                 bg=self.surface_color, fg=self.subtext_color, state="readonly",
                 relief=tk.FLAT, bd=8).pack(fill=tk.X, side=tk.LEFT, expand=True, padx=(0, 8))

        tk.Button(folder_frame, text="📁 Cambiar", font=("Segoe UI", 10), bg=self.surface_color, fg=self.fg_color,
                  activebackground=self.accent_color, activeforeground=self.bg_color,
                  relief=tk.FLAT, bd=0, padx=12, pady=6, cursor="hand2",
                  command=self.select_folder).pack(side=tk.RIGHT)

        # Opciones
        options_frame = tk.Frame(main_frame, bg=self.bg_color)
        options_frame.pack(fill=tk.X, pady=(0, 12))

        ff = tk.Frame(options_frame, bg=self.bg_color)
        ff.pack(side=tk.LEFT, padx=(0, 20))
        tk.Label(ff, text="Formato:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 3))
        self.format_var = tk.StringVar(value="mp3")
        tk.OptionMenu(ff, self.format_var, "mp3", "m4a", "wav", "flac", "ogg", "opus").pack()

        qf = tk.Frame(options_frame, bg=self.bg_color)
        qf.pack(side=tk.LEFT, padx=(0, 20))
        tk.Label(qf, text="Calidad:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 3))
        self.quality_var = tk.StringVar(value="0")
        tk.OptionMenu(qf, self.quality_var, "0", "320", "192", "128").pack()

        yf = tk.Frame(options_frame, bg=self.bg_color)
        yf.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(yf, text="yt-dlp:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 3))
        self.yt_dlp_status_label = tk.Label(yf, textvariable=self.yt_dlp_status_var,
                                             bg=self.bg_color, fg=self.subtext_color,
                                             font=("Segoe UI", 9), cursor="hand2")
        self.yt_dlp_status_label.pack(anchor=tk.W)
        self.yt_dlp_status_label.bind("<Button-1>", lambda e: self.browse_yt_dlp())

        # Botón descarga
        self.download_btn = tk.Button(main_frame, text="⬇️  DESCARGAR AUDIO",
                                       font=("Segoe UI", 13, "bold"), bg=self.accent_color,
                                       fg=self.bg_color, activebackground="#b4befe",
                                       activeforeground=self.bg_color, relief=tk.FLAT,
                                       bd=0, padx=30, pady=12, cursor="hand2",
                                       command=self.start_download)
        self.download_btn.pack(pady=(8, 10))

        # Progreso
        self.progress = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100,
                                         mode='determinate', length=400)
        self.progress.pack(fill=tk.X, pady=(0, 8))

        # Estado
        self.status_label = tk.Label(main_frame, textvariable=self.status_var,
                                      bg=self.bg_color, fg=self.subtext_color,
                                      font=("Segoe UI", 9), wraplength=600, justify=tk.LEFT)
        self.status_label.pack(anchor=tk.W, fill=tk.X)

        # Botón ver error
        self.error_btn = tk.Button(main_frame, text="📋 Ver error completo",
                                    font=("Segoe UI", 9), bg=self.surface_color,
                                    fg=self.error_color, activebackground=self.error_color,
                                    activeforeground=self.bg_color, relief=tk.FLAT,
                                    bd=0, padx=10, pady=4, cursor="hand2",
                                    command=self.show_error_details)
        self.error_btn.pack(anchor=tk.E, pady=(5, 0))
        self.error_btn.pack_forget()  # Oculto por defecto

        # Bottom
        bottom = tk.Frame(main_frame, bg=self.bg_color)
        bottom.pack(fill=tk.X, pady=(15, 0), side=tk.BOTTOM)

        tk.Button(bottom, text="📂 Abrir carpeta", font=("Segoe UI", 9), bg=self.surface_color,
                  fg=self.fg_color, activebackground=self.accent_color,
                  activeforeground=self.bg_color, relief=tk.FLAT, bd=0,
                  padx=10, pady=5, cursor="hand2",
                  command=self.open_download_folder).pack(side=tk.LEFT)

        tk.Button(bottom, text="📋 Ver log", font=("Segoe UI", 9), bg=self.surface_color,
                  fg=self.subtext_color, activebackground=self.accent_color,
                  activeforeground=self.bg_color, relief=tk.FLAT, bd=0,
                  padx=10, pady=5, cursor="hand2",
                  command=self.show_log).pack(side=tk.LEFT, padx=(8, 0))

        yt_info = tk.Label(bottom, text="Powered by yt-dlp", bg=self.bg_color, fg="#6c7086",
                           font=("Segoe UI", 9), cursor="hand2")
        yt_info.pack(side=tk.RIGHT)
        yt_info.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/yt-dlp/yt-dlp"))

    def update_yt_dlp_status(self):
        if self.yt_dlp_path:
            self.yt_dlp_status_var.set(f"✅ {os.path.basename(self.yt_dlp_path)}")
            self.yt_dlp_status_label.config(fg=self.success_color)
        else:
            self.yt_dlp_status_var.set("❌ No encontrado (clic para buscar)")
            self.yt_dlp_status_label.config(fg=self.error_color)
            self.download_btn.config(state=tk.DISABLED)

    def browse_yt_dlp(self):
        path = filedialog.askopenfilename(title="Seleccionar yt-dlp.exe",
                                           filetypes=[("Ejecutable", "*.exe"), ("Todos", "*.*")],
                                           initialdir=r"C:\Program Files")
        if path:
            self.yt_dlp_path = path
            self.config["yt_dlp_path"] = path
            save_config(self.config)
            self.update_yt_dlp_status()
            self.download_btn.config(state=tk.NORMAL)

    def paste_url(self):
        try:
            self.url_var.set(self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def select_folder(self):
        folder = filedialog.askdirectory(initialdir=self.download_dir,
                                          title="Seleccionar carpeta de descargas")
        if folder:
            self.download_dir = folder
            self.folder_var.set(folder)
            self.config["download_dir"] = folder
            save_config(self.config)

    def open_download_folder(self):
        if os.path.exists(self.download_dir):
            os.startfile(self.download_dir)
        else:
            messagebox.showwarning("Carpeta no encontrada", self.download_dir)

    def show_error_details(self):
        """Muestra una ventana con el error completo."""
        if not self.last_error_output:
            return
        win = tk.Toplevel(self.root)
        win.title("Error completo - yt-dlp")
        win.geometry("700x400")
        win.configure(bg=self.bg_color)

        tk.Label(win, text="Salida completa de yt-dlp:", bg=self.bg_color, fg=self.fg_color,
                 font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 5))

        text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10),
                                          bg=self.surface_color, fg=self.fg_color,
                                          insertbackground=self.fg_color, bd=0, padx=10, pady=10)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        text.insert(tk.END, self.last_error_output)
        text.config(state=tk.DISABLED)

        btn_frame = tk.Frame(win, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        tk.Button(btn_frame, text="Copiar al portapapeles", bg=self.accent_color, fg=self.bg_color,
                  font=("Segoe UI", 10), relief=tk.FLAT, bd=0, padx=15, pady=6, cursor="hand2",
                  command=lambda: [self.root.clipboard_clear(),
                                   self.root.clipboard_append(self.last_error_output),
                                   messagebox.showinfo("Copiado", "Error copiado al portapapeles")]
                  ).pack(side=tk.LEFT)

        tk.Button(btn_frame, text="Cerrar", bg=self.surface_color, fg=self.fg_color,
                  font=("Segoe UI", 10), relief=tk.FLAT, bd=0, padx=15, pady=6, cursor="hand2",
                  command=win.destroy).pack(side=tk.RIGHT)

    def show_log(self):
        """Muestra el archivo de log."""
        win = tk.Toplevel(self.root)
        win.title("Log de YT Audio Extractor")
        win.geometry("700x400")
        win.configure(bg=self.bg_color)

        text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 10),
                                          bg=self.surface_color, fg=self.fg_color,
                                          insertbackground=self.fg_color, bd=0, padx=10, pady=10)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                text.insert(tk.END, f.read())
        else:
            text.insert(tk.END, "No hay log registrado aun.")
        text.config(state=tk.DISABLED)

    def start_download(self):
        if self.is_downloading:
            return
        if not self.yt_dlp_path or not os.path.exists(self.yt_dlp_path):
            messagebox.showerror("Error", "yt-dlp no encontrado.")
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("URL vacia", "Ingresa una URL de YouTube.")
            return

        os.makedirs(self.download_dir, exist_ok=True)
        output_template = os.path.join(self.download_dir, "%(title)s.%(ext)s")

        cmd = [
            self.yt_dlp_path, "-x", "--audio-format", self.format_var.get(),
            "--audio-quality", self.quality_var.get(), "--embed-thumbnail",
            "--add-metadata", "--no-warnings", "--newline", "--progress",
            "-o", output_template, url
        ]

        self.is_downloading = True
        self.download_btn.config(state=tk.DISABLED, text="⏳ Descargando...")
        self.status_var.set("Iniciando descarga...")
        self.progress_var.set(0)
        self.status_label.config(fg=self.subtext_color)
        self.error_btn.pack_forget()
        self.last_error_output = ""

        log(f"Iniciando descarga: URL={url}, formato={self.format_var.get()}, calidad={self.quality_var.get()}")

        threading.Thread(target=self.download_worker, args=(cmd,), daemon=True).start()

    def download_worker(self, cmd):
        output_lines = []
        try:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        text=True, encoding="utf-8", errors="replace",
                                        creationflags=subprocess.CREATE_NO_WINDOW)
            for line in process.stdout:
                line = line.strip()
                if not line:
                    continue
                output_lines.append(line)
                self.root.after(0, lambda l=line: self.status_var.set(l[:100]))
                if "%" in line:
                    try:
                        for part in line.split():
                            if "%" in part:
                                pct = float(part.replace("%", "").strip())
                                self.root.after(0, lambda p=pct: self.progress_var.set(p))
                                break
                    except ValueError:
                        pass
            process.wait()

            full_output = "\n".join(output_lines)
            self.last_error_output = full_output

            if process.returncode == 0:
                log("Descarga exitosa")
                self.root.after(0, self.download_success)
            else:
                log(f"Error codigo {process.returncode}: {full_output[:500]}")
                self.root.after(0, lambda: self.download_error(process.returncode, full_output))

        except Exception as e:
            log(f"Excepcion: {e}")
            self.root.after(0, lambda: self.download_error(-1, str(e)))

    def download_success(self):
        self.is_downloading = False
        self.download_btn.config(state=tk.NORMAL, text="⬇️  DESCARGAR AUDIO")
        self.status_var.set("✅ Descarga completada!")
        self.progress_var.set(100)
        self.status_label.config(fg=self.success_color)
        self.error_btn.pack_forget()
        self.url_var.set("")
        messagebox.showinfo("Exito", f"Audio guardado en:\n{self.download_dir}")

    def download_error(self, code, full_output):
        self.is_downloading = False
        self.download_btn.config(state=tk.NORMAL, text="⬇️  DESCARGAR AUDIO")
        self.progress_var.set(0)
        self.status_label.config(fg=self.error_color)
        self.error_btn.pack(anchor=tk.E, pady=(5, 0))

        # Extraer mensaje de error clave
        error_msg = "Error desconocido"
        for line in full_output.split("\n"):
            line_lower = line.lower()
            if any(k in line_lower for k in ["error", "unable", "failed", "forbidden", "private", "unavailable", "not available", "sign in"]):
                error_msg = line.strip()
                break

        if not error_msg or error_msg == "Error desconocido":
            # Tomar las ultimas 3 lineas
            lines = [l for l in full_output.split("\n") if l.strip()]
            if lines:
                error_msg = lines[-1][:150]

        self.status_var.set(f"❌ Error (codigo {code}): {error_msg[:80]}")

        # Mostrar popup con opcion de ver detalles
        result = messagebox.askyesno(
            f"Error en la descarga (codigo {code})",
            f"No se pudo descargar el audio.\n\n"
            f"Mensaje: {error_msg[:200]}\n\n"
            f"¿Queres ver el error completo para saber que paso?",
            icon="error"
        )
        if result:
            self.show_error_details()


def main():
    root = tk.Tk()
    try:
        import ctypes
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            ctypes.windll.user32.GetForegroundWindow(), 20,
            ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int(1))
        )
    except Exception:
        pass
    YTAudioExtractorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
