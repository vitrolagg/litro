# region Imports

# region Biblioteca padrão

from pathlib import Path
import zipfile

# endregion

# region Biblioteca de terceiros

import pandas as pd
import pytest

# endregion

# region Funções a serem testadas

from extract import build_raw_path, unzip_csv, find_encoding, read_raw

# Tamanho do pedaço lido pelo find_encoding, importado para o teste acompanhar mudanças no extract
from extract import ENCODING_CHUNK_SIZE

# endregion

# endregion

# region Constantes

# Conteúdo (texto) de um CSV pequeno no formato da ANP
CSV_TEXT = (

    # Cabeçalho com as 16 colunas, igual nos 182 arquivos da exploração
    "Regiao - Sigla;Estado - Sigla;Municipio;Revenda;CNPJ da Revenda;Nome da Rua;Numero Rua;"
    "Complemento;Bairro;Cep;Produto;Data da Coleta;Valor de Venda;Valor de Compra;"
    "Unidade de Medida;Bandeira\n"

    # Linha de dados fictícia, com acento no município e na revenda, Complemento e Valor de Compra vazios
    "SE;SP;SÃO PAULO;AUTO POSTO SÃO JOÃO LTDA;12.345.678/0001-90;AVENIDA PAULISTA;1000;"
    ";BELA VISTA;01310-100;GASOLINA;15/01/2026;6,29;;"
    "R$ / litro;VIBRA ENERGIA\n"

)

# O mesmo CSV gravado em cp1252
CSV_BYTES_CP1252 = CSV_TEXT.encode("cp1252")

# O mesmo CSV gravado em UTF-8 com BOM
CSV_BYTES_UTF8_SIG = CSV_TEXT.encode("utf-8-sig")

# O mesmo CSV gravado em UTF-8 sem BOM
CSV_BYTES_UTF8 = CSV_TEXT.encode("utf-8")

# Bytes inválidos em UTF-8 e em cp1252, válidos só em latin-1
BYTES_ONLY_LATIN1 = b"abc\x81def\n"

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

# Testa se a função find_encoding devolve o primeiro encoding da lista que decodifica o arquivo
@pytest.mark.parametrize(
    "content, expected",
    [
        # UTF-8 com BOM: o primeiro da lista já serve
        (CSV_BYTES_UTF8_SIG, "utf-8-sig"),

        # UTF-8 sem BOM: o utf-8-sig também lê arquivo sem BOM, então continua sendo o primeiro
        (CSV_BYTES_UTF8, "utf-8-sig"),

        # cp1252: o 'Ã' vira um byte que não forma caractere válido em UTF-8, então cai no segundo
        (CSV_BYTES_CP1252, "cp1252"),

        # Byte 0x81: inválido em UTF-8 e em cp1252, só o latin-1 aceita
        (BYTES_ONLY_LATIN1, "latin-1"),
    ],
    ids=["utf8_com_bom", "utf8_sem_bom", "cp1252", "latin1"],
)
def test_find_encoding_detects_encoding(tmp_path, content, expected):

    # Monta o caminho do arquivo de teste na pasta temporária
    path = tmp_path / "dados.csv"

    # Grava os bytes do caso atual no arquivo
    path.write_bytes(content)

    # Verifica se o encoding detectado é o esperado para esses bytes
    assert find_encoding(path) == expected

# Testa se a função find_encoding reconhece UTF-8 quando um caractere fica dividido entre dois pedaços lidos
def test_find_encoding_utf8_char_split_between_chunks(tmp_path):

    # Monta o caminho do arquivo de teste na pasta temporária
    path = tmp_path / "dados.csv"

    # Preenche o primeiro pedaço deixando 1 byte livre, então o 'Ã' (2 bytes em UTF-8) fica dividido
    content = b"a" * (ENCODING_CHUNK_SIZE - 1) + "Ã".encode("utf-8") + b"\n"    # o primeiro byte no fim do pedaço 1 e o segundo no começo do pedaço 2

    # Grava os bytes no arquivo
    path.write_bytes(content)

    # Sem o decodificador incremental, o pedaço 1 terminaria num caractere pela metade e o UTF-8 seria descartado
    assert find_encoding(path) == "utf-8-sig"

# Testa se a função read_raw lê os arquivos nos dois encodings principais e devolve o mesmo conteúdo
@pytest.mark.parametrize(
    "content",
    [CSV_BYTES_CP1252, CSV_BYTES_UTF8_SIG],
    ids=["cp1252", "utf8_com_bom"],
)
def test_read_raw_decodes_text_correctly(tmp_path, content):

    # Monta o caminho do arquivo de teste na pasta temporária
    path = tmp_path / "dados.csv"

    # Grava os bytes do caso atual no arquivo
    path.write_bytes(content)

    # Lê o arquivo com a função testada
    df = read_raw(path)

    # O BOM não pode aparecer grudado no nome da primeira coluna
    assert df.columns[0] == "Regiao - Sigla"

    # O CSV tem 16 colunas e 1 linha de dados
    assert df.shape == (1, 16)

    # Os acentos precisam sair certos, independente do encoding do arquivo
    assert df.loc[0, "Municipio"] == "SÃO PAULO"
    assert df.loc[0, "Revenda"] == "AUTO POSTO SÃO JOÃO LTDA"

# Testa se a função read_raw não converte nenhum valor: tudo continua texto, como está no arquivo
def test_read_raw_keeps_everything_as_text(tmp_path):

    # Monta o caminho do arquivo de teste na pasta temporária
    path = tmp_path / "dados.csv"

    # Grava o CSV em cp1252 no arquivo
    path.write_bytes(CSV_BYTES_CP1252)

    # Lê o arquivo com a função testada
    df = read_raw(path)

    # Pega a única linha de dados, sem os campos vazios
    row = df.loc[0].dropna()

    # Para cada valor preenchido da linha
    for column, value in row.items():

        # Verifica se o valor é str (a mensagem diz qual coluna falhou, se falhar)
        assert isinstance(value, str), f"Coluna '{column}' veio como {type(value).__name__}"

    # Números continuam exatamente como estão no arquivo, sem conversão
    assert df.loc[0, "Numero Rua"] == "1000"
    assert df.loc[0, "Valor de Venda"] == "6,29"
    assert df.loc[0, "Data da Coleta"] == "15/01/2026"

    # Campos vazios no arquivo viram nulo (o read_csv faz isso por padrão)
    assert pd.isna(df.loc[0, "Complemento"])
    assert pd.isna(df.loc[0, "Valor de Compra"])

# endregion