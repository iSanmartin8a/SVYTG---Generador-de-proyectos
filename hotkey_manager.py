"""Gestiona el atajo de teclado global usando pynput."""

from pynput import keyboard


class HotkeyManager:
    def __init__(self, hotkey_str, callback):
        self.callback = callback
        self.hotkey_str = hotkey_str
        self.listener = None

    def _build(self):
        try:
            self.listener = keyboard.GlobalHotKeys(
                {self.hotkey_str: self.callback}
            )
        except Exception as e:
            print(f"[hotkey] No se pudo registrar '{self.hotkey_str}': {e}")
            self.listener = None

    def start(self):
        self._build()
        if self.listener:
            self.listener.start()

    def stop(self):
        if self.listener:
            try:
                self.listener.stop()
            except Exception:
                pass
            self.listener = None

    def update(self, hotkey_str):
        self.stop()
        self.hotkey_str = hotkey_str
        self.start()
