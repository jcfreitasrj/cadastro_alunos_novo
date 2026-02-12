import os
import pandas as pd
import numpy as np
from datetime import datetime
import traceback
import re
from flask import flash, session
#from app import app, db, Aluno


class ImportadorAvancado:
    def __init__(self):
        self.resultado = {
            'total_processado': 0,
            'importados': 0,
            'atualizados': 0,
            'erros': [],
            'duplicados': [],
            'aviso': []
        }

    def validar_cpf(self, cpf):
        """Valida e formata CPF"""
        if not cpf or pd.isna(cpf) or cpf == '':
            return None, True  # CPF não é obrigatório

        cpf = str(cpf).strip()
        # Remove caracteres não numéricos
        cpf = re.sub(r'[^0-9]', '', cpf)

        if len(cpf) != 11:
            return None, False

        # Verifica se todos os dígitos são iguais
        if cpf == cpf[0] * 11:
            return None, False

        # Formata CPF
        cpf_formatado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        return cpf_formatado, True

    def validar_telefone(self, telefone):
        """Valida e formata telefone"""
        if not telefone or pd.isna(telefone) or telefone == '':
            return None

        telefone = str(telefone).strip()
        # Remove caracteres não numéricos
        numeros = re.sub(r'[^0-9]', '', telefone)

        if len(numeros) == 11:  # Com DDD e 9º dígito
            return f"({numeros[:2]}) {numeros[2:7]}-{numeros[7:]}"
        elif len(numeros) == 10:  # Com DDD sem 9º dígito
            return f"({numeros[:2]}) {numeros[2:6]}-{numeros[6:]}"
        elif len(numeros) == 8:  # Apenas número
            return f"{numeros[:4]}-{numeros[4:]}"
        else:
            return telefone  # Retorna original se não conseguir formatar

    def converter_data(self, data_str):
        """Converte string de data para objeto datetime"""
        if pd.isna(data_str) or data_str == '' or data_str == 'NaT':
            return None

        # Se já for datetime do pandas
        if isinstance(data_str, pd.Timestamp):
            return data_str.to_pydatetime()

        # Converter de string
        formatos = [
            '%d/%m/%Y', '%d/%m/%y', '%d-%m-%Y', '%d-%m-%y',
            '%Y-%m-%d', '%Y/%m/%d', '%d.%m.%Y', '%d.%m.%y',
            '%d/%m/%Y %H:%M', '%d/%m/%y %H:%M', '%Y-%m-%d %H:%M:%S'
        ]

        data_str_limpa = str(data_str).strip()

        for formato in formatos:
            try:
                return datetime.strptime(data_str_limpa, formato)
            except:
                continue

        # Tentar converter qualquer formato com pandas
        try:
            return pd.to_datetime(data_str_limpa, errors='coerce').to_pydatetime()
        except:
            return None

    def mapear_colunas_automatico(self, df):
        """Mapeia automaticamente as colunas do Excel"""
        mapeamento_padrao = {
            'nome': ['nome', 'nome completo', 'aluno', 'nomealuno', 'nome_aluno', 'nome do aluno'],
            'cpf': ['cpf', 'cpf/cnpj', 'cpf_aluno', 'cpfcnpj'],
            'identidade': ['identidade', 'rg', 'documento', 'identidade_aluno', 'rg_aluno'],
            'data_nascimento': ['data_nascimento', 'nascimento', 'datanasc', 'data de nascimento', 'dtnasc'],
            'telefone': ['telefone', 'tel', 'telefone1', 'celular', 'contato', 'fone', 'telefone_aluno'],
            'endereco': ['endereco', 'endereço', 'rua', 'logradouro', 'endereco_aluno'],
            'bairro': ['bairro', 'bairro_aluno'],
            'municipio': ['municipio', 'município', 'cidade', 'municipio_aluno', 'cidade_aluno'],
            'curso': ['curso', 'curso_aluno', 'capacitacao', 'formacao', 'formação'],
            'modulo': ['modulo', 'módulo', 'nivel', 'nível', 'modulo_aluno'],
            'periodo': ['periodo', 'período', 'turma', 'horario', 'periodo_aluno'],
            'carga_horaria': ['carga_horaria', 'carga horária', 'ch', 'horas', 'carga_horaria_aluno'],
            'situacao': ['situacao', 'situação', 'status', 'estado', 'situacao_aluno'],
            'pendencia': ['pendencia', 'pendência', 'observacao', 'obs', 'observação', 'pendencia_aluno']
        }

        colunas_df = [str(col).lower().strip() for col in df.columns]
        mapeamento = {}

        for campo, possiveis_nomes in mapeamento_padrao.items():
            for nome in possiveis_nomes:
                if nome in colunas_df:
                    idx = colunas_df.index(nome)
                    mapeamento[campo] = df.columns[idx]
                    break
            if campo not in mapeamento:
                mapeamento[campo] = None

        return mapeamento

    def extrair_dados_linha(self, row, mapeamento):
        """Extrai e valida dados de uma linha"""
        dados = {}

        for campo, coluna_excel in mapeamento.items():
            if coluna_excel and coluna_excel in row:
                valor = row[coluna_excel]
                if pd.isna(valor):
                    valor = None
                else:
                    valor = str(valor).strip() if not isinstance(valor, (datetime, pd.Timestamp)) else valor
                dados[campo] = valor
            else:
                dados[campo] = None

        # Validações específicas
        erros = []

        # Nome é obrigatório
        if not dados['nome']:
            erros.append("Nome é obrigatório")

        # Validar CPF
        cpf_valido, cpf_ok = self.validar_cpf(dados['cpf'])
        if not cpf_ok and dados['cpf']:
            erros.append("CPF inválido")
        dados['cpf'] = cpf_valido

        # Validar e converter data
        dados['data_nascimento'] = self.converter_data(dados['data_nascimento'])

        # Formatar telefone
        dados['telefone'] = self.validar_telefone(dados['telefone'])

        # Valores padrão
        if not dados['municipio']:
            dados['municipio'] = 'DUQUE DE CAXIAS'
        if not dados['situacao']:
            dados['situacao'] = 'ATIVO'

        return dados, erros

    def verificar_duplicata(self, dados):
        """Verifica se o aluno já existe"""
        # Por CPF (mais preciso)
        if dados['cpf']:
            aluno_existente = Aluno.query.filter_by(cpf=dados['cpf']).first()
            if aluno_existente:
                return aluno_existente, 'CPF'

        # Por nome e data de nascimento (menos preciso)
        if dados['nome'] and dados['data_nascimento']:
            aluno_existente = Aluno.query.filter(
                Aluno.nome.ilike(f"%{dados['nome']}%"),
                Aluno.data_nascimento == dados['data_nascimento']
            ).first()
            if aluno_existente:
                return aluno_existente, 'NOME_E_DATA'

        return None, None

    def importar_planilha(self, caminho_arquivo, modo_importacao='adicionar'):
        """
        Importa planilha Excel
        Modos: 'adicionar', 'atualizar', 'sobrescrever'
        """
        try:
            # Detectar extensão
            extensao = os.path.splitext(caminho_arquivo)[1].lower()

            if extensao == '.xls':
                df = pd.read_excel(caminho_arquivo, engine='xlrd', dtype=str)
            else:
                df = pd.read_excel(caminho_arquivo, engine='openpyxl', dtype=str)

            # Substituir valores NaN por None
            df = df.replace({np.nan: None})

            # Mapear colunas
            mapeamento = self.mapear_colunas_automatico(df)

            # Verificar mapeamento mínimo
            if not mapeamento['nome']:
                self.resultado['erros'].append("Nenhuma coluna de nome identificada na planilha")
                return self.resultado

            self.resultado['total_processado'] = len(df)

            with app.app_context():
                for index, row in df.iterrows():
                    linha = index + 2  # +2 porque Excel começa na linha 1 + cabeçalho

                    try:
                        # Extrair dados
                        dados, erros_linha = self.extrair_dados_linha(row, mapeamento)

                        if erros_linha:
                            for erro in erros_linha:
                                self.resultado['erros'].append(f"Linha {linha}: {erro}")
                            continue

                        # Verificar duplicata
                        aluno_existente, tipo_duplicata = self.verificar_duplicata(dados)

                        if aluno_existente:
                            if modo_importacao == 'adicionar':
                                self.resultado['duplicados'].append(
                                    f"Linha {linha}: {dados['nome']} - Duplicado por {tipo_duplicata}"
                                )
                                continue
                            elif modo_importacao == 'atualizar':
                                # Atualizar aluno existente
                                self._atualizar_aluno(aluno_existente, dados)
                                self.resultado['atualizados'] += 1
                            elif modo_importacao == 'sobrescrever':
                                # Excluir e criar novo
                                db.session.delete(aluno_existente)
                                db.session.commit()
                                self._criar_aluno(dados)
                                self.resultado['importados'] += 1
                        else:
                            # Criar novo aluno
                            self._criar_aluno(dados)
                            self.resultado['importados'] += 1

                        # Commit a cada 50 registros
                        if (self.resultado['importados'] + self.resultado['atualizados']) % 50 == 0:
                            db.session.commit()

                    except Exception as e:
                        self.resultado['erros'].append(f"Linha {linha}: Erro inesperado - {str(e)}")

                # Commit final
                db.session.commit()

            return self.resultado

        except Exception as e:
            self.resultado['erros'].append(f"Erro geral na importação: {str(e)}")
            return self.resultado

    def _criar_aluno(self, dados):
        """Cria novo aluno no banco"""
        aluno = Aluno(
            nome=dados['nome'],
            cpf=dados['cpf'],
            identidade=dados['identidade'],
            data_nascimento=dados['data_nascimento'],
            telefone=dados['telefone'],
            endereco=dados['endereco'],
            bairro=dados['bairro'],
            municipio=dados['municipio'],
            curso=dados['curso'],
            modulo=dados['modulo'],
            periodo=dados['periodo'],
            carga_horaria=dados['carga_horaria'],
            situacao=dados['situacao'],
            pendencia=dados['pendencia']
        )
        db.session.add(aluno)

    def _atualizar_aluno(self, aluno_existente, dados):
        """Atualiza aluno existente"""
        aluno_existente.nome = dados['nome']
        aluno_existente.cpf = dados['cpf']
        aluno_existente.identidade = dados['identidade']
        aluno_existente.data_nascimento = dados['data_nascimento']
        aluno_existente.telefone = dados['telefone']
        aluno_existente.endereco = dados['endereco']
        aluno_existente.bairro = dados['bairro']
        aluno_existente.municipio = dados['municipio']
        aluno_existente.curso = dados['curso']
        aluno_existente.modulo = dados['modulo']
        aluno_existente.periodo = dados['periodo']
        aluno_existente.carga_horaria = dados['carga_horaria']
        aluno_existente.situacao = dados['situacao']
        aluno_existente.pendencia = dados['pendencia']


def obter_previa_planilha(caminho_arquivo, linhas=10):
    """Obtém prévia da planilha para confirmação"""
    try:
        extensao = os.path.splitext(caminho_arquivo)[1].lower()

        if extensao == '.xls':
            df = pd.read_excel(caminho_arquivo, engine='xlrd', nrows=linhas)
        else:
            df = pd.read_excel(caminho_arquivo, engine='openpyxl', nrows=linhas)

        df = df.replace({np.nan: None})

        # Mapear colunas
        importador = ImportadorAvancado()
        mapeamento = importador.mapear_colunas_automatico(df)

        return {
            'sucesso': True,
            'total_linhas': len(df),
            'colunas': list(df.columns),
            'mapeamento': mapeamento,
            'previa': df.head(linhas).to_dict('records')
        }

    except Exception as e:
        return {
            'sucesso': False,
            'erro': str(e)
        }