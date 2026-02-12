from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Aluno(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    cpf = db.Column(db.String(14), unique=True)
    identidade = db.Column(db.String(20))
    data_nascimento = db.Column(db.Date)
    telefone = db.Column(db.String(20))
    endereco = db.Column(db.String(200))
    bairro = db.Column(db.String(50))
    municipio = db.Column(db.String(50))
    curso = db.Column(db.String(50))
    modulo = db.Column(db.String(50))
    periodo = db.Column(db.String(50))
    carga_horaria = db.Column(db.String(20))
    situacao = db.Column(db.String(20), default='ATIVO')
    pendencia = db.Column(db.Text)
    data_cadastro = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'cpf': self.cpf,
            'telefone': self.telefone,
            'curso': self.curso,
            'situacao': self.situacao
        }