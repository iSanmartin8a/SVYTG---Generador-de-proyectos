#!/usr/bin/env bash
# Arranca la app de barra de menú.
set -e
cd "$(dirname "$0")"
exec ./.venv/bin/python main.py
