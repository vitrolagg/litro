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

Totais por categoria (memoria = ocupada pelo pandas depois da leitura):

| categoria                        |   arquivos |   linhas |   linhas_vazias | memoria   |   segundos |
|:---------------------------------|-----------:|---------:|----------------:|:----------|-----------:|
| Combustíveis automotivos         |         42 | 24280712 |            9114 | 20.85 GB  |       63.2 |
| Etanol Hidratado + Gasolina C    |         33 |  2672411 |               0 | 2.26 GB   |        8.0 |
| GLP P13                          |         50 |  6047989 |               0 | 5.12 GB   |       19.7 |
| Óleo Diesel (S-500 e S-10) + GNV |         57 |  2133588 |            1477 | 1.81 GB   |        6.8 |
| total                            |        182 | 35134700 |           10591 | 30.04 GB  |       97.8 |

Total de linhas: 35,134,700

Linhas totalmente vazias: 10,591 nos arquivos:

| categoria                        | arquivo                 |   linhas_vazias |
|:---------------------------------|:------------------------|----------------:|
| Combustíveis automotivos         | 2° semestre de 2023.csv |            9114 |
| Óleo Diesel (S-500 e S-10) + GNV | Novembro de 2023.csv    |            1477 |

Memória / tamanho em disco: média de 7.0x (de 1.2x a 43.9x)

Maior arquivo em memória: Combustíveis automotivos / 2º semestre de 2005.csv (121.86 MB em disco, 810.24 MB em memória)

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
| Numero Rua        |                        0.1 |                             0.0 |       0.0 |                                0.1 |     0.1 |
| Complemento       |                       74.5 |                            77.9 |      80.5 |                               75.6 |    75.9 |
| Bairro            |                        0.4 |                             0.2 |       2.0 |                                0.2 |     0.6 |
| Cep               |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Produto           |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Data da Coleta    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Valor de Venda    |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Valor de Compra   |                       56.8 |                           100.0 |      74.7 |                               90.4 |    65.2 |
| Unidade de Medida |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |
| Bandeira          |                        0.0 |                             0.0 |       0.0 |                                0.1 |     0.0 |

Menos de 1% ausente: Regiao - Sigla, Estado - Sigla, Municipio, Revenda, CNPJ da Revenda, Nome da Rua, Numero Rua, Bairro, Cep, Produto, Data da Coleta, Valor de Venda, Unidade de Medida, Bandeira

Mais de 50% ausente: Complemento, Valor de Compra

## ================================ DATA DA COLETA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho    |   linhas |   arquivos | primeiro   | ultimo   |
|:-----------|---------:|-----------:|:-----------|:---------|
| 99/99/9999 | 35124109 |         84 | 2004-01    | 2026-10  |

Arquivos com mais de um formato: nenhum

Datas que falham na conversão com '%d/%m/%Y': 0

## ================================ VALOR DE VENDA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho   |   linhas |   arquivos | primeiro   | ultimo   |
|:----------|---------:|-----------:|:-----------|:---------|
| 9,99      | 16190239 |         75 | 2004-01    | 2026-10  |
| 9,999     | 11864137 |         36 | 2005-01    | 2025-07  |
| 99        |  5279839 |         40 | 2004-07    | 2026-01  |
| 9,9       |   673561 |         66 | 2004-01    | 2026-10  |
| 999       |   456480 |         15 | 2004-07    | 2026-01  |
| 99,99     |   234097 |         41 | 2004-07    | 2026-02  |
| 99,9      |   231615 |         40 | 2004-07    | 2026-01  |
| 999,99    |   129025 |         13 | 2005-07    | 2026-02  |
| 9         |    50169 |         66 | 2004-01    | 2026-10  |
| 999,9     |    14365 |         10 | 2006-07    | 2026-01  |
| 99,999    |      568 |         16 | 2004-07    | 2026-01  |
| 9,9999    |       14 |          4 | 2005-01    | 2006-07  |

Valores que falham na conversão para número (vírgula trocada por ponto): 0

## =============================== CNPJ DA REVENDA ================================

Formatos encontrados (cada dígito trocado por 9):

| desenho            |   linhas |   arquivos | primeiro   | ultimo   |
|:-------------------|---------:|-----------:|:-----------|:---------|
| 99.999.999/9999-99 | 34686478 |         84 | 2004-01    | 2026-10  |
| 99999999999999     |   437631 |          2 | 2024-12    | 2025-01  |

CNPJs que não têm 14 dígitos depois de tirar a pontuação: 0
