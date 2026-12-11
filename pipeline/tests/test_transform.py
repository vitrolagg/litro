# region Imports

# region Biblioteca padrão

import re

# endregion

# region Biblioteca de terceiros

import pandas as pd
import pytest

# endregion

# region Funções a serem testadas

from transform import check_header, discard_empty_rows, discard_columns

# Cabeçalho esperado, importado para o teste acompanhar mudanças no transform
from transform import EXPECTED_HEADER

# endregion

# endregion

# region Funções auxiliares

def create_df(columns:list[str]) -> pd.DataFrame:
    """Cria um DataFrame de teste com as colunas recebidas e uma linha de dados"""

    # Uma linha com um valor de texto por coluna, para o DataFrame não ficar vazio
    row = [f"valor {i}" for i in range(len(columns))]

    # Monta o DataFrame com essa única linha e as colunas recebidas
    return pd.DataFrame([row], columns=columns)

# endregion

# region Testes

# Testa se a função check_header devolve o mesmo DataFrame, sem alteração, quando o cabeçalho é o esperado
def test_check_header_returns_same_df_when_header_is_correct():

    # Cria um DataFrame com o cabeçalho esperado
    df = create_df(EXPECTED_HEADER)

    # Guarda uma cópia para comparar o conteúdo depois da chamada
    expected = df.copy()

    # Confere o cabeçalho com a função testada
    result = check_header(df)

    # Verifica se a função devolveu o mesmo objeto recebido, não uma cópia
    assert result is df

    # Verifica se o conteúdo não foi alterado
    pd.testing.assert_frame_equal(result, expected)

# Testa se a função check_header lança erro e cita a coluna quando falta uma coluna
def test_check_header_raises_when_column_is_missing():

    # Cria um DataFrame sem a última coluna esperada
    df = create_df(EXPECTED_HEADER[:-1])

    # Verifica se lança ValueError citando a coluna que falta
    with pytest.raises(ValueError, match=re.escape("Faltando: ['Bandeira']")) as excinfo:

        # Tenta conferir o cabeçalho incompleto
        check_header(df)

    # Nada sobra, então a mensagem não deve falar em colunas sobrando
    assert "Sobrando" not in str(excinfo.value)

# Testa se a função check_header lança erro e cita a coluna quando sobra uma coluna
def test_check_header_raises_when_column_is_extra():

    # Cria um DataFrame com todas as colunas esperadas e uma a mais no fim
    df = create_df(EXPECTED_HEADER + ["Distribuidora"])

    # Verifica se lança ValueError citando a coluna que sobra
    with pytest.raises(ValueError, match=re.escape("Sobrando: ['Distribuidora']")) as excinfo:

        # Tenta conferir o cabeçalho com coluna a mais
        check_header(df)

    # Nada falta, então a mensagem não deve falar em colunas faltando
    assert "Faltando" not in str(excinfo.value)

# Testa se a função check_header cita as duas colunas quando uma coluna é renomeada
def test_check_header_raises_when_column_is_renamed():

    # Troca 'Bandeira' (última coluna) por 'Distribuidora', simulando uma coluna renomeada pela ANP
    df = create_df(EXPECTED_HEADER[:-1] + ["Distribuidora"])

    # Verifica se lança ValueError
    with pytest.raises(ValueError) as excinfo:

        # Tenta conferir o cabeçalho com a coluna renomeada
        check_header(df)

    # Guarda a mensagem do erro para as verificações
    message = str(excinfo.value)

    # A coluna antiga aparece como faltando
    assert "Faltando: ['Bandeira']" in message

    # A coluna nova aparece como sobrando
    assert "Sobrando: ['Distribuidora']" in message

# Testa se a função check_header lança erro quando os nomes são os mesmos, mas a ordem mudou
def test_check_header_raises_when_order_changes():

    # Troca de lugar as duas primeiras colunas, mantendo os mesmos nomes
    header = [EXPECTED_HEADER[1], EXPECTED_HEADER[0]] + EXPECTED_HEADER[2:]

    # Cria o DataFrame com o cabeçalho fora de ordem
    df = create_df(header)

    # Verifica se lança ValueError dizendo que a ordem é diferente
    with pytest.raises(ValueError, match="Ordem diferente") as excinfo:

        # Tenta conferir o cabeçalho fora de ordem
        check_header(df)

    # Guarda a mensagem do erro para as verificações
    message = str(excinfo.value)

    # Os nomes são os mesmos, então a mensagem não fala em colunas faltando
    assert "Faltando" not in message

    # Nem em colunas sobrando
    assert "Sobrando" not in message

# Testa se a função check_header lança erro quando o DataFrame não tem nenhuma coluna
def test_check_header_raises_when_df_has_no_columns():

    # Cria um DataFrame sem nenhuma coluna
    df = pd.DataFrame()

    # Verifica se lança ValueError citando as colunas que faltam
    with pytest.raises(ValueError, match="Faltando") as excinfo:

        # Tenta conferir o cabeçalho vazio
        check_header(df)

    # Todas as 16 colunas esperadas aparecem como faltando
    assert str(EXPECTED_HEADER) in str(excinfo.value)

# Testa se a função discard_empty_rows remove a linha totalmente vazia e mantém as outras, com o índice original
def test_discard_empty_rows_removes_only_fully_empty_rows():

    # DataFrame com a linha do meio totalmente vazia (None vira nulo, como o campo vazio no read_csv)
    df = pd.DataFrame(
        [
            ["SÃO PAULO", "GASOLINA", "6,29"],
            [None, None, None],
            ["CAMPINAS", "ETANOL", "4,19"],
        ],
        columns=["Municipio", "Produto", "Valor de Venda"],
        dtype=str,
    )

    # Resultado esperado: as linhas 0 e 2, mantendo os rótulos originais do índice
    expected = pd.DataFrame(
        [
            ["SÃO PAULO", "GASOLINA", "6,29"],
            ["CAMPINAS", "ETANOL", "4,19"],
        ],
        columns=["Municipio", "Produto", "Valor de Venda"],
        index=[0, 2],
        dtype=str,
    )

    # Remove as linhas vazias com a função testada
    result = discard_empty_rows(df)

    # Verifica se sobraram exatamente as linhas esperadas, com o mesmo índice
    pd.testing.assert_frame_equal(result, expected)

# Testa se a função discard_empty_rows mantém a linha com apenas um campo preenchido
def test_discard_empty_rows_keeps_partially_empty_row():

    # DataFrame com uma linha completa e outra só com o município preenchido
    df = pd.DataFrame(
        [
            ["SÃO PAULO", "GASOLINA", "6,29"],
            ["CAMPINAS", None, None],
        ],
        columns=["Municipio", "Produto", "Valor de Venda"],
        dtype=str,
    )

    # Guarda uma cópia para comparar depois da chamada
    expected = df.copy()

    # Remove as linhas vazias com a função testada
    result = discard_empty_rows(df)

    # Nenhuma linha é totalmente vazia, então as duas ficam
    pd.testing.assert_frame_equal(result, expected)

# Testa se a função discard_columns remove as colunas 'Complemento' e 'Valor de Compra' e mantém as outras
def test_discard_columns_removes_given_columns():

    # DataFrame com as duas colunas descartadas no meio das colunas que ficam
    df = pd.DataFrame(
        [
            ["SÃO PAULO", "LOJA 1", "6,29", "5,10"],
            ["CAMPINAS", None, "4,19", None],
        ],
        columns=["Municipio", "Complemento", "Valor de Venda", "Valor de Compra"],
        dtype=str,
    )

    # Resultado esperado: só as colunas que não foram descartadas, com os mesmos valores
    expected = pd.DataFrame(
        [
            ["SÃO PAULO", "6,29"],
            ["CAMPINAS", "4,19"],
        ],
        columns=["Municipio", "Valor de Venda"],
        dtype=str,
    )

    # Remove as colunas com a função testada, usando a mesma lista do transform
    result = discard_columns(df, columns=["Complemento", "Valor de Compra"])

    # Verifica se as colunas descartadas não aparecem na saída e o resto ficou igual
    pd.testing.assert_frame_equal(result, expected)

# endregion
