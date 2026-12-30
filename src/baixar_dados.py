"""Baixa as despesas da cota parlamentar de 2025 e anota a origem do arquivo.

Uso, na pasta do projeto:  python src/baixar_dados.py
"""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo

URL = "https://www.camara.leg.br/cotas/Ano-2025.csv.zip"

# Este arquivo está em src/, então a pasta do projeto fica um nível acima.
PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO = PROJETO / "data" / "bruto" / "Ano-2025.csv.zip"  # fica fora do Git
ORIGEM = PROJETO / "data" / "origem.json"  # vai para o Git


def baixar(url):
    """Devolve o conteúdo do endereço, em bytes. Se ele não existir, dá erro."""
    with urlopen(url, timeout=60) as resposta:
        return resposta.read()


def impressao_digital(conteudo):
    """Resume o conteúdo num código. Se um único byte mudar, o código muda."""
    return hashlib.sha256(conteudo).hexdigest()


def main():
    # A Câmara regrava o arquivo com frequência. Esta trava evita trocar os
    # dados sem querer no meio do projeto.
    if ARQUIVO.exists():
        print("O arquivo já foi baixado. Para baixar de novo, apague data/bruto.")
        return

    print("Baixando...")
    conteudo = baixar(URL)
    agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

    origem = {
        "fonte": "Câmara dos Deputados",
        "url": URL,
        "baixado_em": agora.isoformat(timespec="seconds"),
        "tamanho_em_bytes": len(conteudo),
        "sha256": impressao_digital(conteudo),
    }

    # Só grava depois que o download terminou.
    ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO.write_bytes(conteudo)
    texto = json.dumps(origem, ensure_ascii=False, indent=2)
    ORIGEM.write_text(texto + "\n", encoding="utf-8")

    print(f"Pronto: {len(conteudo) / 1_000_000:.1f} MB em data/bruto.")
    print(f"Impressão digital: {origem['sha256']}")


if __name__ == "__main__":
    main()