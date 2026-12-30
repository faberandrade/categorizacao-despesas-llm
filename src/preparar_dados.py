"""Transforma as notas da cota parlamentar em uma tabela com uma linha por empresa.

Uso, na pasta do projeto:  python src/preparar_dados.py
"""

import html

from pathlib import Path

import pandas as pd

PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO = PROJETO / "data" / "bruto" / "Ano-2025.csv.zip"
SAIDA = PROJETO / "data" / "empresas.csv"

# Das 32 colunas, leio só 5. Nomes de deputados e passageiros ficam de fora.
COLUNAS = [
    "txtFornecedor",
    "txtCNPJCPF",
    "txtDescricao",
    "indTipoDocumento",
    "vlrDocumento",
]

# Como é um documento dentro de um nome: um dígito, depois seis ou mais dígitos,
# pontos, barras ou traços, e outro dígito. Pega CPF e CNPJ, mas não "99".
DOCUMENTO = r"\d[\d./-]{6,}\d"


def ler_notas():
    """Lê o arquivo da Câmara. Cada linha é uma nota."""
    return pd.read_csv(ARQUIVO, sep=";", usecols=COLUNAS)


def so_empresas(notas):
    """Fica só com as notas de empresas que têm CNPJ de verdade e nome."""
    # \D é "tudo o que não é dígito": sobra só o número do documento.
    numero = notas["txtCNPJCPF"].str.replace(r"\D", "", regex=True)
    # Os 8 primeiros dígitos identificam a empresa; os outros, a filial.
    notas["cnpj_raiz"] = numero.str[:8]

    # Cada máscara tem um True ou False por nota.
    pessoa = numero.str.len() == 11
    ficticio = notas["cnpj_raiz"] == "00000000"
    sem_nome = notas["txtFornecedor"].isna()

    # Somar uma máscara conta quantos True ela tem.
    print("  de pessoa física (CPF):", pessoa.sum())
    print("  com CNPJ fictício:", ficticio.sum())
    print("  sem nome:", sem_nome.sum())

    sai = pessoa | ficticio | sem_nome  # | quer dizer "ou"
    return notas[~sai]  # ~ quer dizer "não"


def limpar_nomes(nomes):
    """Apaga CPFs e CNPJs de dentro dos nomes e padroniza a escrita."""
    nomes = nomes.map(html.unescape)  # &amp; vira &
    nomes = nomes.str.replace(DOCUMENTO, "", regex=True)
    nomes = nomes.str.replace(r"\s+", " ", regex=True)  # vários espaços viram um
    return nomes.str.strip(" -:").str.upper()


# Nome oficial da categoria e o nome curto. O que não está aqui vira "Outras".
CATEGORIAS = {
    "COMBUSTÍVEIS E LUBRIFICANTES.": "Combustíveis",
    "DIVULGAÇÃO DA ATIVIDADE PARLAMENTAR.": "Divulgação",
    "FORNECIMENTO DE ALIMENTAÇÃO DO PARLAMENTAR": "Alimentação",
    "HOSPEDAGEM ,EXCETO DO PARLAMENTAR NO DISTRITO FEDERAL.": "Hospedagem",
    "MANUTENÇÃO DE ESCRITÓRIO DE APOIO À ATIVIDADE PARLAMENTAR": "Escritório",
    "LOCAÇÃO OU FRETAMENTO DE VEÍCULOS AUTOMOTORES": "Locação de veículos",
    "SERVIÇO DE TÁXI, PEDÁGIO E ESTACIONAMENTO": "Táxi, pedágio e estacionamento",
}


def mais_comum(valores):
    """Devolve o valor mais frequente. No empate, o primeiro em ordem alfabética."""
    return valores.mode()[0]


def uma_linha_por_empresa(notas):
    """Junta todas as notas de cada empresa em uma linha só."""
    empresas = notas.groupby("cnpj_raiz").agg(
        fornecedor=("fornecedor", mais_comum),
        categoria=("categoria", mais_comum),
        notas=("vlrDocumento", "size"),  # quantas notas
        valor_mediano=("vlrDocumento", "median"),  # o valor do meio
        valor_medio=("vlrDocumento", "mean"),  # a média
        tipo_documento=("indTipoDocumento", mais_comum),
    )
    return empresas.reset_index()  # devolve o cnpj_raiz para uma coluna


def main():
    notas = ler_notas()
    print("Notas no arquivo:", len(notas))

    print("Notas retiradas")
    notas = so_empresas(notas)
    print("Notas que ficaram:", len(notas))
    print("Empresas:", notas["cnpj_raiz"].nunique())

    tem_documento = notas["txtFornecedor"].str.contains(DOCUMENTO)
    empresas = notas.loc[tem_documento, "cnpj_raiz"].nunique()
    print("Empresas com CPF ou CNPJ dentro do nome:", empresas)

    notas["fornecedor"] = limpar_nomes(notas["txtFornecedor"])
    sobrou = notas["fornecedor"].str.contains(DOCUMENTO).sum()
    print("Notas com documento no nome depois da limpeza:", sobrou)
    notas["categoria"] = notas["txtDescricao"].map(CATEGORIAS).fillna("Outras")
    empresas = uma_linha_por_empresa(notas)
    empresas.to_csv(SAIDA, index=False, float_format="%.2f")
    print("Linhas em data/empresas.csv:", len(empresas))
    print(empresas["categoria"].value_counts())

if __name__ == "__main__":
    main()