# Dados

Despesas da cota parlamentar de 2025, da Câmara dos Deputados, resumidas em uma linha por empresa fornecedora. A tabela serve para estudar a categorização de despesas pelo nome do fornecedor. O projeto não avalia deputados nem partidos.

## O que há nesta pasta

| Arquivo | Conteúdo |
|---|---|
| `empresas.csv` | A tabela da análise: 19.443 empresas, uma por linha |
| `origem.json` | Endereço, data do download, tamanho e SHA-256 do arquivo original |
| `bruto/` | O arquivo original. Não está no repositório, porque traz nomes e CPFs |

## Fonte, data e licença

- **Fonte:** Câmara dos Deputados, [despesas da Cota para o Exercício da Atividade Parlamentar (CEAP) de 2025](https://www.camara.leg.br/cotas/Ano-2025.csv.zip).
- **Data de obtenção:** 30/12/2026.
- **Licença:** domínio público, com citação da fonte. É o que dizem os [termos gerais do portal](https://www2.camara.leg.br/termo-de-uso-e-politica-de-privacidade/termos-gerais):

  > Todas as informações publicadas no Portal da Câmara são de domínio público, gratuitas e podem ser reproduzidas desde que citada a fonte "Câmara dos Deputados" e a autoria da informação, quando houver.

A licença MIT deste repositório vale para o código, não para os dados.

Para refazer a tabela, na pasta do projeto:

```bash
python src/baixar_dados.py
python src/preparar_dados.py
```

A Câmara regrava o arquivo com frequência, e uma cópia nova pode trazer números um pouco diferentes. O SHA-256 em `origem.json` identifica a versão usada aqui.

## Variáveis de `empresas.csv`

| Coluna | Tipo | Significado | Coluna original |
|---|---|---|---|
| `cnpj_raiz` | texto | Os 8 primeiros dígitos do CNPJ, iguais em todas as filiais da empresa | `txtCNPJCPF` |
| `fornecedor` | texto | Nome mais frequente nas notas da empresa, em maiúsculas e sem CPF ou CNPJ | `txtFornecedor` |
| `categoria` | texto | Categoria mais frequente nas notas da empresa. É o que os modelos tentam prever | `txtDescricao` |
| `notas` | inteiro | Quantidade de registros de despesa da empresa em 2025 | contagem |
| `valor_mediano` | decimal, em reais | Mediana do valor dos documentos: como é uma nota típica | `vlrDocumento` |
| `valor_medio` | decimal, em reais | Média do valor dos documentos. Multiplicada por `notas`, dá o total | `vlrDocumento` |
| `tipo_documento` | código | Tipo mais frequente: 0 = nota fiscal, 1 = recibo ou outros, 2 = emitido no exterior, 3 = despesa do Parlasul, 4 = nota fiscal eletrônica | `indTipoDocumento` |

Nos empates, vale o primeiro valor em ordem alfabética ou o menor código.

Leia `cnpj_raiz` como texto. Como número, ele perde os zeros à esquerda:

```python
pd.read_csv("data/empresas.csv", dtype={"cnpj_raiz": str})
```

## Categorias

| Nome na tabela | Nome oficial | Empresas | Parte |
|---|---|---:|---:|
| Combustíveis | Combustíveis e lubrificantes | 9.816 | 50,5% |
| Divulgação | Divulgação da atividade parlamentar | 3.120 | 16,0% |
| Alimentação | Fornecimento de alimentação do parlamentar | 2.326 | 12,0% |
| Hospedagem | Hospedagem, exceto do parlamentar no Distrito Federal | 2.181 | 11,2% |
| Escritório | Manutenção de escritório de apoio à atividade parlamentar | 1.097 | 5,6% |
| Locação de veículos | Locação ou fretamento de veículos automotores | 339 | 1,7% |
| Táxi, pedágio e estacionamento | Serviço de táxi, pedágio e estacionamento | 290 | 1,5% |
| Outras | As outras 13 categorias, como passagens, segurança, assinaturas e telefonia | 274 | 1,4% |

## Como a tabela foi feita

| Passo | Notas |
|---|---:|
| Arquivo original | 236.854 |
| Retiradas: fornecedor pessoa física | 1.848 |
| Retiradas: CNPJ fictício | 8.549 |
| Retirada: sem nome do fornecedor | 1 |
| **Usadas na tabela** | **226.456** |

Os CNPJs fictícios começam com 00.000.000. A Câmara os usa para agrupar despesas, e 92% dessas notas são de telefonia.

Dos nomes, foram apagados os CPFs e CNPJs, que apareciam em 340 empresas. Códigos de HTML, como `&amp;`, foram convertidos nos caracteres que representam.

### Por que uma linha por empresa

Se fosse uma linha por nota, a repetição das empresas comprometeria o teste: cerca de 96% das notas sorteadas para ele seriam de empresas já vistas no treino, e os modelos treinados já conheceriam as respostas. Além disso, poucas empresas pesariam demais no resultado. Com uma linha por empresa, todas têm o mesmo peso, e o teste é feito só com empresas não vistas no treino.

## Cuidados

- **Categoria:** é a que consta no registro da Câmara, sem conferência nota a nota. Entre as empresas, 98,8% têm notas de uma única categoria oficial. Nas demais, ficou a mais frequente.
- **Nomes de pessoas:** empresas individuais costumam ter o nome do dono como razão social. O CPF foi apagado, mas o nome foi mantido, porque é público e faz parte do problema estudado.
- **Nomes com defeito de origem:** seis empresas têm `?` no lugar de acentos e ficaram assim.
- **Registros e documentos:** um mesmo documento pode ter mais de um registro, então `notas` pode ser maior que a quantidade de documentos.
- **Valores negativos:** bilhetes aéreos de compensação têm valor negativo e reduzem a média das companhias aéreas.

## Colunas do arquivo original

O arquivo da Câmara tem 32 colunas, descritas no [dicionário oficial](https://dadosabertos.camara.leg.br/howtouse/2023-12-26-dados-ceap.html). Este projeto usa cinco:

| Coluna | Significado |
|---|---|
| `txtFornecedor` | Nome da pessoa ou empresa que forneceu o produto ou serviço |
| `txtCNPJCPF` | CNPJ ou CPF do fornecedor |
| `txtDescricao` | Categoria da despesa |
| `indTipoDocumento` | Código do tipo de documento fiscal |
| `vlrDocumento` | Valor de face do documento, em reais |

As outras 27 ficaram de fora:

| Grupo | Colunas | Motivo |
|---|---|---|
| Deputado | `txNomeParlamentar`, `cpf`, `ideCadastro`, `nuCarteiraParlamentar`, `nuLegislatura`, `codLegislatura`, `sgUF`, `sgPartido`, `nuDeputadoId` | O projeto não analisa deputados nem partidos |
| Entregam a resposta | `numSubCota`, `numEspecificacaoSubCota`, `txtDescricaoEspecificacao`, `txtPassageiro`, `txtTrecho` | São o código ou um detalhe da própria categoria. Com elas, o modelo não precisaria aprender nada |
| Outros valores | `vlrLiquido`, `vlrGlosa`, `vlrRestituicao` | `vlrLiquido` tem o sinal trocado em 72% das linhas, e `vlrDocumento` basta para descrever a nota |
| Datas e controle interno | `txtNumero`, `datEmissao`, `numMes`, `numAno`, `numParcela`, `numLote`, `numRessarcimento`, `datPagamentoRestituicao`, `ideDocumento`, `urlDocumento` | Servem ao controle da Câmara e não fazem parte da pergunta |
