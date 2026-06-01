"""SVYTG — Generador de proyectos (app de barra de menú macOS).

Crea una carpeta con un código alfanumérico + nombre, inicializa git y,
opcionalmente, crea un repo en GitHub. Se invoca desde la barra de menú
o con un atajo de teclado global configurable.
"""

import queue
import subprocess
import sys
import threading
from pathlib import Path

import rumps

from config import Config
from hotkey_manager import HotkeyManager
from project_creator import create_project

APP_DIR = Path(__file__).resolve().parent


class ProjectGeneratorApp(rumps.App):
    def __init__(self):
        super().__init__("SVYTG", title="📁", quit_button=None)
        self.config = Config.load()
        self.action_queue = queue.Queue()

        self.menu = [
            rumps.MenuItem("Nuevo proyecto", callback=self.on_new_project),
            None,
            rumps.MenuItem("Ajustes…", callback=self.on_settings),
            rumps.MenuItem("Abrir carpeta base", callback=self.on_open_base),
            None,
            rumps.MenuItem("Salir", callback=self.on_quit),
        ]
        self._update_shortcut_label()

        self.hotkey_manager = HotkeyManager(
            self.config["hotkey"], self.on_hotkey_pressed
        )
        self.hotkey_manager.start()

        # Timer en main thread para procesar acciones encoladas por otros hilos.
        self.poll_timer = rumps.Timer(self._poll, 0.2)
        self.poll_timer.start()

    # ---------------- helpers ----------------
    def _update_shortcut_label(self):
        hk = self.config.get("hotkey", "")
        self.menu["Nuevo proyecto"].title = f"Nuevo proyecto   ({hk})"

    def _poll(self, _):
        while True:
            try:
                action = self.action_queue.get_nowait()
            except queue.Empty:
                return
            try:
                action()
            except Exception as e:
                rumps.alert(title="Error", message=str(e))

    # ---------------- callbacks --------------
    def on_hotkey_pressed(self):
        # Se invoca desde hilo de pynput → encolar para main thread.
        self.action_queue.put(self._show_new_project_dialog)

    def on_new_project(self, _):
        self._show_new_project_dialog()

    def _show_new_project_dialog(self):
        window = rumps.Window(
            message="Introduce el nombre del proyecto:",
            title="Nuevo proyecto",
            default_text="",
            ok="Crear",
            cancel="Cancelar",
            dimensions=(320, 24),
        )
        response = window.run()
        if not response.clicked:
            return
        name = response.text.strip()
        if not name:
            rumps.alert(title="Aviso", message="El nombre no puede estar vacío.")
            return

        # Crear proyecto en hilo aparte para no bloquear la UI.
        def _do_create():
            try:
                result = create_project(name, self.config)
                self.action_queue.put(lambda: self._notify_success(result))
            except Exception as e:
                msg = str(e)
                self.action_queue.put(
                    lambda: rumps.alert(title="No se pudo crear el proyecto", message=msg)
                )

        threading.Thread(target=_do_create, daemon=True).start()

    def _notify_success(self, result):
        repo_msg = (
            f"GitHub: {result['repo_url']}" if result.get("repo_url") else "Solo git local"
        )
        try:
            rumps.notification(
                title="Proyecto creado",
                subtitle=result["folder_name"],
                message=repo_msg,
            )
        except Exception:
            pass
        if self.config.get("open_in_finder", True):
            subprocess.Popen(["open", result["folder_path"]])

    def on_settings(self, _):
        def _run_settings():
            subprocess.run(
                [sys.executable, str(APP_DIR / "settings_window.py")],
                check=False,
            )
            # Recargar configuración en main thread.
            self.action_queue.put(self._reload_config)

        threading.Thread(target=_run_settings, daemon=True).start()

    def _reload_config(self):
        self.config = Config.load()
        self.hotkey_manager.update(self.config["hotkey"])
        self._update_shortcut_label()

    def on_open_base(self, _):
        base = Path(self.config["base_directory"]).expanduser()
        base.mkdir(parents=True, exist_ok=True)
        subprocess.Popen(["open", str(base)])

    def on_quit(self, _):
        self.hotkey_manager.stop()
        rumps.quit_application()


def main():
    ProjectGeneratorApp().run()


if __name__ == "__main__":
    main()
