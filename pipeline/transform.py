# region Imports

# region Biblioteca de terceiros

import pandas as pd

# endregion

# endregion

# region Constantes

# Cabeçalho esperado da fonte
EXPECTED_HEADER = [

    # Localização: região, UF e município
    "Regiao - Sigla",
    "Estado - Sigla",
    "Municipio",

    # Identificação do posto
    "Revenda",
    "CNPJ da Revenda",

    # Endereço do posto
    "Nome da Rua",
    "Numero Rua",
    "Complemento",
    "Bairro",
    "Cep",

    # Dados da coleta
    "Produto",
    "Data da Coleta",
    "Valor de Venda",
    "Valor de Compra",
    "Unidade de Medida",
    "Bandeira",
]

# Colunas que recebem upper
UPPER_COLUMNS = [

    # Siglas da região e da UF (tabela state)
    "Regiao - Sigla",
    "Estado - Sigla",

    # Parte da chave da tabela city
    "Municipio",

    # product.name e brand.name são UNIQUE
    "Produto",
    "Bandeira",
]

# endregion

# region Funções auxiliares

def check_header(df:pd.DataFrame) -> pd.DataFrame:
    """Confere se o DataFrame tem as 16 colunas esperadas da fonte.

    As colunas precisam ter os mesmos nomes e estar na mesma ordem
    dos 182 arquivos medidos na exploração. A conferência roda antes
    de qualquer regra de limpeza: se a ANP mudar o layout, o erro
    aparece logo no início, com uma mensagem clara, em vez de virar
    um KeyError no meio de uma regra ou uma coluna vazia sem aviso.

    Args:
        df: DataFrame devolvido pelo read_raw.

    Returns:
        O mesmo DataFrame recebido, sem alteração.

    Raises:
        ValueError: Quando as colunas forem diferentes das esperadas
            (nome, quantidade ou ordem).
    """

    # Converte o Index do pandas para lista
    header = list(df.columns)

    # Se o cabeçalho for igual ao esperado (nome, quantidade e ordem)
    if header == EXPECTED_HEADER:

        # Devolve o DataFrame sem alteração
        return df

    # Colunas esperadas que não vieram no arquivo, na ordem do cabeçalho esperado
    missing = [column for column in EXPECTED_HEADER if column not in header]

    # Colunas do arquivo que não eram esperadas, na ordem em que aparecem no arquivo
    extra = [column for column in header if column not in EXPECTED_HEADER]

    # Começa a mensagem com o resumo do problema
    message = "Cabeçalho diferente do esperado."

    # Se faltar alguma coluna
    if missing:

        # Acrescenta à mensagem quais colunas faltam
        message += f"\nFaltando: {missing}"

    # Se sobrar alguma coluna
    if extra:

        # Acrescenta à mensagem quais colunas sobram
        message += f"\nSobrando: {extra}"

    # Se não falta nem sobra nada, os nomes são os mesmos e só a ordem mudou
    if not missing and not extra:

        # Acrescenta à mensagem as duas ordens, para comparar
        message += f"\nOrdem diferente.\nEsperada: {EXPECTED_HEADER}\nEncontrada: {header}"

    # Interrompe com a mensagem montada
    raise ValueError(message)

# endregion

# region Regras de limpeza

# Ordem 1
def discard_empty_rows(df:pd.DataFrame) -> pd.DataFrame:
    """Remove as linhas com todos os campos vazios.

    Uma linha só parcialmente vazia é mantida: apenas as linhas sem
    nenhum valor preenchido são descartadas.

    Args:
        df: DataFrame lido pelo read_raw.

    Returns:
        DataFrame sem as linhas totalmente vazias.
    """

    return df.dropna(how="all")

# Ordem 2
def discard_columns(df:pd.DataFrame, columns:list[str]) -> pd.DataFrame:
    """Remove do DataFrame as colunas recebidas em columns.

    No pipeline, as colunas descartadas são 'Complemento' e
    'Valor de Compra', que nenhuma pergunta do escopo usa.

    Args:
        df: DataFrame com as colunas originais da fonte.
        columns: Nomes das colunas a serem removidas.

    Returns:
        DataFrame sem as colunas informadas.
    """

    return df.drop(columns=columns)

# Ordem 3.1
def strip_columns(df:pd.DataFrame) -> pd.DataFrame:
    """Remove os espaços do início e do fim em todas as colunas.

    Os espaços do meio do texto são mantidos e os campos nulos
    continuam nulos. Precisa rodar antes das conversões de data e
    preço, porque usa os métodos .str, que só funcionam enquanto as
    colunas são texto.

    Args:
        df: DataFrame com todas as colunas em texto.

    Returns:
        DataFrame com o texto de todas as colunas sem espaços nas pontas.
    """

    # Para cada coluna do DataFrame
    for column in df.columns:

        # Tira os espaços das pontas (valor nulo continua nulo)
        df[column] = df[column].str.strip()

    # Devolve o DataFrame com as colunas padronizadas
    return df

# Ordem 3.2
def normalize_column(df:pd.DataFrame, columns:list[str]) -> pd.DataFrame:
    """Passa para maiúsculas o texto das colunas recebidas em columns.

    Os acentos são mantidos. As demais ficam como estão.

    Args:
        df: DataFrame que contém as colunas.
        columns: Nomes das colunas a serem passadas para maiúsculas.

    Returns:
        DataFrame com as colunas informadas em maiúsculas.
    """

    # Para cada coluna informada
    for column in columns:

        # Passa o texto para maiúsculas (acentos mantidos, nulo continua nulo)
        df[column] = df[column].str.upper()

    # Devolve o DataFrame com as colunas padronizadas
    return df

# Ordem 4
def convert_date(df:pd.DataFrame) -> pd.DataFrame:
    """Converte a coluna 'Data da Coleta' de texto para data.

    A conversão usa o formato explícito '%d/%m/%Y' (dia/mês/ano). Sem
    o formato, o pandas tentaria adivinhar com o mês primeiro, e
    '01/07/2004' viraria 7 de janeiro sem nenhum erro.

    Args:
        df: DataFrame com a coluna 'Data da Coleta' em texto.

    Returns:
        DataFrame com a coluna 'Data da Coleta' do tipo datetime64.
    """

    pass

# Ordem 5
def convert_price(df:pd.DataFrame) -> pd.DataFrame:
    """Converte a coluna 'Valor de Venda' de texto para número.

    A fonte usa vírgula como separador decimal ('6,29'), então a
    vírgula é trocada por ponto antes da conversão.

    Args:
        df: DataFrame com a coluna 'Valor de Venda' em texto.

    Returns:
        DataFrame com a coluna 'Valor de Venda' numérica.
    """

    pass

# Ordem 6
def discard_invalid_prices(df:pd.DataFrame) -> pd.DataFrame:
    """Remove as linhas com 'Valor de Venda' zero ou negativo.

    Nenhuma linha do histórico tem preço inválido, mas a regra fica
    como proteção para arquivos novos.

    Args:
        df: DataFrame com a coluna 'Valor de Venda' já numérica.

    Returns:
        DataFrame só com as linhas de preço maior que zero.
    """

    pass

# Ordem 7
def normalize_cnpj(df:pd.DataFrame) -> pd.DataFrame:
    """Mantém só os dígitos da coluna 'CNPJ da Revenda'.

    A fonte escreve o CNPJ de dois jeitos: com pontuação
    ('12.345.678/0001-90') e sem ('12345678000190'). Depois da
    padronização, o mesmo posto tem sempre o mesmo CNPJ.

    Args:
        df: DataFrame com a coluna 'CNPJ da Revenda' em texto.

    Returns:
        DataFrame com a coluna 'CNPJ da Revenda' só com dígitos.
    """

    pass

# Ordem 8
def normalize_unit(df:pd.DataFrame) -> pd.DataFrame:
    """Padroniza a grafia da coluna 'Unidade de Medida'.

    A unidade 'R$ / m3' é trocada por 'R$ / m³', a grafia usada na
    maioria dos arquivos. As demais unidades não mudam.

    Args:
        df: DataFrame com a coluna 'Unidade de Medida'.

    Returns:
        DataFrame com a coluna 'Unidade de Medida' padronizada.
    """

    pass

# Ordem 9
def discard_duplicates(df:pd.DataFrame) -> pd.DataFrame:
    """Remove as linhas repetidas pela chave CNPJ + produto + data.

    A chave usa as colunas 'CNPJ da Revenda', 'Produto' e
    'Data da Coleta', a mesma da chave primária da tabela price.
    Quando a chave se repete, fica a primeira ocorrência, mesmo que
    algum outro campo seja diferente.

    Args:
        df: DataFrame sem linhas vazias e com o CNPJ já padronizado.

    Returns:
        DataFrame com uma única linha por chave.
    """

    pass

# endregion

# region Transformação

def transform(df:pd.DataFrame) -> pd.DataFrame:
    """Limpa e tipa o DataFrame bruto de um arquivo da ANP.

    Aplica as regras de limpeza do explorer/README.md na ordem da
    especificação e renomeia as colunas para os nomes do banco. A
    ordem importa: as linhas vazias saem antes da busca por
    duplicatas, e o CNPJ é padronizado antes de ser usado na chave.

    É uma função pura: não lê nem grava arquivos. A separação nas
    tabelas do banco (state, city, product, brand, station, price)
    fica a cargo do load.

    Args:
        df: DataFrame devolvido pelo read_raw, com todas as colunas
            em texto e os nomes originais da fonte.

    Returns:
        DataFrame único (plano), limpo, tipado e com os nomes de
        coluna do banco.
    """

    # Verifica o cabeçalho do DataFrame
    df = check_header(df)

    # Discarta as linhas vazias
    df = discard_empty_rows(df)

    # Discarta as colunas que não são usadas no pipeline
    df = discard_columns(df, columns=["Complemento", "Valor de Compra"])

    # Tira os espaços das pontas em todas as colunas
    df = strip_columns(df)

    # Passa para maiúsculas as colunas que identificam um registro no banco
    df = normalize_column(df, columns=UPPER_COLUMNS)

# endregion
