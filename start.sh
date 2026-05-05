#!/bin/bash

# Garante que o script rode a partir da pasta onde ele está localizado
cd "$(dirname "$0")"

echo "--- Iniciando Monitoramento (Raspberry Pi) ---"

# Tenta rodar usando o uv (mais rápido e seguro)
if command -v uv &> /dev/null; then
    uv run main.py
else
    # Fallback caso o uv não esteja no PATH, usa o python do venv diretamente
    ./.venv/bin/python main.py
fi
