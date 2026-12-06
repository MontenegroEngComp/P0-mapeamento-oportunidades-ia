import logging
from logging.handlers import RotatingFileHandler

import armazenamento


ARQUIVO_REGISTRO = armazenamento.PASTA_REGISTROS / "execucao.log"

NOME_REGISTRADOR = "mapeamento"
TAMANHO_MAXIMO = 1_000_000
ARQUIVOS_ANTIGOS = 3

sessao_atual = "-"


def definir_sessao(identificador):
    global sessao_atual

    sessao_atual = identificador


def obter_registrador():
    registrador = logging.getLogger(NOME_REGISTRADOR)

    if not registrador.handlers:
        ARQUIVO_REGISTRO.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        manipulador = RotatingFileHandler(
            ARQUIVO_REGISTRO,
            maxBytes=TAMANHO_MAXIMO,
            backupCount=ARQUIVOS_ANTIGOS,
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
    partes = [evento, f"sessao={sessao_atual}"]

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

    if isinstance(erro, ValueError):
        dados["motivo"] = "_".join(str(erro).split())[:80]

    try:
        obter_registrador().error(
            montar_mensagem("falha", dados)
        )

    except OSError:
        pass
