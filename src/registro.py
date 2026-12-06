import logging
from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_REGISTRO = PASTA_PROJETO / "logs" / "execucao.log"

NOME_REGISTRADOR = "mapeamento"


def obter_registrador():
    registrador = logging.getLogger(NOME_REGISTRADOR)

    if not registrador.handlers:
        ARQUIVO_REGISTRO.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        manipulador = logging.FileHandler(
            ARQUIVO_REGISTRO,
            encoding="utf-8"
        )

        manipulador.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(message)s"
            )
        )

        registrador.addHandler(manipulador)
        registrador.setLevel(logging.INFO)
        registrador.propagate = False

    return registrador


def montar_mensagem(evento, dados):
    partes = [evento]

    for nome, valor in dados.items():
        partes.append(f"{nome}={valor}")

    return " ".join(partes)


def registrar_evento(evento, **dados):
    try:
        obter_registrador().info(
            montar_mensagem(evento, dados)
        )

    except OSError:
        pass


def registrar_falha(etapa, erro):
    dados = {
        "etapa": etapa,
        "erro": type(erro).__name__
    }

    codigo = getattr(erro, "code", None)

    if isinstance(codigo, int):
        dados["codigo"] = codigo

    try:
        obter_registrador().error(
            montar_mensagem("falha", dados)
        )

    except OSError:
        pass
