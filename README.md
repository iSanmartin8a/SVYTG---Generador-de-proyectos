# SVYTG — Generador de proyectos

App de barra de menú para macOS que crea una carpeta de proyecto con un código alfanumérico aleatorio, inicializa un repo git y opcionalmente lo publica en GitHub. Disparable desde el menú o con un **atajo de teclado global configurable**.

## Estructura

```
main.py              App rumps (barra de menú) — entry point
project_creator.py   Lógica: código, carpeta, git, GitHub
hotkey_manager.py    Atajo global con pynput
settings_window.py   Ventana de ajustes (tkinter)
config.py            Carga/guardado en ~/.svytg_config.json
requirements.txt
install.sh / run.sh
```

## Instalación

```bash
cd "/Users/isanmartin8a/Personal/Proyectos/SVYTG - Generador de proyectos"
chmod +x install.sh run.sh
./install.sh
```

## Arrancar

```bash
./run.sh
```

Verás un icono 📁 en la barra de menú. Opciones:

- **Nuevo proyecto** — abre el diálogo de nombre y crea el proyecto.
- **Ajustes…** — abre la ventana de configuración.
- **Abrir carpeta base** — abre en Finder el directorio donde se crean los proyectos.
- **Salir** — cierra la app.

## Permisos necesarios (macOS)

La primera vez que uses el atajo, macOS te pedirá permiso de **Accesibilidad**. Habilítalo en:

> Ajustes del Sistema → Privacidad y seguridad → Accesibilidad

Añade `Terminal` (o iTerm, o el ejecutable de Python que aparezca) y vuelve a arrancar la app.

## Atajo de teclado

Por defecto: `⌃⌥⌘ N` (`<ctrl>+<alt>+<cmd>+n`). Se cambia en **Ajustes…** con sintaxis de pynput:

```
<ctrl>+<alt>+<cmd>+n
<alt>+<cmd>+p
<ctrl>+<shift>+n
```

Modificadores válidos: `<cmd>`, `<ctrl>`, `<alt>`, `<shift>`. La tecla final va en minúscula.

## GitHub

En **Ajustes…** marca *“Crear repo en GitHub”* e introduce:

- **Usuario** de GitHub.
- **Token (PAT)** — crea uno en <https://github.com/settings/tokens> con el scope `repo`.
- **Repo privado** — marcado por defecto.
- **Usar SSH** — si tienes clave SSH configurada en GitHub, hace `push` por `git@github.com:…`. Si no, usa HTTPS (el token se usa para crear el repo; para `push` por HTTPS necesitarás tener configurado `git credential-osxkeychain` o algo equivalente).

Cuando está activado, al crear un proyecto la app:

1. Crea la carpeta `<CÓDIGO> - <nombre>`.
2. `git init` + `README.md` + `.gitignore` + commit inicial en rama `main`.
3. Crea el repo `<CÓDIGO>-<slug>` en tu GitHub.
4. Añade el remoto `origin` y hace `git push -u origin main`.

Si no está activado, solo hace los pasos 1 y 2.

## Lanzar al iniciar sesión (opcional)

Crea un agente launchd o, más sencillo, añade `run.sh` en *Ajustes del Sistema → General → Elementos de inicio*.

## Notas

- La configuración se guarda en `~/.svytg_config.json` (incluye el token: protégelo).
- Si quieres distribuirlo como `.app` empaquetada, puedes usar `py2app` (no está incluido en `requirements.txt`).
