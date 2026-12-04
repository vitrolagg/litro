import requests
from bs4 import BeautifulSoup
import os
import time
import codecs
import shutil
import zipfile

# Diretório onde os arquivos serão salvos
dir_name = "raw"

# Encodings candidatos, do mais restritivo para o mais permissivo. O latin-1 fica por último porque aceita qualquer byte
ENCODINGS = ["utf-8-sig", "cp1252", "latin-1"]

def find_encoding(path: str) -> str:
    """Descobre em qual encoding o arquivo está"""

    for enc in ENCODINGS:

        # Decodificador incremental para este teste
        decoder = codecs.getincrementaldecoder(enc)()

        try:

            # Abre em modo binário
            with open(path, 'rb') as f:

                while True:

                    # Lê a cada 1 MB
                    chunk = f.read(1024 * 1024)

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

        # Copia 1 MB por vez, de um arquivo para o outro
        shutil.copyfileobj(fin, fout, 1024 * 1024)

def extract_csv_from_zip(path: str, destination: str) -> None:
    """Extrai o CSV de dentro do ZIP para o destino (sem converter)"""

    # Abre o ZIP recebido
    with zipfile.ZipFile(path) as z:

        # Lista todos os arquivos CSV dentro do ZIP
        csvs = [n for n in z.namelist() if n.lower().endswith(".csv")]

        # Abre o CSV de origem e o de destino. O de destino em escrita no modo binário
        with z.open(csvs[0]) as fin, open(destination, "wb") as fout:

            # Copia o conteúdo, 1 MB por vez
            shutil.copyfileobj(fin, fout, 1024 * 1024)

def do_request(name: str, cat: str, link: str) -> None:
    """Baixa o arquivo do link, extrai do ZIP se necessário, converte para UTF-8 e salva em raw/<categoria>/<nome>.csv"""

    # Cabeçalho para a requisição se identificar como navegador
    headers = {'User-Agent': 'Mozilla/5.0'}

    # Cria os diretórios
    os.makedirs(dir_name, exist_ok=True)
    os.makedirs(f"{dir_name}/{cat}", exist_ok=True)

    # Caminho final exato para o arquivo
    file_path = f"{dir_name}/{cat}/{name}.csv"

    # Arquivo temporário para os bytes crus
    temp_path = file_path + ".part"

    print(f"Iniciando download do arquivo {name}")

    # Flag que indica se o download terminou
    success = False

    # Devido à instabilidade da rede, foi escolhido um número máximo de tentativas maior, para garantir que todos os arquivos serão baixados em uma única execução.
    sleeping = 10

    # Para cada tentativa, até o máximo de 15
    for attempt in range(15):

        try:
            # stream=True baixa sem carregar tudo na memória RAM de uma vez
            response = requests.get(link, stream=True, headers=headers, timeout=30)
            response.raise_for_status()

            # Abre o arquivo temporário em escrita no modo binário
            with open(temp_path, 'wb') as f:

                # Para cada bloco de 8 KB recebido
                for chunk in response.iter_content(chunk_size=8192):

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

            # Incrementa 5 segundos na espera
            sleeping += 5

    # Se estourou a quantidade de tentativas e a flag continua False, avisa que falhou
    if not success:
        print(f"ERRO: Não foi possível baixar {name} após {attempt + 1} tentativas.")

# URL do site que serve de fonte dos dados
url = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis"

print("Iniciando requisição na fonte de dados")

# Faz a requisição no site
response = requests.get(url)

print("Iniciando análise no HTML recebido")

# Analisa o documento HTML
soup = BeautifulSoup(response.text, 'html.parser')

# Encontra a tag principal
element = soup.find(id="parent-fieldname-text")

# Se a tag principal existir
if element:

    print("Tag principal encontrada")

    # Encontra todos os <h3> dentro desse bloco
    h3_tags = element.find_all('h3')

    # Itera sobre cada <h3> encontrado
    for h3 in h3_tags:

        # Pega o texto do h3 (ex: "Combustíveis automotivos")
        category_name = h3.get_text(strip=True)

        # Encontra o próximo elemento que seja um <ul> após o <h3>
        next_ul = h3.find_next_sibling('ul')

        # Se a <ul> existir, adiciona o atributo 'id' a ela
        if next_ul:
            next_ul['id'] = category_name

        # Busca no documento a <ul> pelo id recém-atribuído (é a mesma de next_ul)
        category_ul = soup.find(id=category_name)

        # Se a tag existir
        if category_ul:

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
                    url = a_tag.get('href')

                    # Separador para organização visual dos logs
                    print("=" * 30)

                    # Chama a função de requisição dos links
                    do_request(name=caption, cat=category_name, link=url)

            print(f"Download da categoria {category_name} concluído")

        else:
            print(f"A lista (<ul>) da categoria {category_name} não foi encontrada.")


else:
    print("A tag principal (#parent-fieldname-text) não foi encontrada na página.")
