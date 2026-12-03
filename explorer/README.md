# Exploração dos dados — Série histórica de preços de combustíveis (ANP)

Antes de escrever o pipeline, a fonte foi investigada para descobrir **como os dados realmente estão escritos**. Uma regra de limpeza errada nem sempre dá erro: às vezes ela gera um valor errado sem avisar. Por exemplo, `01/07/2004` lido na ordem errada vira 7 de janeiro, e `1,967` com a vírgula apagada vira 1967.

Este documento é a especificação que a Fase 1 (o `transform` e o banco) vai seguir. A evidência de cada decisão está no [`report.md`](report.md), gerado pelo `explorer.py`.

> **Base medida:** os 182 arquivos baixados pelo [coletor](../collector), de 2004-01 a 2026-10, com 35.134.700 linhas e 5,6 GB. Os números abaixo são uma foto dessa base e não se atualizam sozinhos.

## Como executar

Precisa da pasta `raw/` gerada pelo coletor.

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python explorer.py
```

O resultado aparece no terminal e é gravado em `report.md`. Os arquivos são lidos **um por vez**, porque o histórico inteiro não cabe na memória de uma vez.

## Dicionário de dados

As 16 colunas são as mesmas, na mesma ordem, nos 182 arquivos. Para ler: `encoding='utf-8'`, `sep=';'`, `dtype=str`.

| # | Coluna na fonte | Nome no banco | Tipo de destino | % nulos | Decisão | Motivo / regra |
|--:|---|---|---|--:|---|---|
| 1 | `Regiao - Sigla` | `state.region` | `VARCHAR(2)` | 0,0 | fica | vai para a tabela `state`, porque a região é determinada pela UF |
| 2 | `Estado - Sigla` | `state.code` | `CHAR(2)` | 0,0 | fica | 27 UFs, sem variações |
| 3 | `Municipio` | `city.name` | `TEXT` | 0,0 | fica | `strip` + `upper`, guardado com acento; identificado por município + UF |
| 4 | `Revenda` | `station.company_name` | `TEXT` | 0,0 | fica | necessária para a pergunta "quais postos cobram acima da média" |
| 5 | `CNPJ da Revenda` | `station.cnpj` | `CHAR(14)` | 0,0 | fica | só os dígitos; identifica o posto e faz parte da chave |
| 6 | `Nome da Rua` | `station.street` | `TEXT` | 0,0 | fica | sem padronização; serve para localizar o posto |
| 7 | `Numero Rua` | `station.street_number` | `TEXT` | 0,1 | fica | sem padronização; formato não verificado |
| 8 | `Complemento` | — | — | 75,9 | **sai** | quase sempre vazio e nenhuma pergunta do escopo usa |
| 9 | `Bairro` | `station.district` | `TEXT` | 0,6 | fica | sem padronização |
| 10 | `Cep` | `station.zip_code` | `TEXT` | 0,0 | fica | texto, para não perder o zero à esquerda; formato não verificado |
| 11 | `Produto` | `product.name` | `TEXT` | 0,0 | fica | 8 valores, sem sinônimos |
| 12 | `Data da Coleta` | `price.collection_date` | `DATE` | 0,0 | fica | `format='%d/%m/%Y'` |
| 13 | `Valor de Venda` | `price.sale_price` | `NUMERIC(10,4)` | 0,0 | fica | vírgula trocada por ponto; até 4 casas decimais na fonte |
| 14 | `Valor de Compra` | — | — | 65,2 | **sai** | 100% vazio nas duas categorias mensais, então não dá para comparar ao longo do tempo |
| 15 | `Unidade de Medida` | `product.unit` | `TEXT` | 0,0 | fica | cada produto tem uma unidade só, então ela vai para a tabela `product` |
| 16 | `Bandeira` | `brand.name` | `TEXT` | 0,0 | fica | ligada ao preço, não ao posto, porque um posto pode trocar de bandeira |

O 0,1% de nulos nas colunas quase sempre preenchidas são as linhas totalmente vazias (regra 1, abaixo).

## Regras de limpeza

Aplicadas nesta ordem. A ordem importa: as linhas vazias precisam sair antes da contagem de duplicatas.

| # | Regra | Linhas afetadas | Origem |
|--:|---|--:|---|
| 1 | Descartar linhas com todos os campos vazios | 10.591 | Leitura completa |
| 2 | Descartar as colunas `Complemento` e `Valor de Compra` | — | Perfil das colunas |
| 3 | `strip` + `upper` em `Municipio` | 0 | Municípios |
| 4 | `Data da Coleta` → data com `format='%d/%m/%Y'` | 0 falhas | Data da coleta |
| 5 | `Valor de Venda`: trocar `,` por `.` e converter para número | 0 falhas | Valor de venda |
| 6 | Descartar preço zero ou negativo | 0 | Preços inválidos |
| 7 | `CNPJ da Revenda`: manter só os dígitos | 34.686.478 com pontuação; 0 sem 14 dígitos | CNPJ da revenda |
| 8 | `Unidade de Medida`: `R$ / m3` → `R$ / m³` | 8.732 | Unidades de medida |
| 9 | Duplicatas pela chave CNPJ + produto + data: manter a primeira | ~184 (ver abaixo) | Duplicatas |

As regras 3 e 6 não alteram nenhuma linha hoje, mas ficam no `transform` como proteção para arquivos novos.

**Sobre a regra 9:** o relatório conta 10.773 duplicatas pela chave, mas essa contagem foi feita antes de remover as linhas vazias, e as linhas vazias são duplicatas umas das outras. Descontando-as (9.113 + 1.476), sobram cerca de **158 duplicatas exatas** e **26 conflitos** (mesma chave com algum outro campo diferente). A estimativa deve ser confirmada recontando depois da regra 1.

## Rascunho do banco

```
state    (code CHAR(2) PK, region VARCHAR(2))
city     (id PK, name TEXT, state_code CHAR(2) FK → state, UNIQUE (name, state_code))
product  (id PK, name TEXT UNIQUE, unit TEXT)
brand    (id PK, name TEXT UNIQUE)
station  (cnpj CHAR(14) PK, company_name TEXT, city_id FK → city,
          street TEXT, street_number TEXT, district TEXT, zip_code TEXT)
price    (cnpj FK → station, product_id FK → product, collection_date DATE,
          sale_price NUMERIC(10,4), brand_id FK → brand,
          PK (cnpj, product_id, collection_date))
```

- **Chave composta de `price`:** cada linha é uma coleta, ou seja, um posto, um produto e um dia. O valor não faz parte da chave: dois produtos com o mesmo preço no mesmo posto e no mesmo dia têm `product_id` diferente e entram como duas linhas.
- **Carga idempotente:** a chave primária de `price` é a mesma da regra 9. Com `INSERT ... ON CONFLICT DO NOTHING`, rodar a carga duas vezes não duplica nada.
- **Município por UF:** 6 nomes existem em mais de uma UF (ex.: `CASCAVEL` no CE e no PR). Por isso o município é identificado por nome + UF, e o filtro da API precisa receber os dois.
- **Dados do posto:** nome e endereço podem mudar ao longo dos anos. A tabela `station` guarda os da coleta mais recente.
- **Índices:** `price (collection_date)`, `price (product_id)`, `station (city_id)`, as colunas usadas pelas perguntas do escopo.

## Problemas conhecidos da fonte

- **Arquivos ZIP com extensão errada:** 10 links entregam um ZIP, e um deles termina em `.csv`. O coletor resolve isso.
- **Encoding variado entre os arquivos:** o coletor regrava tudo em UTF-8.
- **Nome de arquivo inconsistente:** `Combustíveis automotivos/2° semestre de 2023.csv` usa o símbolo de grau (`°`) no lugar do ordinal (`º`).
- **Linhas totalmente vazias:** 9.114 em `Combustíveis automotivos/1º semestre de 2025.csv` e 1.477 em `Óleo Diesel (S-500 e S-10) + GNV/Janeiro de 2023.csv`.
- **CNPJ sem pontuação:** 437.631 linhas, em 2 arquivos de 2025-07. Os outros 180 arquivos usam `99.999.999/9999-99`.
- **Unidade escrita de dois jeitos:** `R$ / m3` em 1 arquivo, `R$ / m³` nos outros 90.
- **Bandeiras com nomes parecidos:** 11 pares em que todas as palavras de uma aparecem na outra (ex.: `VIBRA` e `VIBRA ENERGIA`). Nem todo par é a mesma empresa (`DELTA` e `ASA DELTA` provavelmente não são).
- **`Valor de Compra` abandonado:** vazio em 65% das linhas no total e em 100% das categorias mensais.
- **`;` dentro de campos:** alguns textos vêm entre aspas com `;` dentro (ex.: `"KM: 1350;"`). O `read_csv` trata isso corretamente.

## Uso de IA

Usei o Claude Code como apoio durante a exploração:

- **Pesquisa:** técnicas de exploração (como trocar dígitos por `9` para ver o formato dos valores) e sintaxe do pandas.
- **Revisão e debug:** o código foi escrito por mim e revisado com a ferramenta.
- **Documentação:** docstrings, alguns comentários e este README foram redigidos com a ferramenta a partir dos resultados da exploração, e revisados por mim.

As decisões sobre os dados (o que fica, o que sai, as regras de limpeza e o modelo do banco) são minhas, tomadas a partir do `report.md`.
