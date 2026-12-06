import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

PASTA_PROJETO = Path(__file__).resolve().parent.parent


def pasta_de_dados():
    valor = os.getenv("PASTA_DADOS", "").strip()

    if valor:
        return Path(valor).expanduser()

    return PASTA_PROJETO


PASTA_DADOS = pasta_de_dados()
PASTA_CHECKPOINTS = PASTA_DADOS / "checkpoints"
PASTA_REGISTROS = PASTA_DADOS / "logs"
PASTA_RELATORIOS = PASTA_DADOS / "relatorios"
