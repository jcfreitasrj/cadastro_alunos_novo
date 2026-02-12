import os
import pandas as pd
from datetime import datetime
from app import app, db, Aluno


def importar_de_excel(caminho_arquivo):
    """Importa dados de uma planilha Excel"""
    try:
        # Ler arquivo Excel
        df = pd.read_excel(caminho_arquivo)

        total_importados = 0
        erros = []

        with app.app_context():
            for index, row in df.iterrows():
                try:
                    # Converter dados (ajuste conforme sua planilha)
                    aluno = Aluno(
                        nome=str(row['NOME']).strip().title() if 'NOME' in row else '',
                        cpf=str(row['CPF']).strip() if 'CPF' in row else None,
                        identidade=str(row['IDENTIDADE']).strip() if 'IDENTIDADE' in row else None,
                        telefone=str(row['TELEFONE']).strip() if 'TELEFONE' in row else None,
                        endereco=str(row['ENDERECO']).strip() if 'ENDERECO' in row else None,
                        bairro=str(row['BAIRRO']).strip() if 'BAIRRO' in row else None,
                        municipio=str(row['MUNICIPIO']).strip() if 'MUNICIPIO' in row else 'DUQUE DE CAXIAS',
                        curso=str(row['CURSO']).strip() if 'CURSO' in row else None,
                        modulo=str(row['MODULO']).strip() if 'MODULO' in row else None,
                        periodo=str(row['PERIODO']).strip() if 'PERIODO' in row else None,
                        carga_horaria=str(row['CARGA_HORARIA']).strip() if 'CARGA_HORARIA' in row else None,
                        situacao=str(row['SITUACAO']).strip() if 'SITUACAO' in row else 'ATIVO',
                        pendencia=str(row['PENDENCIA']).strip() if 'PENDENCIA' in row else None
                    )

                    # Tentar converter data de nascimento
                    if 'DATA_NASCIMENTO' in row and pd.notna(row['DATA_NASCIMENTO']):
                        try:
                            if isinstance(row['DATA_NASCIMENTO'], str):
                                aluno.data_nascimento = datetime.strptime(row['DATA_NASCIMENTO'], '%d/%m/%Y')
                            else:
                                aluno.data_nascimento = row['DATA_NASCIMENTO'].to_pydatetime()
                        except:
                            aluno.data_nascimento = None

                    db.session.add(aluno)
                    total_importados += 1

                    # Commitar a cada 50 registros para não sobrecarregar
                    if total_importados % 50 == 0:
                        db.session.commit()
                        print(f"Importados {total_importados} registros...")

                except Exception as e:
                    erros.append(f"Linha {index + 2}: {str(e)}")

            # Commit final
            db.session.commit()

        print(f"\n✅ Importação concluída!")
        print(f"📊 Total de registros importados: {total_importados}")

        if erros:
            print(f"❌ Erros encontrados: {len(erros)}")
            for erro in erros[:10]:  # Mostrar apenas os primeiros 10 erros
                print(f"   - {erro}")

            # Salvar erros em arquivo
            with open('erros_importacao.txt', 'w', encoding='utf-8') as f:
                for erro in erros:
                    f.write(erro + '\n')
            print("📝 Lista completa de erros salva em 'erros_importacao.txt'")

        return total_importados, erros

    except Exception as e:
        print(f"❌ Erro geral na importação: {str(e)}")
        return 0, [str(e)]


if __name__ == '__main__':
    import sys

    if len(sys.argv) != 2:
        print("Uso: python importar_dados.py <caminho_para_planilha.xlsx>")
        sys.exit(1)

    caminho_arquivo = sys.argv[1]

    if not os.path.exists(caminho_arquivo):
        print(f"❌ Arquivo não encontrado: {caminho_arquivo}")
        sys.exit(1)

    print("🚀 Iniciando importação de dados...")
    total, erros = importar_de_excel(caminho_arquivo)