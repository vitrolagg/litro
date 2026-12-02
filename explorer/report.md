## ================================== INVENTÁRIO ==================================

Arquivos: 182

Tamanho em disco: 5.59 GB

Resumo por categoria (datas que o nome do arquivo declara cobrir):

| categoria                        |   arquivos | tamanho   | periodo   | primeiro   | ultimo     |
|:---------------------------------|-----------:|:----------|:----------|:-----------|:-----------|
| Combustíveis automotivos         |         45 | 4.11 GB   | Semestral | 2004-01-01 | 2026-06-30 |
| Etanol Hidratado + Gasolina C    |         46 | 370.77 MB | Mensal    | 2023-01-01 | 2026-10-31 |
| GLP P13                          |         45 | 969.64 MB | Semestral | 2004-01-01 | 2026-06-30 |
| Óleo Diesel (S-500 e S-10) + GNV |         46 | 170.62 MB | Mensal    | 2023-01-01 | 2026-10-31 |

Lacunas na sequência de períodos: nenhuma

Nomes de arquivo fora do formato esperado: 1

| categoria                | arquivo                 |
|:-------------------------|:------------------------|
| Combustíveis automotivos | 2° semestre de 2023.csv |

Usam o símbolo de grau (°) no lugar do ordinal (º): 1

## ================================ FORMATO FÍSICO ================================

Delimitador detectado (número de arquivos):

| categoria                        |   ; |   total |
|:---------------------------------|----:|--------:|
| Combustíveis automotivos         |  45 |      45 |
| Etanol Hidratado + Gasolina C    |  46 |      46 |
| GLP P13                          |  45 |      45 |
| Óleo Diesel (S-500 e S-10) + GNV |  46 |      46 |
| total                            | 182 |     182 |

Cabeçalho: igual nos 182 arquivos, com 16 colunas:

   1. Regiao - Sigla

   2. Estado - Sigla

   3. Municipio

   4. Revenda

   5. CNPJ da Revenda

   6. Nome da Rua

   7. Numero Rua

   8. Complemento

   9. Bairro

  10. Cep

  11. Produto

  12. Data da Coleta

  13. Valor de Venda

  14. Valor de Compra

  15. Unidade de Medida

  16. Bandeira

## =============================== LEITURA COMPLETA ===============================

Arquivos lidos sem erro: 182 de 182

Totais por categoria (memória = ocupada pelo pandas depois da leitura):

| categoria                        |   arquivos |   linhas |   linhas_vazias | memoria   |   segundos |
|:---------------------------------|-----------:|---------:|----------------:|:----------|-----------:|
| Combustíveis automotivos         |         45 | 25464380 |            9114 | 21.85 GB  |       83.9 |
| Etanol Hidratado + Gasolina C    |         46 |  2269530 |               0 | 1.92 GB   |       14.8 |
| GLP P13                          |         45 |  6345989 |               0 | 5.37 GB   |       23.5 |
| Óleo Diesel (S-500 e S-10) + GNV |         46 |  1054801 |            1477 | 914.00 MB |        3.4 |
| total                            |        182 | 35134700 |           10591 | 30.04 GB  |      125.6 |

Total de linhas: 35,134,700

Linhas totalmente vazias: 10,591 nos arquivos:

| categoria                        | arquivo                 |   linhas_vazias |
|:---------------------------------|:------------------------|----------------:|
| Combustíveis automotivos         | 1º semestre de 2025.csv |            9114 |
| Óleo Diesel (S-500 e S-10) + GNV | Janeiro de 2023.csv     |            1477 |

Memória / tamanho em disco: média de 5.4x (de 5.2x a 5.8x)

Maior arquivo em memória: Combustíveis automotivos / 2º semestre de 2004.csv (150.79 MB em disco, 810.24 MB em memória)

Histórico inteiro em memória: 30.04 GB

## ============================== PERFIL DAS COLUNAS ==============================

Porcentagem de valores ausentes (campo vazio ou só com espaços), por categoria e no total:

| coluna            |   Combustíveis automotivos |   Etanol Hidratado + Gasolina C |   GLP P13 |   Óleo Diesel (S-500 e S-10) + GNV |   total |
|:------------------|---------------------------:|--------------------------------:|----------:|-----------------------------------:|--------:|
| Regiao - Sigla    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Estado - Sigla    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Municipio         |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Revenda           |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| CNPJ da Revenda   |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Nome da Rua       |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Numero Rua        |                        0.1 |                             0.0 |       0.0 |                                0.2 |     0.1 |
| Complemento       |                       74.7 |                            78.0 |      80.0 |                               75.4 |    75.9 |
| Bairro            |                        0.4 |                             0.2 |       1.9 |                                0.3 |     0.6 |
| Cep               |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Produto           |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Data da Coleta    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Valor de Venda    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Valor de Compra   |                       58.8 |                           100.0 |      72.6 |                              100.0 |    65.2 |
| Unidade de Medida |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Bandeira          |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |

Menos de 1% ausente: Regiao - Sigla, Estado - Sigla, Municipio, Revenda, CNPJ da Revenda, Nome da Rua, Numero Rua, Bairro, Cep, Produto, Data da Coleta, Valor de Venda, Unidade de Medida, Bandeira

Mais de 50% ausente: Complemento, Valor de Compra

## ================================ DATA DA COLETA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho    |   linhas |   arquivos | primeiro   | ultimo   |
|:-----------|---------:|-----------:|:-----------|:---------|
| 99/99/9999 | 35124109 |        182 | 2004-01    | 2026-10  |

Arquivos com mais de um formato: nenhum

Datas que falham na conversão com '%d/%m/%Y': 0

## ================================ VALOR DE VENDA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho   |   linhas |   arquivos | primeiro   | ultimo   |
|:----------|---------:|-----------:|:-----------|:---------|
| 9,99      | 16190239 |        137 | 2004-01    | 2026-10  |
| 9,999     | 11864137 |         37 | 2004-01    | 2022-07  |
| 99        |  5279839 |         43 | 2004-01    | 2025-07  |
| 9,9       |   673561 |         84 | 2004-01    | 2025-07  |
| 999       |   456480 |         17 | 2017-01    | 2025-07  |
| 99,99     |   234097 |         45 | 2004-01    | 2026-01  |
| 99,9      |   231615 |         43 | 2004-01    | 2025-07  |
| 999,99    |   129025 |         14 | 2018-01    | 2026-01  |
| 9         |    50169 |         84 | 2004-01    | 2025-07  |
| 999,9     |    14365 |         11 | 2018-07    | 2025-07  |
| 99,999    |      568 |         17 | 2005-07    | 2021-01  |
| 9,9999    |       14 |          4 | 2004-01    | 2005-07  |

Valores que falham na conversão para número (vírgula trocada por ponto): 0

## =============================== CNPJ DA REVENDA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho            |   linhas |   arquivos | primeiro   | ultimo   |
|:-------------------|---------:|-----------:|:-----------|:---------|
| 99.999.999/9999-99 | 34686478 |        180 | 2004-01    | 2026-10  |
| 99999999999999     |   437631 |          2 | 2025-07    | 2025-07  |

CNPJs que não têm 14 dígitos depois de tirar a pontuação: 0

## =================================== REGIÕES ====================================

Regiões encontradas na exploração.

| regiao   |   linhas |   arquivos |
|:---------|---------:|-----------:|
| CO       |  2956473 |        182 |
| N        |  2329190 |        182 |
| NE       |  6519815 |        182 |
| S        |  6272058 |        182 |
| SE       | 17046573 |        182 |

## =================================== ESTADOS ====================================

UFs encontradas na exploração.

| uf   |   linhas |   arquivos |
|:-----|---------:|-----------:|
| AC   |   204902 |        182 |
| AL   |   361790 |        182 |
| AM   |   471804 |        182 |
| AP   |   103320 |        182 |
| BA   |  1749923 |        182 |
| CE   |  1047659 |        182 |
| DF   |   359311 |        182 |
| ES   |   757970 |        182 |
| GO   |  1348329 |        182 |
| MA   |   580116 |        182 |
| MG   |  3934264 |        182 |
| MS   |   582456 |        182 |
| MT   |   666377 |        182 |
| PA   |   704964 |        182 |
| PB   |   475817 |        182 |
| PE   |  1262716 |        182 |
| PI   |   370129 |        182 |
| PR   |  2416033 |        182 |
| RJ   |  2714604 |        182 |
| RN   |   432816 |        182 |
| RO   |   408509 |        182 |
| RR   |   124326 |        182 |
| RS   |  2409745 |        182 |
| SC   |  1446280 |        182 |
| SE   |   238849 |        182 |
| SP   |  9639735 |        182 |
| TO   |   311365 |        182 |

## ================================== MUNICÍPIOS ==================================

Pares UF + município como estão escritos: 901

Pares depois do strip + upper: 901

Pares depois do strip + upper + tirar acento: 901

Linhas alteradas pelo strip + upper: 0 de 35,124,109

Municípios com mais de uma grafia na mesma UF (mesmo nome sem acento): 0

| uf   | sem_acento   | padrao   | linhas   |
|------|--------------|----------|----------|

Nomes de município (sem acento) que existem em mais de uma UF: 6

Os 10 que aparecem em mais UFs:

| sem_acento              |   ufs | lista   |
|:------------------------|------:|:--------|
| CACHOEIRINHA            |     2 | PE, RS  |
| CASCAVEL                |     2 | CE, PR  |
| CRUZEIRO DO SUL         |     2 | AC, RS  |
| ITABAIANA               |     2 | PB, SE  |
| SAO GONCALO DO AMARANTE |     2 | CE, RN  |
| VALENCA                 |     2 | BA, RJ  |

## =================================== PRODUTOS ===================================

Produtos encontrados na exploração.

| produto            |   linhas |   arquivos |
|:-------------------|---------:|-----------:|
| DIESEL             |  6116612 |         91 |
| DIESEL S10         |  3095832 |         74 |
| DIESEL S50         |    44495 |          2 |
| ETANOL             |  8262234 |         91 |
| GASOLINA           |  9067876 |         91 |
| GASOLINA ADITIVADA |  1625953 |         58 |
| GLP                |  6345989 |         45 |
| GNV                |   565118 |         91 |

## ============================== UNIDADES DE MEDIDA ==============================

Unidades de medida encontradas na exploração.

| medida     |   linhas |   arquivos |
|:-----------|---------:|-----------:|
| R$ / 13 kg |  6345989 |         45 |
| R$ / litro | 28213002 |        137 |
| R$ / m3    |     8732 |          1 |
| R$ / m³    |   556386 |         90 |

Após a execução foi identificado que a unidade métro cúbico está duplicada nos formatos m3 e m³

## ================================== BANDEIRAS ===================================

Possíveis variantes encontradas para a mesma bandeira

Bandeiras encontradas: 281

Pares em que todas as palavras de uma bandeira estão na outra: 11

| base         | variante             |   linhas_base |   linhas_variante |
|:-------------|:---------------------|--------------:|------------------:|
| ALE          | ALE COMBUSTÍVEIS     |        108340 |            106501 |
| COSAN        | COSAN LUBRIFICANTES  |         14528 |            972090 |
| DELTA        | ASA DELTA            |           575 |                 4 |
| DELTA        | DELTA BRASIL         |           575 |                42 |
| FEDERAL      | FEDERAL ENERGIA      |         21151 |              2508 |
| LATINA       | AMERICA LATINA       |         34379 |                 6 |
| PETROX       | PETROX DISTRIBUIDORA |          2197 |             26427 |
| RAIZEN       | RAIZEN MIME          |       3286673 |             65017 |
| RAIZEN       | RAÍZEN TARUMÃ        |       3286673 |              1524 |
| SUPERGASBRAS | SUPERGASBRAS ENERGIA |            77 |            185776 |
| VIBRA        | VIBRA ENERGIA        |       1144740 |            553044 |

## =============================== PREÇOS INVÁLIDOS ===============================

Preços que convertem mas são zero ou negativos: 0

## ================================== DUPLICATAS ==================================

Linhas repetidas dentro de cada arquivo, sem contar a primeira ocorrência.

Chave: CNPJ da Revenda + Produto + Data da Coleta. Conflitos: mesma chave com algum outro campo diferente.

| categoria                        |   linhas |   duplicatas_exatas |   duplicatas_chaves |   conflitos |   % chave |
|:---------------------------------|---------:|--------------------:|--------------------:|------------:|----------:|
| Combustíveis automotivos         | 25464380 |                9255 |                9277 |          22 |     0.036 |
| Etanol Hidratado + Gasolina C    |  2269530 |                  12 |                  16 |           4 |     0.001 |
| GLP P13                          |  6345989 |                   0 |                   0 |           0 |     0.000 |
| Óleo Diesel (S-500 e S-10) + GNV |  1054801 |                1480 |                1480 |           0 |     0.140 |
| total                            | 35134700 |               10747 |               10773 |          26 |     0.031 |
