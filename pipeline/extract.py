# region imports

# Biblioteca padrão
from pathlib import Path
from typing import Literal
import time
import zipfile
import shutil
import codecs

# Biblioteca de terceiros
import pandas as pd
import requests

# endregion

# region Constantes

ENCODINGS = ["utf-8-sig", "cp1252", "latin-1"]

MAX_ATTEMPTS = 15

# Tamanho de cada pedaço copiado ao descompactar o zip (1 MB)
COPY_CHUNK_SIZE = 1024 * 1024

# Tamanho de cada pedaço lido ao testar o encoding do arquivo (1 MB)
ENCODING_CHUNK_SIZE = 1024 * 1024

# endregion

# region Tipos

Source = Literal["semiannual", "weekly"]

# endregion

# region Funções auxiliares

def unzip_csv(zip_path: Path, output_path: Path) -> None:
    """Extrai o único CSV de dentro do zip para output_path, sem alterar os bytes"""

    # Abre o arquivo zip para acessar os arquivos que estão dentro dele
    with zipfile.ZipFile(zip_path) as z:

        # Lista todos os arquivos CSV dentro do zip
        csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]

        # Se o zip não tiver exatamente um CSV, não dá para saber qual é o arquivo certo
        if len(csvs) != 1:

            # Interrompe com uma mensagem que diz quantos e quais CSVs foram encontrados
            raise ValueError(f"Esperado 1 CSV em {zip_path.name}, encontrados {len(csvs)}: {csvs}")

        # Abre o CSV de dentro do zip (origem) e o arquivo de saída no disco (destino)
        with z.open(csvs[0]) as fin, open(output_path, "wb") as fout:

            # Copia o conteúdo descompactado em pedaços, sem carregar o arquivo inteiro na memória
            shutil.copyfileobj(fin, fout, COPY_CHUNK_SIZE)

def find_encoding(path: Path) -> str:
    """Descobre em qual encoding o arquivo está"""

    for enc in ENCODINGS:

        # Decodificador incremental para este teste
        decoder = codecs.getincrementaldecoder(enc)()

        try:

            # Abre em modo binário
            with open(path, 'rb') as f:

                while True:

                    # Lê o próximo pedaço do arquivo, do tamanho de ENCODING_CHUNK_SIZE
                    chunk = f.read(ENCODING_CHUNK_SIZE)

                    # Se o chunk vier vazio (final do arquivo)
                    if not chunk:

                        # Sai do loop
                        break

                    # Tenta decodificar o chunk. Lança UnicodeDecodeError se tiver byte inválido.
                    decoder.decode(chunk)

                # Fim do arquivo. Lança exceção se estiver esperando o resto de um caractere incompleto
                decoder.decode(b"", final=True)

            # Quando chega aqui, o arquivo é válido e a função retorna
            return enc

        # O encoding testado não serviu
        except UnicodeDecodeError:

            # Testa o próximo da lista
            continue

    # Latin-1 aceita qualquer coisa, então o código nunca deve chegar aqui
    return "latin-1"

# endregion

# region Montagem do caminho

def build_raw_path(raw_dir:str, source:Source, category:str, period:str) -> Path:
    """Recebe os parâmetros de construção do caminho de destino dos arquivos e devolve o objeto Path montado"""

    return Path(raw_dir) / source / category / f"{period}.csv"

# endregion

# region Função de download

def download(url:str, destination:Path) -> None:
    headers = {'User-Agent': 'Mozilla/5.0'}

    # Cria os diretório, caso não existam
    destination.parent.mkdir(parents=True, exist_ok=True)

    # Caminho para o arquivo temporário
    temp_path = destination.with_suffix(".part")

    print(f"iniciando download do arquivo: {destination}")

    # Flag que indica se o download terminou
    success = False

    # Tempo de retentativa iniciado em 10 segundos
    sleeping = 10

    for attempt in range(MAX_ATTEMPTS):
    
        # Caminho do CSV extraído. Definido fora do try para garantir que exista no path.unlink
        extracted_csv = temp_path.with_suffix(".unzip")

        try:

            # Faz o download 
            with requests.get(url, stream=True, headers=headers, timeout=30) as response:

                # Lança exceção em caso de erro HTTP
                response.raise_for_status()

                # Salva os bytes crus no arquivo temporário
                with open(temp_path, "wb") as f:
                
                    for chunk in response.iter_content(chunk_size=8192):
                    
                        if chunk:
                            f.write(chunk)


            # Verifica se o arquivo salvo foi um ZIP
            if zipfile.is_zipfile(temp_path):
            
                print(f"Arquivo {destination} veio compactado, extraindo CSV")


                # Extrai o CSV de dentro do ZIP
                unzip_csv(zip_path=temp_path, output_path=extracted_csv)

                # Move o conteúdo do arquivo unzip para o part
                extracted_csv.replace(temp_path)

            # Move o conteúdo do arquivo temporário .part para o CSV final  
            temp_path.replace(destination)

            # Set na flag de sucesso
            success = True

            # Sai do loop de tentativas
            break
            
        except (requests.exceptions.ChunkedEncodingError, requests.exceptions.ConnectionError, requests.exceptions.ReadTimeout) as e:

            # Se não for a última tentativa executa a preparação para a próxima tentativa
            if attempt < MAX_ATTEMPTS - 1:
 
                print(f"Tentativa {attempt + 1} falhou. Tentando de novo em {sleeping}s...")

                # Aguarda antes da próxima tentativa
                time.sleep(sleeping)

                # Incrementa 5 segundos na espera
                sleeping += 5

            # Salva o erro para ser usado caso a quantidade de tentativas estoure
            error = e

        finally:

            # Garante a remoção dos arquivos temporários mesmo em caso de erro.
            temp_path.unlink(missing_ok=True)
            extracted_csv.unlink(missing_ok=True)

    if not success:
        
        print(f"Erro: não foi possível baixar {destination}")

        raise error
# endregion

# region Função de leitura do arquivo baixado

def read_raw(path:Path) -> pd.DataFrame:
    """Lê o CSV bruto e devolve um DataFrame com todas as colunas como texto.

    O encoding é detectado arquivo a arquivo, porque o raw guarda os bytes
    originais sem conversão. Nenhuma coluna é tipada aqui: a tipagem fica
    no transform.

    Não trata erros de leitura. Se o arquivo estiver corrompido, 
    a exceção do pandas sobe sem tratamento

    Args:
        path: Caminho para o CSV bruto

    Returns:
        DataFrame com o conteúdo do arquivo, com todas as colunas do tipo str.
    """

    # Descobre o encoding do arquivo
    encode = find_encoding(path)

    # Lê o CSV com separador ';', tudo como texto e com o encoding detectado
    df = pd.read_csv(path, sep=';', dtype=str, encoding=encode)

    # Devolve o DataFrame sem nenhuma transformação
    return df

# endregion

# region Função principal de extração

def extract(url:str, raw_dir: str, source:Source, category:str, period:str) -> pd.DataFrame:

    # Monta o caminho com os argumentos recebidos
    destination = build_raw_path(
        raw_dir=raw_dir, 
        source=source, 
        category=category, 
        period=period
    )

    # Caso o arquivo não exista
    if not destination.exists():

        # Chama a função de download
        download(url=url, destination=destination)

    # Lê o arquivo e retorna o DataFrame
    return read_raw(path=destination)

# endregion