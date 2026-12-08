# region Imports

# region Biblioteca padrão

import os
import time
import codecs
import shutil
import zipfile

# endregion

# region Biblioteca de terceiros

import requests
from bs4 import BeautifulSoup, Tag

# endregion

# endregion

# region Constantes

# URL do site que serve de fonte dos dados
SOURCE_URL = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis"

# Diretório onde os arquivos serão salvos
RAW_DIR = "raw"

# Encodings candidatos, do mais restritivo para o mais permissivo. O latin-1 fica por último porque aceita qualquer byte
ENCODINGS = ["utf-8-sig", "cp1252", "latin-1"]

# Cabeçalho para a requisição se identificar como navegador
HEADERS = {'User-Agent': 'Mozilla/5.0'}

# Devido à instabilidade da rede, foi escolhido um número máximo de tentativas maior, para garantir que todos os arquivos serão baixados em uma única execução
MAX_ATTEMPTS = 15

# Tempo de espera, em segundos, antes da segunda tentativa
INITIAL_SLEEP = 10

# Quanto a espera aumenta, em segundos, a cada tentativa que falha
SLEEP_INCREMENT = 5

# Tempo máximo, em segundos, esperando resposta do servidor
TIMEOUT = 30

# Tamanho de cada bloco recebido no download (8 KB)
DOWNLOAD_CHUNK_SIZE = 8192

# Tamanho de cada pedaço lido, copiado ou convertido nos arquivos em disco (1 MB)
FILE_CHUNK_SIZE = 1024 * 1024

# endregion

# region Funções auxiliares

def find_encoding(path: str) -> str:
    """Descobre em qual encoding o arquivo está"""

    # Para cada encoding candidato, na ordem do mais restritivo para o mais permissivo
    for enc in ENCODINGS:

        # Decodificador incremental para este teste
        decoder = codecs.getincrementaldecoder(enc)()

        try:

            # Abre em modo binário
            with open(path, 'rb') as f:

                # Lê o arquivo até o final
                while True:

                    # Lê o próximo pedaço do arquivo, do tamanho de FILE_CHUNK_SIZE
                    chunk = f.read(FILE_CHUNK_SIZE)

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

def convert_to_utf8(origin: str, destination: str, encoding: str) -> None:
    """Lê o arquivo recebido no encoding informado e grava em UTF-8"""

    # Abre os arquivos de origem e de destino, nos modos de leitura e de escrita. A conversão do encoding acontece aqui.
    # O parâmetro newline="" desliga a tradução das quebras de linha
    with open(origin, 'r', encoding=encoding, newline="") as fin, open(destination, "w", encoding="utf-8", newline="") as fout:

        # Copia FILE_CHUNK_SIZE por vez, de um arquivo para o outro
        shutil.copyfileobj(fin, fout, FILE_CHUNK_SIZE)

def extract_csv_from_zip(path: str, destination: str) -> None:
    """Extrai o CSV de dentro do ZIP para o destino (sem converter)"""

    # Abre o ZIP recebido
    with zipfile.ZipFile(path) as z:

        # Lista todos os arquivos CSV dentro do ZIP
        csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]

        # Abre o CSV de origem e o de destino. O de destino em escrita no modo binário
        with z.open(csvs[0]) as fin, open(destination, "wb") as fout:

            # Copia o conteúdo, FILE_CHUNK_SIZE por vez
            shutil.copyfileobj(fin, fout, FILE_CHUNK_SIZE)

# endregion

# region Função de download

def do_request(name: str, cat: str, link: str) -> None:
    """Baixa o arquivo do link, extrai do ZIP se necessário, converte para UTF-8 e salva em raw/<categoria>/<nome>.csv"""

    # Cria os diretórios
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(f"{RAW_DIR}/{cat}", exist_ok=True)

    # Caminho final exato para o arquivo
    file_path = f"{RAW_DIR}/{cat}/{name}.csv"

    # Arquivo temporário para os bytes crus
    temp_path = file_path + ".part"

    print(f"Iniciando download do arquivo {name}")

    # Flag que indica se o download terminou
    success = False

    # Tempo de espera antes da próxima tentativa, começa no valor inicial
    sleeping = INITIAL_SLEEP

    # Para cada tentativa, até o máximo de MAX_ATTEMPTS
    for attempt in range(MAX_ATTEMPTS):

        try:
            # stream=True baixa sem carregar tudo na memória RAM de uma vez
            response = requests.get(link, stream=True, headers=HEADERS, timeout=TIMEOUT)

            # Lança exceção em caso de erro HTTP
            response.raise_for_status()

            # Abre o arquivo temporário em escrita no modo binário
            with open(temp_path, 'wb') as f:

                # Para cada bloco de DOWNLOAD_CHUNK_SIZE recebido
                for chunk in response.iter_content(chunk_size=DOWNLOAD_CHUNK_SIZE):

                    # Se o bloco não vier vazio
                    if chunk:

                        # Salva os bytes crus no arquivo temporário
                        f.write(chunk)

            # Verifica se o arquivo salvo foi um ZIP
            if zipfile.is_zipfile(temp_path):
                print(f"Arquivo {name} veio compactado (ZIP), extraindo CSV")

                # Caminho do CSV extraído
                extracted_csv = temp_path + ".unzip"

                # Extrai o CSV de dentro do ZIP
                extract_csv_from_zip(temp_path, extracted_csv)

                # Substitui o arquivo compactado pelo CSV
                os.replace(extracted_csv, temp_path)

            # Descobre o encoding do arquivo
            encoding = find_encoding(temp_path)

            # Converte para UTF-8
            convert_to_utf8(temp_path, file_path, encoding)

            # Apaga o arquivo temporário
            os.remove(temp_path)

            print(f"Arquivo {name} salvo com sucesso em: {file_path}")

            # Marca a flag de sucesso como True
            success = True

            # Sai do loop de tentativas
            break

        # Falhas de rede (conexão recusada, timeout ou download interrompido). Erros HTTP não entram aqui
        except (requests.exceptions.ChunkedEncodingError, requests.exceptions.ConnectionError, requests.exceptions.ReadTimeout):
            print(f"Tentativa {attempt + 1} falhou. Tentando de novo em {sleeping}s...")

            # Aguarda antes da próxima tentativa
            time.sleep(sleeping)

            # Aumenta a espera da próxima tentativa
            sleeping += SLEEP_INCREMENT

    # Se estourou a quantidade de tentativas e a flag continua False, avisa que falhou
    if not success:
        print(f"ERRO: Não foi possível baixar {name} após {attempt + 1} tentativas.")

# endregion

# region Função de coleta de uma seção

def collect_section(soup: BeautifulSoup, heading: Tag) -> None:
    """Baixa todos os arquivos listados na <ul> que vem logo depois do título recebido.

    O título pode ser um <h3> (categorias das séries semestral e mensal)
    ou um <h2> (como a seção 'Quatro últimas semanas'). O texto do título
    vira o nome da pasta em raw/, e o texto de cada <li> vira o nome do
    arquivo.

    Args:
        soup: Documento HTML inteiro, usado para localizar a <ul> pelo id.
        heading: Tag do título (<h2> ou <h3>) da seção.
    """

    # Pega o texto do título (ex: "Combustíveis automotivos")
    category_name = heading.get_text(strip=True)

    # Encontra o próximo elemento que seja um <ul> após o título
    next_ul = heading.find_next_sibling('ul')

    # Se a <ul> existir, adiciona o atributo 'id' a ela
    if next_ul:
        next_ul['id'] = category_name

    # Busca no documento a <ul> pelo id recém-atribuído
    category_ul = soup.find(id=category_name)

    # Se a tag não existir
    if not category_ul:

        # Avisa e encerra a seção sem baixar nada
        print(f"A lista (<ul>) da categoria {category_name} não foi encontrada.")
        return

    # Encontra todas as tags <li> dentro da <ul>
    li_list = category_ul.find_all('li')

    # Itera sobre cada <li> encontrada
    for li in li_list:

        # Extrai o texto limpo do <li> e substitui o espaço não separável (\xa0) por um espaço comum
        caption = li.get_text(strip=True).replace("\xa0", " ")

        # Procura a tag <a> dentro do <li>
        a_tag = li.find('a')

        # Se o <li> tiver um link
        if a_tag:

            # Extrai o link (href) da tag <a>
            link = a_tag.get('href')

            # Separador para organização visual dos logs
            print("=" * 30)

            # Chama a função de requisição dos links
            do_request(name=caption, cat=category_name, link=link)

    print(f"Download da categoria {category_name} concluído")

# endregion

# region Execução principal

def main() -> None:
    """Faz o scraping da página da ANP e baixa os arquivos de cada categoria"""

    print("Iniciando requisição na fonte de dados")

    # Faz a requisição no site
    response = requests.get(SOURCE_URL)

    print("Iniciando análise no HTML recebido")

    # Analisa o documento HTML
    soup = BeautifulSoup(response.text, 'html.parser')

    # Encontra a tag principal
    element = soup.find(id="parent-fieldname-text")

    # Se a tag principal não existir
    if not element:

        # Avisa e encerra sem baixar nada
        print("A tag principal (#parent-fieldname-text) não foi encontrada na página.")
        return

    print("Tag principal encontrada")

    # Encontra todos os <h3> dentro desse bloco
    h3_tags = element.find_all('h3')

    # Para cada <h3> encontrado
    for h3 in h3_tags:

        # Baixa os arquivos da categoria desse <h3>
        collect_section(soup=soup, heading=h3)


# Só executa a coleta quando o arquivo é rodado direto (python main.py), não quando é importado
if __name__ == "__main__":
    main()

# endregion
