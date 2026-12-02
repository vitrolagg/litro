"""Funções auxiliares genéricas"""

# region Imports

# Biblioteca padrão
import csv
import time
from pathlib import Path

# Biblioteca de terceiros
import pandas as pd

# endregion

# region Impressão

class Report:
    """Prepara e grava o resultado da exploração"""

    def __init__(self):
        """Inicializador da classe."""

        # Linhas do relatório para salvar em markdown
        self.lines = []

    def line(self, text: str = '') -> None:
        """Mostra no terminal e guarda a linha"""

        # Mostra no terminal
        print(text)

        # Adiciona linha à lista
        self.lines.append(text)

    def title(self, text: str) -> None:
        """Mostra e guarda o título de uma etapa, centralizado numa linha de '='."""

        # Linha em branco para separar da etapa anterior
        self.line()

        # Texto centralizado numa linha de '='
        centered = f' {text} '.center(80, '=')

        # No terminal: só a linha de '='
        print(centered)

        # No arquivo: a mesma linha como título de markdown
        self.lines.append(f'## {centered}')

        # Linha em branco antes do conteúdo da etapa
        self.line()

    def table(self, df: pd.DataFrame, index: bool = True, floatfmt: str = '.1f') -> None:
        """Mostra no terminal e guarda um DataFrame como tabela markdown, seguida de uma linha em branco.

        O formato markdown deixa a tabela legível no terminal e no report.md.

        Args:
            df: Tabela a mostrar.
            index: Se o índice do DataFrame aparece como primeira coluna.
            floatfmt: Formato dos números decimais. Padrão: uma casa decimal.
        """

        # Converte para markdown, mostra e guarda
        self.line(df.to_markdown(index=index, floatfmt=floatfmt))

        # Linha em branco depois da tabela
        self.line()

    def save(self, path) -> None:
        """Salva o resultado da exploração em um markdown"""

        # Tira as linhas vazias: a separação entre os itens é feita no join abaixo
        lines = [line for line in self.lines if line]

        # Junta com uma linha em branco entre cada item, para o markdown não juntar linhas seguidas
        Path(path).write_text('\n\n'.join(lines) + '\n', encoding='utf-8')

# endregion

# region Formatação

def format_mb(value: float) -> str:
    """Formata um tamanho em MB como texto legível.

    Usa GB quando o valor passa de 1024 MB e MB caso contrário,
    sempre com duas casas decimais.

    Args:
        value: Tamanho em megabytes.

    Returns:
        Texto com o valor e a unidade.
    """

    return f"{value/1024:.2f} GB" if value > 1024 else f"{value:.2f} MB"

def format_time(value: float) -> str:
    """Recebe um valor de tempo em segundos e retorna o texto formatado e convertido
    
    Args:
        value: Valor em segundos. Tipo float
    
    Returns:
        Texto com o valor formatado com a unidade de medida e convertido.
    
    Raises:
        ValueError: Quando o valor de tempo recebido é negativo.
    """

    # Se o tempo for negativo
    if value < 0:

        # Lança ValueError
        raise ValueError(f'O tempo não pode ser negativo: {value}')

    # Se estiver na casa dos segundos
    if value < 60:

        # Se estiver na casa do plural
        if value >= 2:
        
            return f'{value:.2f} segundos'
        else:
        
            return f'{value:.2f} segundo'

    # Se estiver na casa dos minutos
    elif value >= 60 and value < 3600:

        # Converte o valor para minutos
        result = value / 60


        # Se estiver na casa do plural
        if result >= 2:
        
            return f'{result:.2f} minutos'
        else:
        
            return f'{result:.2f} minuto'

    # Se estiver na casa das horas
    elif value >= 3600:
    
        # Converte o valor para horas
        result = value / 3600

        # Se estiver na casa do plural
        if result >= 2:
        
            return f'{result:.2f} horas'
        else:
        
            return f'{result:.2f} hora'

def remove_accents(column: pd.Series) -> pd.Series:
    """Tira os acentos de uma coluna de texto.

    O NFKD separa a letra do acento ('Â' vira 'A' + '^'). O encode para ASCII com
    errors='ignore' descarta o que não existe no ASCII, e o decode volta os bytes para texto.

    Atenção: além dos acentos, o encode também apaga qualquer outro caractere fora do
    ASCII, como o apóstrofo curvo (’) e o º.
    """

    return column.str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('ascii')

# endregion

# region Leitura dos arquivos

def find_delimiter(path, sample_size=64 * 1024) -> str | None:
    """Encontra o delimitador de um arquivo

    Usa a classe Sniffer da biblioteca csv para procurar o delimitador,
    entre os delimitadores passados para o método sniff. Retorna None se o sniffer não encontrar.

    Args:
        path: Caminho para o arquivo.\n
        sample_size: Quantidade de caracteres lidos no início do arquivo. Opcional

    Returns:
        O delimitador em formato str ou None

    """

    # Abre o arquivo passado no path
    with open(path, encoding='utf-8', newline='') as f:

        # Lê amostra
        sample = f.read(sample_size)

    try:

        # Restringe a candidatos plausíveis
        return csv.Sniffer().sniff(sample, delimiters=';,|\t').delimiter

    # Se o sniffer não encontrar o delimitador
    except csv.Error:

        # Não conseguiu decidir
        return None

def read_header(path) -> tuple[str, ...]:
    """Lê a primeira linha do arquivo e devolve os nomes das colunas."""

    # Abre o arquivo no caminho recebido
    with open(path, encoding='utf-8', newline='') as f:

        # Como o único delimitador encontrado durante a exploração foi ';', ele foi escolhido como padrão
        reader = csv.reader(f, delimiter=';')

        # Retorna uma tupla contendo apenas a primeira linha. Cada item é o cabeçalho de uma coluna
        return tuple(next(reader))

def find_shapes(column:pd.Series) -> dict:
    """Conta os formatos de texto de uma coluna, sem supor nenhum formato.

    Troca cada dígito por 9, então dados escritos do mesmo jeito ficam iguais.
    Campos vazios ficam de fora porque já foram contados como nulos.

    Args:
        column: Coluna com os valores, como str.

    Returns:
        Dict com os formatos encontrados e a quantidade de linhas.
    """

    # Troca cada dígito por 9, o que sobra é o desenho do formato
    shapes = column.str.replace(pat=r'\d', repl='9', regex=True)

    # Conta as linhas de cada desenho e transforma em dicionário
    return shapes.value_counts().to_dict()

def count_date_failures(column: pd.Series, date_format: str) -> int:
    """Conta as datas que não convertem com o formato informado.

    Falha é o campo preenchido que vira NaT na conversão. Campo vazio
    também vira NaT, mas não conta, porque já foi contado como nulo.

    Args:
        column: Coluna de datas, como texto.
        date_format: Formato usado na conversão, como '%d/%m/%Y'.

    Returns:
        Quantidade de linhas que falharam.
    """

    # Converte para data. O que não seguir o formato vira NaT
    dates = pd.to_datetime(column, format=date_format, errors='coerce')

    # Falha: o texto estava preenchido e mesmo assim virou NaT
    return int((column.notna() & dates.isna()).sum())

def count_number_failures(column: pd.Series) -> int:
    """Conta os valores que não convertem para número com vírgula decimal.

    A vírgula é trocada por ponto antes da conversão, porque o pandas só
    entende o ponto como separador decimal. Falha é o campo preenchido que
    vira NaN na conversão. Campo vazio também vira NaN, mas não conta,
    porque já foi contado como nulo.

    Args:
        column: Coluna de números, como texto.

    Returns:
        Quantidade de linhas que falharam.
    """

    # Troca a vírgula decimal por ponto. regex=False: a vírgula é procurada como texto literal
    dotted = column.str.replace(',', '.', regex=False)

    # Converte para número. O que não for número vira NaN
    numbers = pd.to_numeric(dotted, errors='coerce')

    # Falha: o texto estava preenchido e mesmo assim virou NaN
    return int((column.notna() & numbers.isna()).sum())

def count_digit_length_failures(column: pd.Series, length: int) -> int:
    """Conta os valores que não têm a quantidade de dígitos esperada.

    Tira tudo o que não é dígito (pontuação, espaços ou qualquer outro
    caractere) e confere se sobra a quantidade esperada. Não converte
    para número porque o valor é um identificador, como o CNPJ: a
    conversão apagaria os zeros à esquerda. Campo vazio não conta,
    porque já foi contado como nulo.

    Args:
        column: Coluna com os valores, como texto.
        length: Quantidade de dígitos esperada, como 14 para o CNPJ.

    Returns:
        Quantidade de linhas que falharam.
    """

    # Remove tudo que não é dígito: pontuação, espaços ou qualquer outro caractere
    just_digit = column.str.replace(r'\D', '', regex=True)

    # True onde a quantidade de dígitos é diferente da esperada
    wrong_length = just_digit.str.len() != length

    # Falha: o texto estava preenchido e mesmo assim não tem a quantidade de dígitos esperada
    return int((column.notna() & wrong_length).sum())

def find_values(value: pd.Series | pd.DataFrame) -> dict:
    """Conta as linhas de cada valor da coluna de um DataFrame, como está escrito no arquivo.

    Também aceita mais de uma coluna (um DataFrame). Nesse caso, conta cada combinação de valores.

    Args:
        value: Coluna com os valores, como texto, ou DataFrame com as colunas a combinar.

    Returns:
        Dict com cada valor encontrado e a quantidade de linhas. Campos vazios ficam de fora.
        Com mais de uma coluna, a chave é uma tupla, ex.: ('GO', 'GOIÂNIA').
    """

    return value.value_counts().to_dict()

def count_error_pricing(price: pd.Series, product: pd.Series) -> dict:
    """Conta, por produto, os preços que convertem mas não fazem sentido: zero ou negativo.

    Preço que não converte (NaN) fica de fora, porque já foi contado em venda_falhas.
    Preço vazio também fica de fora, porque já foi contado nos nulos.

    Args:
        price: Coluna Valor de Venda, como texto.
        product: Coluna Produto, como texto.

    Returns:
        Dict com cada produto e a quantidade de preços inválidos. Produto sem erro não aparece.
    """

    # Troca a vírgula decimal por ponto e converte. O que não for número vira NaN
    numbers = pd.to_numeric(price.str.replace(',', '.', regex=False), errors='coerce')

    # True onde o preço converteu e é zero ou negativo
    invalid = numbers.notna() & (numbers <= 0)

    # Pega o produto só das linhas inválidas e conta cada um
    return product[invalid].value_counts().to_dict()

def count_duplicates(frame:pd.DataFrame, keys: list[str] | None = None) -> tuple[int, int]:
    '''Conta as linhas duplicadas de um DataFrame, com base nas chaves passadas.

        Quando keys = None o retorno é a comparação de todas as colunas.
    '''
    
    return int(frame.duplicated(subset=keys).sum())

def profile_file(path) -> dict:
    """Lê um arquivo uma vez e devolve tudo o que a exploração mede nele.

    Na leitura foi padronizado o uso do separador ';' e o encoding UTF-8
    para todos os arquivos, decisão tomada a partir da etapa de formato físico.

    Conta como ausente o campo vazio e o campo que só tem espaços.
    O read_csv já transforma o campo vazio em nulo, mas mantém o campo
    só com espaços como texto, então ele é contado à parte.

    Args:
        path: Caminho para o arquivo

    Returns:
        Dict com as medições. Chaves:
            'segundos': Tempo de leitura, em segundos. \n
            'memoria_mb': Memória ocupada pelo DataFrame do arquivo, em MB. \n
            'linhas': Quantidade de linhas do arquivo, sem o cabeçalho. \n
            'linhas_vazias': Quantidade de linhas com todos os campos ausentes. \n
            'nulos': Dict com o nome de cada coluna e a quantidade de valores ausentes. \n
            'datas': Dict com cada formato da Data da Coleta e a quantidade de linhas. \n
            'datas_falhas': Quantidade de datas que não convertem com '%d/%m/%Y'. \n
            'venda': Dict com cada formato do Valor de Venda e a quantidade de linhas. \n
            'venda_falhas': Quantidade de valores de venda que não convertem para número. \n
            'cnpj': Dict com cada formato do CNPJ da Revenda e a quantidade de linhas. \n
            'cnpj_falhas': Quantidade de CNPJs que não têm 14 dígitos. \n
            'regioes': Dict com cada valor da Regiao - Sigla e a quantidade de linhas. \n
            'ufs': Dict com cada valor da coluna Estado - Sigla e a quantidade de linhas. \n
            'municipios': Dict com cada par (Estado - Sigla, Municipio) e a quantidade de linhas. \n
            'produto': Dict com cada valor da coluna Produto e a quantidade de linhas. \n
            'medida': Dict com cada valor da coluna Unidade de Medida e a quantidade de linhas. \n
            'bandeira': Dict com cada valor da coluna Bandeira e a quantidade de linhas. \n
            'duplicatas_exatas': Quantidade de linhas completamente duplicadas. \n
            'duplicatas_chaves': Quantidade de linhas duplicadas considerando apenas as colunas especificadas. \n
            'preco_errado': Quantidade de preços que convertem mas não fazem sentido, como 0 ou negativo. \n
            'erro': Mensagem do erro, se a leitura falhar, ou None. \n

        Se a leitura falhar (ParserError ou UnicodeDecodeError), todas as
        medições vêm como None e 'erro' traz a mensagem.
    """

    # Inicia o contador antes de ler o arquivo
    start = time.perf_counter()

    try:

        # Lê o arquivo inteiro, com todas as colunas como texto
        df = pd.read_csv(path, sep=';', dtype=str, encoding='utf-8')

    # Se o arquivo não puder ser lido, devolve só a mensagem do erro
    except (pd.errors.ParserError, UnicodeDecodeError) as e:

        return {
            'segundos': None, 
            'memoria_mb': None, 
            'linhas': None, 
            'linhas_vazias': None, 
            'nulos': None, 
            'datas' : None, 
            'datas_falhas' : None, 
            'venda' : None,
            'venda_falhas' : None,
            'cnpj' : None,
            'cnpj_falhas' : None,
            'regioes' : None,
            'ufs' : None,
            'municipios' : None,
            'produto' : None,
            'medida' : None,
            'bandeira' : None,
            'preco_errado' : None,
            'duplicatas_exatas' : None,
            'duplicatas_chaves' : None,
            'erro': str(e)
            }

    # Diferença entre o contador do final da leitura e o contador do começo
    seconds = time.perf_counter() - start

    # Memória ocupada pelo DataFrame do arquivo. Em MB
    memory_mb = df.memory_usage(deep=True).sum() / 1024 ** 2

    # Quantidade de linhas do DataFrame
    rows = len(df)

    # True onde o campo veio vazio (o read_csv transformou em nulo)
    empty = df.isna()

    # True onde o campo só tem espaços. isspace() é False para texto vazio, mas esse caso já está coberto pelo isna()
    blank = df.apply(lambda column: column.str.isspace())

    # Ausente é o campo vazio OU só com espaços
    missing = empty | blank

    # Soma os True de cada coluna e transforma em dicionário: nome da coluna -> quantidade
    nulls = missing.sum().to_dict()

    # Linhas em que todos os campos estão ausentes. all(axis=1) olha a linha inteira
    empty_rows = int(missing.all(axis=1).sum())

    # Formatos de data encontrados no arquivo.
    date_shapes = find_shapes(df['Data da Coleta'])

    # Formatos de valor (moeda) encontrados no valor de venda
    sale_value_shapes = find_shapes(df['Valor de Venda'])

    # Datas que não convertem com o formato dia/mês/ano, o único encontrado na exploração
    date_failures = count_date_failures(df['Data da Coleta'], '%d/%m/%Y')

    # Valores de venda que não convertem para número, trocando a vírgula decimal por ponto
    sale_value_failures = count_number_failures(df['Valor de Venda'])

    # Formatos de CNPJ encontrados no arquivo
    cnpj_shapes = find_shapes(df['CNPJ da Revenda'])

    # CNPJs que não têm 14 dígitos depois de tirar a pontuação
    cnpj_failures = count_digit_length_failures(df['CNPJ da Revenda'], 14)

    # Valores da Regiao - Sigla encontrados no arquivo, com a quantidade de linhas de cada um
    regions = find_values(df['Regiao - Sigla'])

    # Valores de UFs encontrados no arquivo, com a quantidade de linhas de cada um
    ufs = find_values(df['Estado - Sigla'])

    # Pares UF + município encontrados no arquivo, como estão escritos e com a quantidade de linhas de cada um
    cities = find_values(df[['Estado - Sigla', 'Municipio']])

    # Valores de produto encontrados no arquivo.
    product = find_values(df['Produto'])

    # Unidades de medida encontradas no arquivo
    measurement = find_values(df['Unidade de Medida'])

    # Valores de bandeira encontrados no arquivo
    brand = find_values(df['Bandeira'])

    # Quantidade de preços que convertem mas não fazem sentido
    princing_errors = count_error_pricing(df['Valor de Venda'], df['Produto'])

    # Quantidade de linhas completamente duplicadas
    exact_duplicates = count_duplicates(df)

    # Quantidade de linhas duplicadas considerando apenas as chaves
    key_duplicates = count_duplicates(df, ['CNPJ da Revenda', 'Produto', 'Data da Coleta'])

    return {
        'segundos': seconds, 
        'memoria_mb': memory_mb, 
        'linhas': rows, 
        'linhas_vazias': empty_rows, 
        'nulos': nulls, 
        'datas' : date_shapes, 
        'datas_falhas' : date_failures, 
        'venda' : sale_value_shapes,
        'venda_falhas' : sale_value_failures,
        'cnpj' : cnpj_shapes,
        'cnpj_falhas' : cnpj_failures,
        'ufs' : ufs,
        'regioes' : regions,
        'municipios' : cities,
        'produto' : product,
        'medida' : measurement,
        'bandeira' : brand,
        'preco_errado' : princing_errors,
        'duplicatas_exatas' : exact_duplicates,
        'duplicatas_chaves' : key_duplicates,
        'erro': None
        }

# endregion
