import os
import sqlite3
from datetime import datetime
from flask import flash, request, session, jsonify
from app import app, db, Aluno


class ImportadorSimplificado:
    def __init__(self):
        self.resultado = {
            'total': 0,
            'sucesso': 0,
            'erros': []
        }

    def processar_arquivo_xlsx(self, file_path):
        """Processa arquivos Excel usando openpyxl diretamente"""
        try:
            from openpyxl import load_workbook

            workbook = load_workbook(filename=file_path)
            sheet = workbook.active

            # Pular cabeçalho e processar linhas
            for row in sheet.iter_rows(min_row=2, values_only=True):
                self.resultado['total'] += 1
                try:
                    self._processar_linha(row)
                    self.resultado['sucesso'] += 1
                except Exception as e:
                    self.resultado['erros'].append(f"Linha {self.resultado['total'] + 1}: {str(e)}")

            return self.resultado

        except ImportError:
            raise Exception("OpenPyXL não está instalado. Execute: pip install openpyxl==3.1.2")
        except Exception as e:
            raise Exception(f"Erro ao processar arquivo: {str(e)}")

    def _processar_linha(self, row):
        """Processa uma linha individual do Excel"""
        # Mapeamento básico - ajuste conforme suas colunas
        nome = row[0] if len(row) > 0 else None
        cpf = row[1] if len(row) > 1 else None
        telefone = row[2] if len(row) > 2 else None
        curso = row[3] if len(row) > 3 else None

        if not nome:
            raise Exception("Nome é obrigatório")

        # Verificar se já existe
        existente = Aluno.query.filter(
            (Aluno.nome == nome) | (Aluno.cpf == cpf)
        ).first()

        if existente:
            raise Exception(f"Aluno já existe: {nome}")

        # Criar novo aluno
        aluno = Aluno(
            nome=str(nome),
            cpf=str(cpf) if cpf else None,
            telefone=str(telefone) if telefone else None,
            curso=str(curso) if curso else None,
            municipio="DUQUE DE CAXIAS",
            situacao="ATIVO"
        )

        db.session.add(aluno)
        db.session.commit()


# Rotas simplificadas para o app.py
def setup_import_routes(app):
    @app.route('/importar-simples', methods=['GET', 'POST'])
    def importar_simples():
        if request.method == 'POST':
            if 'file' not in request.files:
                flash('Nenhum arquivo selecionado', 'error')
                return redirect(request.url)

            file = request.files['file']
            if file.filename == '':
                flash('Nenhum arquivo selecionado', 'error')
                return redirect(request.url)

            if file and file.filename.endswith(('.xlsx', '.xls')):
                try:
                    # Salvar arquivo temporariamente
                    import tempfile
                    import os

                    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_file:
                        file.save(tmp_file.name)

                        importador = ImportadorSimplificado()
                        resultado = importador.processar_arquivo_xlsx(tmp_file.name)

                        # Limpar arquivo temporário
                        os.unlink(tmp_file.name)

                        flash(
                            f"Importação concluída! {resultado['sucesso']} de {resultado['total']} alunos importados.",
                            'success')

                        if resultado['erros']:
                            flash(f"{len(resultado['erros'])} erros encontrados. Verifique os dados.", 'warning')

                    return redirect(url_for('listar_alunos'))

                except Exception as e:
                    flash(f'Erro na importação: {str(e)}', 'error')
            else:
                flash('Formato não suportado. Use .xlsx ou .xls', 'error')

        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Importação Simplificada</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body>
            <div class="container mt-4">
                <h2>Importação Simplificada de Alunos</h2>
                <form method="POST" enctype="multipart/form-data">
                    <div class="mb-3">
                        <label class="form-label">Selecione o arquivo Excel:</label>
                        <input type="file" class="form-control" name="file" accept=".xlsx,.xls" required>
                    </div>
                    <button type="submit" class="btn btn-primary">Importar</button>
                    <a href="/" class="btn btn-secondary">Voltar</a>
                </form>

                <div class="mt-4">
                    <h5>Formato Esperado:</h5>
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Nome</th>
                                <th>CPF</th>
                                <th>Telefone</th>
                                <th>Curso</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>João Silva</td>
                                <td>123.456.789-00</td>
                                <td>(21) 99999-9999</td>
                                <td>INFORMÁTICA</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </body>
        </html>
        '''

# Adicione isso ao seu app.py
# from importacao_simplificada import setup_import_routes
# setup_import_routes(app)