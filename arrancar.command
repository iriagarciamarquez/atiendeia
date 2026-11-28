#!/bin/bash
# Doble clic para arrancar AtiendeIA en macOS (también vale en Linux: bash arrancar.command).
# Hace lo mismo que: python3 arrancar.py
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  python3 arrancar.py "$@"
else
  echo "No encuentro Python 3. Instálalo desde https://www.python.org/downloads/"
fi
read -r -p "Pulsa Enter para cerrar esta ventana"
