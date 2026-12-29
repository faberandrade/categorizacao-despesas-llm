# Categorização de despesas: LLM ou modelo clássico?

Projeto em andamento. A pergunta e as hipóteses abaixo foram escritas em 28/12/2026, antes de qualquer análise. Até essa data, só a estrutura dos dados foi conferida: colunas, quantidades e licença.

## Pergunta de pesquisa

Um LLM sem nenhum treino descobre a categoria de uma despesa, pelo nome do fornecedor, tão bem quanto um modelo clássico treinado com milhares de exemplos? E a que custo?

## Hipóteses

1. Com milhares de exemplos, o modelo treinado acerta mais que o LLM. Com poucas dezenas, o LLM ganha.
2. Nas categorias raras (menos de 2% das empresas), o LLM acerta mais, pois já conhece o significado das palavras.
3. Sem contar "Outras" (que junta as categorias menores), a mais difícil para os dois será "divulgação da atividade parlamentar", pois ela por si só já é ampla.
4. Vários fornecedores terão nomes genéricos, que dão pouca pista sobre a categoria, e neles os modelos vão errar mais.

## Relatório publicado

[![Relatório](https://github.com/faberandrade/categorizacao-despesas-llm/actions/workflows/relatorio.yml/badge.svg?branch=main)](https://github.com/faberandrade/categorizacao-despesas-llm/actions/workflows/relatorio.yml)

A página com o relatório está em [faberandrade.github.io/categorizacao-despesas-llm](https://faberandrade.github.io/categorizacao-despesas-llm/). O GitHub a refaz a cada push, e o selo acima mostra se a última execução deu certo.

## Dados

Despesas da cota parlamentar de 2025, publicadas pela Câmara dos Deputados.