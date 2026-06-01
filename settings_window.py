"""Ventana de ajustes en Tkinter. Se ejecuta como proceso aparte desde la app principal."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from config import Config


HOTKEY_HELP = (
    "Formato: combinación de modificadores + tecla.\n"
    "Modificadores: <cmd>, <ctrl>, <alt>, <shift>\n"
    "Ejemplos:\n"
    "  <ctrl>+<alt>+<cmd>+n\n"
    "  <alt>+<cmd>+p\n"
    "  <ctrl>+<shift>+n"
)


def main():
    config = Config.load()

    root = tk.Tk()
    root.title("SVYTG — Ajustes")
    root.geometry("560x480")
    try:
        root.tk.call("tk", "scaling", 1.2)
    except Exception:
        pass

    frm = ttk.Frame(root, padding=18)
    frm.pack(fill="both", expand=True)

    # Directorio base
    ttk.Label(frm, text="Directorio base:").grid(row=0, column=0, sticky="w", pady=4)
    dir_var = tk.StringVar(value=config["base_directory"])
    ttk.Entry(frm, textvariable=dir_var).grid(row=0, column=1, sticky="we", pady=4)

    def pick_dir():
        path = filedialog.askdirectory(initialdir=dir_var.get())
        if path:
            dir_var.set(path)

    ttk.Button(frm, text="…", command=pick_dir, width=3).grid(row=0, column=2, padx=4)

    # Hotkey
    ttk.Label(frm, text="Atajo de teclado:").grid(row=1, column=0, sticky="w", pady=4)
    hotkey_var = tk.StringVar(value=config["hotkey"])
    ttk.Entry(frm, textvariable=hotkey_var).grid(row=1, column=1, sticky="we", pady=4)

    help_lbl = ttk.Label(frm, text=HOTKEY_HELP, foreground="#666", justify="left")
    help_lbl.grid(row=2, column=1, sticky="w", pady=(0, 8))

    # Longitud del código
    ttk.Label(frm, text="Longitud del código:").grid(row=3, column=0, sticky="w", pady=4)
    code_len_var = tk.IntVar(value=int(config.get("code_length", 5)))
    ttk.Spinbox(frm, from_=3, to=12, textvariable=code_len_var, width=6).grid(
        row=3, column=1, sticky="w", pady=4
    )

    # GitHub
    ttk.Separator(frm).grid(row=4, column=0, columnspan=3, sticky="we", pady=12)
    ttk.Label(frm, text="GitHub", font=("Helvetica", 14, "bold")).grid(
        row=5, column=0, sticky="w"
    )

    gh_enabled_var = tk.BooleanVar(value=bool(config.get("github_enabled", False)))
    ttk.Checkbutton(
        frm, text="Crear repo en GitHub al generar proyecto", variable=gh_enabled_var
    ).grid(row=6, column=0, columnspan=3, sticky="w", pady=4)

    ttk.Label(frm, text="Usuario:").grid(row=7, column=0, sticky="w", pady=4)
    user_var = tk.StringVar(value=config.get("github_username", ""))
    ttk.Entry(frm, textvariable=user_var).grid(row=7, column=1, sticky="we", pady=4)

    ttk.Label(frm, text="Token (PAT):").grid(row=8, column=0, sticky="w", pady=4)
    token_var = tk.StringVar(value=config.get("github_token", ""))
    ttk.Entry(frm, textvariable=token_var, show="•").grid(
        row=8, column=1, sticky="we", pady=4
    )

    ttk.Label(
        frm,
        text="Scope necesario: 'repo'. Crea uno en github.com/settings/tokens",
        foreground="#666",
    ).grid(row=9, column=1, sticky="w")

    gh_priv_var = tk.BooleanVar(value=bool(config.get("github_private", True)))
    ttk.Checkbutton(frm, text="Repo privado", variable=gh_priv_var).grid(
        row=10, column=0, columnspan=3, sticky="w", pady=4
    )

    ssh_var = tk.BooleanVar(value=bool(config.get("use_ssh", False)))
    ttk.Checkbutton(frm, text="Usar SSH para push (en vez de HTTPS)", variable=ssh_var).grid(
        row=11, column=0, columnspan=3, sticky="w", pady=4
    )

    open_finder_var = tk.BooleanVar(value=bool(config.get("open_in_finder", True)))
    ttk.Checkbutton(
        frm, text="Abrir carpeta en Finder al crear", variable=open_finder_var
    ).grid(row=12, column=0, columnspan=3, sticky="w", pady=4)

    # Botones
    btns = ttk.Frame(frm)
    btns.grid(row=13, column=0, columnspan=3, pady=18, sticky="e")

    def save():
        hk = hotkey_var.get().strip()
        if not hk:
            messagebox.showerror("Error", "El atajo no puede estar vacío.")
            return
        config["base_directory"] = dir_var.get().strip()
        config["hotkey"] = hk
        config["code_length"] = int(code_len_var.get())
        config["github_enabled"] = bool(gh_enabled_var.get())
        config["github_username"] = user_var.get().strip()
        config["github_token"] = token_var.get().strip()
        config["github_private"] = bool(gh_priv_var.get())
        config["use_ssh"] = bool(ssh_var.get())
        config["open_in_finder"] = bool(open_finder_var.get())
        config.save()
        root.destroy()

    ttk.Button(btns, text="Cancelar", command=root.destroy).pack(side="right", padx=4)
    ttk.Button(btns, text="Guardar", command=save).pack(side="right")

    frm.columnconfigure(1, weight=1)

    # Centra la ventana
    root.update_idletasks()
    w = root.winfo_width()
    h = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (w // 2)
    y = (root.winfo_screenheight() // 2) - (h // 2)
    root.geometry(f"{w}x{h}+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
