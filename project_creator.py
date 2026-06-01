"""Crea la carpeta del proyecto, inicializa git y opcionalmente el repo en GitHub."""

import json
import random
import re
import string
import subprocess
import urllib.error
import urllib.request
from pathlib import Path


def generate_code(length=5):
    """Genera un código alfanumérico en mayúsculas."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))


def _slug(name):
    """Convierte un nombre a un slug válido para repositorios."""
    slug = re.sub(r"[^A-Za-z0-9-_]+", "-", name).strip("-")
    return slug or "proyecto"


def _run(cmd, cwd):
    """Ejecuta un comando y devuelve stdout. Lanza excepción si falla."""
    result = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"`{' '.join(cmd)}` falló:\n{result.stderr.strip() or result.stdout.strip()}"
        )
    return result.stdout.strip()


def _create_github_repo(name, token, private=True):
    """Crea el repo en GitHub vía API REST. Devuelve (clone_url_https, ssh_url, html_url)."""
    data = json.dumps(
        {"name": name, "private": bool(private), "auto_init": False}
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/user/repos",
        data=data,
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "SVYTG-project-generator",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return payload["clone_url"], payload["ssh_url"], payload["html_url"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(body)
            msg = err.get("message", body)
        except Exception:
            msg = body
        raise RuntimeError(f"GitHub API {e.code}: {msg}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"No se pudo contactar GitHub: {e.reason}")


def create_project(name, config):
    """Crea el proyecto completo. Devuelve un dict con info del resultado."""
    name = (name or "").strip()
    if not name:
        raise ValueError("El nombre del proyecto no puede estar vacío.")

    base = Path(config["base_directory"]).expanduser()
    base.mkdir(parents=True, exist_ok=True)

    code = generate_code(int(config.get("code_length", 5)))
    folder_name = f"{code} - {name}"
    folder_path = base / folder_name

    if folder_path.exists():
        raise FileExistsError(f"Ya existe la carpeta: {folder_name}")

    folder_path.mkdir(parents=True)

    # README inicial
    (folder_path / "README.md").write_text(
        f"# {name}\n\n**Código:** `{code}`\n",
        encoding="utf-8",
    )
    # .gitignore básico
    (folder_path / ".gitignore").write_text(
        ".DS_Store\n__pycache__/\n*.pyc\n.env\nnode_modules/\n.venv/\n",
        encoding="utf-8",
    )

    # git init + commit inicial
    try:
        _run(["git", "init", "-b", "main"], cwd=folder_path)
    except RuntimeError:
        # git versiones antiguas sin -b
        _run(["git", "init"], cwd=folder_path)
        _run(["git", "checkout", "-b", "main"], cwd=folder_path)
    _run(["git", "add", "."], cwd=folder_path)
    _run(["git", "commit", "-m", "Initial commit"], cwd=folder_path)

    result = {
        "folder_name": folder_name,
        "folder_path": str(folder_path),
        "code": code,
        "repo_url": None,
    }

    if config.get("github_enabled") and config.get("github_token"):
        repo_name = f"{code}-{_slug(name)}"
        clone_https, ssh_url, html_url = _create_github_repo(
            repo_name,
            config["github_token"],
            private=config.get("github_private", True),
        )
        remote_url = ssh_url if config.get("use_ssh") else clone_https
        _run(["git", "remote", "add", "origin", remote_url], cwd=folder_path)
        _run(["git", "push", "-u", "origin", "main"], cwd=folder_path)
        result["repo_url"] = html_url

    return result
