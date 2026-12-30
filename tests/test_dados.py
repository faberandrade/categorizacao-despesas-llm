"""Testes da tabela de empresas e das funções que a preparam.

Uso, na pasta do projeto:  pytest
"""

from pathlib import Path

import pandas as pd

from preparar_dados import CATEGORIAS, limpar_nomes, uma_linha_por_empresa

TABELA = Path(__file__).resolve().parent.parent / "data" / "empresas.csv"
EMPRESAS = pd.read_csv(TABELA, dtype={"cnpj_raiz": str})

# O formato de um CPF, com ou sem pontos e traço. Escrevi de novo, em vez de usar o
# DOCUMENTO do código: se ele estiver errado, este teste ainda percebe.
CPF = r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"


# --- A tabela publicada está certa? ---


def test_nenhuma_empresa_repetida():
    assert EMPRESAS["cnpj_raiz"].is_unique


def test_nenhum_cpf_nos_nomes():
    assert EMPRESAS["fornecedor"].str.contains(CPF).sum() == 0


def test_so_as_oito_categorias():
    previstas = set(CATEGORIAS.values()) | {"Outras"}
    assert set(EMPRESAS["categoria"]) == previstas


def test_nenhuma_celula_vazia():
    assert EMPRESAS.isna().sum().sum() == 0

def test_empresas_conhecidas():
    # Usa o cnpj_raiz como endereço de cada linha, como a primeira coluna do PROCV.
    categoria = EMPRESAS.set_index("cnpj_raiz")["categoria"]
    assert categoria["09967852"] == "Hospedagem"  # hotéis Accor
    assert categoria["16670085"] == "Locação de veículos"  # Localiza
    assert categoria["17895646"] == "Táxi, pedágio e estacionamento"  # Uber
    assert categoria["02012862"] == "Outras"  # TAM, passagens aéreas
    
# --- As funções fazem o que prometem? (exemplos inventados, só para o teste) ---


def test_apaga_cpf_do_nome():
    nomes = pd.Series(["Jose da Silva 123.456.789-09", "Maria Souza 12345678909"])
    assert limpar_nomes(nomes).tolist() == ["JOSE DA SILVA", "MARIA SOUZA"]


def test_preserva_numeros_curtos():
    nomes = pd.Series(["99 Tecnologia Ltda", "Posto 2000"])
    assert limpar_nomes(nomes).tolist() == ["99 TECNOLOGIA LTDA", "POSTO 2000"]


def test_converte_codigo_de_html():
    nomes = pd.Series(["Silva &amp; Filhos"])
    assert limpar_nomes(nomes).tolist() == ["SILVA & FILHOS"]


def test_junta_as_notas_da_mesma_empresa():
    notas = pd.DataFrame(
        {
            "cnpj_raiz": ["11111111", "11111111", "11111111", "22222222"],
            "fornecedor": ["POSTO A", "POSTO A", "POSTO A FILIAL", "HOTEL B"],
            "categoria": ["Combustíveis", "Combustíveis", "Alimentação", "Hospedagem"],
            "vlrDocumento": [100.0, 110.0, 5000.0, 300.0],
            "indTipoDocumento": [4, 4, 0, 1],
        }
    )
    empresas = uma_linha_por_empresa(notas)
    assert len(empresas) == 2

    posto = empresas.iloc[0]  # a primeira linha
    assert posto["fornecedor"] == "POSTO A"
    assert posto["categoria"] == "Combustíveis"
    assert posto["notas"] == 3
    assert posto["valor_mediano"] == 110
    assert round(posto["valor_medio"]) == 1737