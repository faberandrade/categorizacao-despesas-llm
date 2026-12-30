"""Prepara as notas da cota parlamentar: tira o que não serve e protege CPFs.

Uso, na pasta do projeto:  python src/preparar_dados.py
"""

import html

from pathlib import Path

import pandas as pd

PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO = PROJETO / "data" / "bruto" / "Ano-2025.csv.zip"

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


if __name__ == "__main__":
    main()