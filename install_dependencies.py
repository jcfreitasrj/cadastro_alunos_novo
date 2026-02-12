#!/usr/bin/env python3
"""
Script para instalar dependências compatíveis
"""

import subprocess
import sys


def run_command(command):
    """Executa um comando e retorna se foi bem-sucedido"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro em: {command}")
        print(f"   Erro: {e.stderr}")
        return False


def main():
    print("🔧 INSTALANDO DEPENDÊNCIAS COMPATÍVEIS")
    print("=" * 50)

    commands = [
        "pip install --upgrade pip",
        "pip install Flask==2.3.3",
        "pip install Flask-SQLAlchemy==3.0.5",
        "pip install Flask-WTF==1.1.1",
        "pip install WTForms==3.0.1",
        "pip install python-dotenv==1.0.0",
        "pip install openpyxl==3.1.2",
        "pip install waitress==2.1.2",
        "pip install numpy==1.24.3",
        "pip install pandas==1.5.3",
        "pip install xlrd==2.0.1",
        "pip install xlwt==1.3.0",
        "pip install Werkzeug==2.3.7"
    ]

    success = True
    for cmd in commands:
        if not run_command(cmd):
            success = False

    print("=" * 50)
    if success:
        print("🎉 TODAS AS DEPENDÊNCIAS FORAM INSTALADAS COM SUCESSO!")
    else:
        print("⚠️  Algumas dependências podem não ter sido instaladas corretamente.")

    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
