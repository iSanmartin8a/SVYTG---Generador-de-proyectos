#!/usr/bin/env bash
# Instalación de SVYTG — Generador de proyectos
set -e

cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

echo "Creando entorno virtual en .venv…"
$PYTHON -m venv .venv

echo "Instalando dependencias…"
./.venv/bin/pip install --upgrade pip
./.venv/bin/pip install -r requirements.txt

echo
echo "Listo. Arranca la app con:"
echo "  ./run.sh"
echo
echo "IMPORTANTE: macOS te pedirá permisos de Accesibilidad la primera"
echo "vez que pulses el atajo. Habilítalos en:"
echo "  Ajustes del Sistema → Privacidad y seguridad → Accesibilidad"
