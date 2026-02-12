from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from models import db, Aluno
from datetime import datetime, date
import os
import csv
from io import BytesIO

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua-chave-secreta-aqui-altere-para-producao'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///alunos.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar database
db.init_app(app)


# ========== FUNÇÕES AUXILIARES ==========

def formatar_data(data):
    """Formata data para exibição"""
    if isinstance(data, datetime):
        return data.strftime('%d/%m/%Y %H:%M')
    elif isinstance(data, date):
        return data.strftime('%d/%m/%Y')
    return ''


# ========== ROTAS BÁSICAS ==========

@app.route('/')
def index():
    """Página inicial"""
    total_alunos = Aluno.query.count()
    alunos_ativos = Aluno.query.filter_by(situacao='ATIVO').count()
    return render_template('index.html',
                           total_alunos=total_alunos,
                           alunos_ativos=alunos_ativos)


@app.route('/alunos')
def listar_alunos():
    """Lista todos os alunos"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')

    query = Aluno.query
    if search:
        query = query.filter(Aluno.nome.ilike(f'%{search}%'))

    alunos = query.order_by(Aluno.nome).paginate(page=page, per_page=20)
    return render_template('listar_alunos.html', alunos=alunos, search=search)


# ========== ROTAS DE EXPORTAÇÃO ==========

@app.route('/exportar/excel')
def exportar_excel():
    """Exporta dados para Excel"""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill

        # Obter todos os alunos
        alunos = Aluno.query.order_by(Aluno.nome).all()

        # Criar workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Alunos"

        # Cabeçalhos
        headers = [
            'ID', 'Nome', 'CPF', 'Telefone', 'Data Nascimento',
            'Endereço', 'Bairro', 'Município', 'Curso', 'Situação',
            'Data Cadastro'
        ]

        # Adicionar cabeçalhos
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)

        # Adicionar dados
        for row, aluno in enumerate(alunos, 2):
            ws.cell(row=row, column=1, value=aluno.id)
            ws.cell(row=row, column=2, value=aluno.nome)
            ws.cell(row=row, column=3, value=aluno.cpf or '')
            ws.cell(row=row, column=4, value=aluno.telefone or '')
            ws.cell(row=row, column=5, value=formatar_data(aluno.data_nascimento))
            ws.cell(row=row, column=6, value=aluno.endereco or '')
            ws.cell(row=row, column=7, value=aluno.bairro or '')
            ws.cell(row=row, column=8, value=aluno.municipio or '')
            ws.cell(row=row, column=9, value=aluno.curso or '')
            ws.cell(row=row, column=10, value=aluno.situacao or '')
            ws.cell(row=row, column=11, value=formatar_data(aluno.data_cadastro))

        # Aplicar estilos aos cabeçalhos
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = header_font

        # Ajustar largura das colunas
        column_widths = [8, 30, 15, 15, 15, 25, 15, 15, 20, 12, 18]
        for i, width in enumerate(column_widths, 1):
            col_letter = chr(64 + i) if i <= 26 else chr(64 + i // 26) + chr(64 + i % 26)
            ws.column_dimensions[col_letter].width = width

        # Salvar em buffer
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        # Nome do arquivo
        filename = f'alunos_exportados_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'

        return send_file(
            buffer,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        flash(f'Erro ao exportar Excel: {str(e)}', 'error')
        return redirect(url_for('listar_alunos'))


# ========== ROTAS CRUD ==========

@app.route('/aluno/novo', methods=['GET', 'POST'])
def cadastrar_aluno():
    """Cadastra um novo aluno"""
    if request.method == 'POST':
        try:
            # Converter data de nascimento
            data_nascimento = None
            if request.form.get('data_nascimento'):
                data_nascimento = datetime.strptime(request.form['data_nascimento'], '%Y-%m-%d')

            aluno = Aluno(
                nome=request.form['nome'],
                cpf=request.form.get('cpf', ''),
                identidade=request.form.get('identidade', ''),
                data_nascimento=data_nascimento,
                telefone=request.form.get('telefone', ''),
                endereco=request.form.get('endereco', ''),
                bairro=request.form.get('bairro', ''),
                municipio=request.form.get('municipio', ''),
                curso=request.form.get('curso', ''),
                modulo=request.form.get('modulo', ''),
                periodo=request.form.get('periodo', ''),
                carga_horaria=request.form.get('carga_horaria', ''),
                situacao=request.form.get('situacao', 'ATIVO'),
                pendencia=request.form.get('pendencia', '')
            )

            db.session.add(aluno)
            db.session.commit()
            flash('Aluno cadastrado com sucesso!', 'success')
            return redirect(url_for('listar_alunos'))

        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao cadastrar aluno: {str(e)}', 'error')

    return render_template('cadastrar_aluno.html')


# ========== INICIALIZAÇÃO ==========

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = 5000
    print(f"🚀 Sistema de Cadastro de Alunos iniciado")
    print(f"🌐 Acesse: http://localhost:{port}")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=port)