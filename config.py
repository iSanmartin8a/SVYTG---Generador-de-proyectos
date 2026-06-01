"""Carga y guarda la configuración del generador de proyectos."""

import json
from pathlib import Path

CONFIG_PATH = Path.home() / ".svytg_config.json"

DEFAULT_CONFIG = {
    "base_directory": str(Path.home() / "Personal" / "Proyectos"),
    "hotkey": "<ctrl>+<alt>+<cmd>+n",
    "code_length": 5,
    "github_enabled": False,
    "github_token": "",
    "github_username": "",
    "github_private": True,
    "use_ssh": False,
    "open_in_finder": True,
}


class Config:
    def __init__(self, data):
        self.data = data

    @classmethod
    def load(cls):
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                merged = {**DEFAULT_CONFIG, **data}
                return cls(merged)
            except Exception:
                pass
        return cls(dict(DEFAULT_CONFIG))

    def save(self):
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    def get(self, key, default=None):
        return self.data.get(key, default)
