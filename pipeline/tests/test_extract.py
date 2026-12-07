# region Imports

# region Biblioteca padrão

from pathlib import Path
import zipfile

# endregion

# region Biblioteca de terceiros

import pytest

# endregion

# region Funções a serem testadas

from extract import build_raw_path, unzip_csv

# endregion

# endregion

# region Constantes

# Conteúdo de um CSV pequeno no formato da ANP
CSV_BYTES_CP1252 = (

    # Cabeçalho com as 16 colunas, igual nos 182 arquivos da exploração
    "Regiao - Sigla;Estado - Sigla;Municipio;Revenda;CNPJ da Revenda;Nome da Rua;Numero Rua;"
    "Complemento;Bairro;Cep;Produto;Data da Coleta;Valor de Venda;Valor de Compra;"
    "Unidade de Medida;Bandeira\n"

    # Linha de dados fictícia, com acento no município e na revenda, Complemento e Valor de Compra vazios
    "SE;SP;SÃO PAULO;AUTO POSTO SÃO JOÃO LTDA;12.345.678/0001-90;AVENIDA PAULISTA;1000;"
    ";BELA VISTA;01310-100;GASOLINA;15/01/2026;6,29;;"
    "R$ / litro;VIBRA ENERGIA\n"

).encode("cp1252")

# endregion

# region Funções auxiliares

def create_zip(dir_path:Path, content:dict[str, bytes]) -> Path:
    """Cria um zip de teste em dir_path com os arquivos de content (nome -> bytes) e devolve o caminho do zip"""

    # Monta o caminho do zip dentro da pasta recebida
    path = dir_path / "teste.zip"

    # Abre (cria) o zip no modo escrita
    with zipfile.ZipFile(path, "w") as z:

        # Para cada arquivo descrito no dicionário
        for name, data in content.items():

            # Grava o arquivo dentro do zip com o nome e os bytes recebidos
            z.writestr(name, data)

    # Devolve o caminho do zip para o teste usar
    return path

# endregion

# region Testes

# Testa se a função build_raw_path constrói o caminho correto para o arquivo CSV
def test_build_raw_path_correctly():

    path = build_raw_path(
        raw_dir='raw',
        source="semiannual",
        category="GLP",
        period="1º semestre de 2026"
    )

    assert path == Path("raw/semiannual/GLP/1º semestre de 2026.csv")

# Testa se a função unzip_csv extrai corretamente um único CSV de um zip, sem alterar o conteúdo do CSV
def test_unzip_csv_extracts_single_csv_unchanged(tmp_path):

    # Cria, na pasta temporária do teste, um zip com um único CSV e guarda o caminho do zip
    zip_path = create_zip(tmp_path, {"dados.csv": CSV_BYTES_CP1252})

    # Monta o caminho onde o CSV extraído será gravado, também na pasta temporária
    output_path = tmp_path / "extraido.csv"

    # Extrai o CSV do zip para o caminho de saída (a função não retorna nada, só grava o arquivo)
    unzip_csv(zip_path=zip_path, output_path=output_path)

    # Lê os bytes do arquivo extraído e verifica se são idênticos aos que foram colocados no zip
    assert output_path.read_bytes() == CSV_BYTES_CP1252

# Testa se a função unzip_csv lança erro quando o zip não tem nenhum CSV
def test_unzip_csv_raises_when_no_csv(tmp_path):

    # Cria um zip só com um arquivo que não é CSV, para exercitar o filtro por extensão
    zip_path = create_zip(tmp_path, {"leiame.txt": b"nao sou um csv"})

    # Monta o caminho de saída, que não deve ser usado porque a função falha antes
    output_path = tmp_path / "extraido.csv"

    # Verifica se a chamada lança ValueError (o teste falha se o erro não for lançado)
    with pytest.raises(ValueError):

        # Tenta extrair o CSV de um zip que não tem CSV
        unzip_csv(zip_path=zip_path, output_path=output_path)

    # Garante que nenhum arquivo de saída foi criado
    assert not output_path.exists()

# Testa se a função unzip_csv lança erro quando o zip tem mais de um CSV
def test_unzip_csv_raises_when_multiple_csvs(tmp_path):

    # Cria um zip com dois CSVs (o conteúdo não importa, a função falha antes de ler)
    zip_path = create_zip(tmp_path, {"a.csv": CSV_BYTES_CP1252, "b.csv": CSV_BYTES_CP1252})

    # Monta o caminho de saída, que não deve ser usado porque a função falha antes
    output_path = tmp_path / "extraido.csv"

    # Verifica se a chamada lança ValueError (o teste falha se o erro não for lançado)
    with pytest.raises(ValueError):

        # Tenta extrair o CSV de um zip ambíguo, com mais de um CSV
        unzip_csv(zip_path=zip_path, output_path=output_path)

    # Garante que nenhum arquivo de saída foi criado
    assert not output_path.exists()

# endregion