#!/usr/bin/env python3
"""
Script de Implementação - Sistema de Cadastro de Alunos FUNDEC
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deploy.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class DeployManager:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / 'venv'
        self.requirements_file = self.project_root / 'requirements.txt'

    def check_python_version(self):
        """Verifica a versão do Python"""
        version = sys.version_info
        logger.info(f"Python version: {version.major}.{version.minor}.{version.micro}")

        if version.major < 3 or (version.major == 3 and version.minor < 8):
            logger.error("Python 3.8 ou superior é necessário")
            return False
        return True

    def create_virtualenv(self):
        """Cria ambiente virtual"""
        if self.venv_path.exists():
            logger.info("✅ Ambiente virtual já existe")
            return True

        try:
            logger.info("Criando ambiente virtual...")
            subprocess.run([sys.executable, '-m', 'venv', 'venv'], check=True, cwd=self.project_root)
            logger.info("✅ Ambiente virtual criado com sucesso")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao criar ambiente virtual: {e}")
            return False

    def get_pip_path(self):
        """Retorna o caminho do pip no ambiente virtual"""
        if os.name == 'nt':  # Windows
            return self.venv_path / 'Scripts' / 'pip.exe'
        else:  # Linux/Mac
            return self.venv_path / 'bin' / 'pip'

    def get_python_path(self):
        """Retorna o caminho do Python no ambiente virtual"""
        if os.name == 'nt':  # Windows
            return self.venv_path / 'Scripts' / 'python.exe'
        else:  # Linux/Mac
            return self.venv_path / 'bin' / 'python'

    def install_dependencies(self):
        """Instala dependências do projeto"""
        pip_path = self.get_pip_path()

        try:
            logger.info("Instalando dependências...")
            result = subprocess.run([str(pip_path), 'install', '-r', str(self.requirements_file)],
                                    check=True, capture_output=True, text=True, cwd=self.project_root)
            logger.info("✅ Dependências instaladas com sucesso")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao instalar dependências: {e}")
            if e.stderr:
                logger.error(f"Detalhes: {e.stderr}")
            return False

    def run_migrations(self):
        """Executa migrações do banco de dados"""
        python_path = self.get_python_path()

        try:
            logger.info("Criando/atualizando banco de dados...")
            subprocess.run([str(python_path), '-c',
                            'from app import app, db; with app.app_context(): db.create_all()'],
                           check=True, cwd=self.project_root)
            logger.info("✅ Banco de dados inicializado com sucesso")
            return True
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar banco de dados: {e}")
            return False

    def run_tests(self):
        """Executa testes básicos"""
        python_path = self.get_python_path()

        try:
            logger.info("Executando testes básicos...")
            subprocess.run([str(python_path), '-c',
                            'from app import app, db, Aluno; print("✅ Aplicação carregada corretamente")'],
                           check=True, cwd=self.project_root)
            logger.info("✅ Testes básicos passaram")
            return True
        except Exception as e:
            logger.error(f"❌ Erro nos testes: {e}")
            return False

    def create_env_file(self):
        """Cria arquivo .env se não existir"""
        env_file = self.project_root / '.env'
        if not env_file.exists():
            logger.info("Criando arquivo .env...")
            env_content = """SECRET_KEY=sua_chave_secreta_muito_segura_aqui_altere_isto_123
DATABASE_URL=sqlite:///alunos.db
FLASK_DEBUG=True
FLASK_ENV=development
"""
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            logger.info("✅ Arquivo .env criado")
            logger.warning("⚠️  ATENÇÃO: Altere a SECRET_KEY para produção!")
        else:
            logger.info("✅ Arquivo .env já existe")

    def start_application(self, production=False):
        """Inicia a aplicação"""
        python_path = self.get_python_path()

        if production:
            logger.info("🚀 Iniciando aplicação em modo PRODUÇÃO...")
            try:
                # Instalar waitress se necessário
                subprocess.run([str(python_path), '-m', 'pip', 'install', 'waitress'],
                               check=True, cwd=self.project_root)

                print("\n" + "=" * 60)
                print("🚀 SERVIDOR PRODUÇÃO INICIADO")
                print("=" * 60)
                print("📊 Acesse: http://localhost:8080")
                print("⏹️  Para parar: Ctrl+C")
                print("=" * 60 + "\n")

                subprocess.run([str(python_path), '-m', 'waitress', 'serve', 'app:app'],
                               cwd=self.project_root)
            except Exception as e:
                logger.error(f"❌ Erro ao iniciar em produção: {e}")
        else:
            logger.info("🚀 Iniciando aplicação em modo DESENVOLVIMENTO...")
            try:
                subprocess.run([str(python_path), 'app.py'], cwd=self.project_root)
            except KeyboardInterrupt:
                logger.info("⏹️  Aplicação interrompida pelo usuário")

    def deploy(self, production=False):
        """Executa todo o processo de deploy"""
        logger.info("🚀 INICIANDO DEPLOY DO SISTEMA DE CADASTRO DE ALUNOS")
        logger.info("=" * 60)

        steps = [
            ("Verificando versão do Python", self.check_python_version),
            ("Criando ambiente virtual", self.create_virtualenv),
            ("Instalando dependências", self.install_dependencies),
            ("Criando arquivo de configuração", self.create_env_file),
            ("Inicializando banco de dados", self.run_migrations),
            ("Executando testes", self.run_tests),
        ]

        for step_name, step_func in steps:
            logger.info(f"📋 {step_name}...")
            if not step_func():
                logger.error(f"❌ Falha no passo: {step_name}")
                return False
            logger.info(f"✅ {step_name} - Concluído")

        logger.info("=" * 60)
        logger.info("✅ DEPLOY CONCLUÍDO COM SUCESSO!")
        return True


def main():
    """Função principal"""
    import argparse

    parser = argparse.ArgumentParser(description='Script de Deploy - Cadastro de Alunos FUNDEC')
    parser.add_argument('--production', action='store_true', help='Modo produção')
    parser.add_argument('--deploy-only', action='store_true', help='Apenas preparar deploy')
    parser.add_argument('--start-only', action='store_true', help='Apenas iniciar aplicação')

    args = parser.parse_args()

    deploy_manager = DeployManager()

    if args.start_only:
        deploy_manager.start_application(args.production)
    elif args.deploy_only:
        deploy_manager.deploy(args.production)
    else:
        if deploy_manager.deploy(args.production):
            deploy_manager.start_application(args.production)


if __name__ == '__main__':
    main()