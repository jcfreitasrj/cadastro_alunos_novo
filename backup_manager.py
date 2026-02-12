import os
import shutil
from datetime import datetime
from pathlib import Path


class BackupManager:
    def __init__(self, app):
        self.app = app
        self.backup_dir = Path('backups')
        self.backup_dir.mkdir(exist_ok=True)

    def create_backup(self):
        """Cria backup do banco de dados"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_file = self.backup_dir / f'backup_alunos_{timestamp}.db'

            with self.app.app_context():
                db_path = self.app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
                if os.path.exists(db_path):
                    shutil.copy2(db_path, backup_file)
                    return f"✅ Backup criado com sucesso: {backup_file.name}"
                else:
                    return "❌ Erro: Banco de dados não encontrado"
        except Exception as e:
            return f"❌ Erro ao criar backup: {str(e)}"

    def restore_backup(self, backup_file):
        """Restaura backup do banco de dados"""
        try:
            db_path = self.app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')

            # Fazer backup do atual antes de restaurar
            if os.path.exists(db_path):
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_current = self.backup_dir / f'pre_restore_{timestamp}.db'
                shutil.copy2(db_path, backup_current)

            shutil.copy2(backup_file, db_path)
            return "✅ Backup restaurado com sucesso!"
        except Exception as e:
            return f"❌ Erro ao restaurar backup: {str(e)}"

    def list_backups(self):
        """Lista todos os backups disponíveis"""
        if not self.backup_dir.exists():
            return []

        backups = list(self.backup_dir.glob('backup_*.db'))
        backups.sort(key=os.path.getmtime, reverse=True)

        backup_info = []
        for backup in backups:
            stats = backup.stat()
            backup_info.append({
                'name': backup.name,
                'path': str(backup),
                'size': stats.st_size,
                'modified': datetime.fromtimestamp(stats.st_mtime)
            })

        return backup_info