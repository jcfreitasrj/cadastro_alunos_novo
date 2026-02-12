#!/bin/bash

# Sistema de Cadastro de Alunos - FUNDEC
# Script de inicialização para Linux/Mac

clear
echo
echo "========================================"
echo "  SISTEMA DE CADASTRO DE ALUNOS - FUNDEC"
echo "========================================"
echo

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ ERRO: Python 3 não encontrado!"
    echo
    echo "Por favor, instale o Python 3.8 ou superior:"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "CentOS/RHEL: sudo yum install python3 python3-pip"
    echo "macOS: brew install python3"
    echo
    exit 1
fi

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Erro ao criar ambiente virtual!"
        exit 1
    fi
fi

echo "✅ Ambiente virtual verificado"

# Ativar ambiente virtual
echo "🔧 Ativando ambiente virtual..."
source venv/bin/activate

# Instalar/atualizar dependências
echo "📚 Verificando dependências..."
pip install -r requirements.txt

echo
echo "🚀 Iniciando sistema..."
echo "📊 Acesse: http://localhost:5000"
echo "⏹️  Para parar: Ctrl+C"
echo

# Executar aplicação
python3 app.py