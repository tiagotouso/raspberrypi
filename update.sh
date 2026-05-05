#!/bin/bash

# Navega para o diretório do projeto
cd "$(dirname "$0")"

echo "--- Atualizando Projeto (Git Pull) ---"

# Verifica se é um repositório git
if [ ! -d ".git" ]; then
    echo "Erro: Este diretório não é um repositório Git."
    echo "Tentando clonar..."
    git clone https://github.com/tiagotouso/raspberrypi.git .
else
    # Faz o pull da branch atual
    git pull https://github.com/tiagotouso/raspberrypi.git
fi

# Atualiza as dependências caso o pyproject.toml tenha mudado
if command -v uv &> /dev/null; then
    echo "Atualizando dependências..."
    uv sync
fi

echo "--- Atualização Concluída ---"
