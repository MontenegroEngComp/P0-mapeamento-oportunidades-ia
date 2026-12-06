import json
import os
from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_CHECKPOINT = PASTA_PROJETO / "checkpoints" / "entrevista.json"


def salvar_checkpoint(entrevista, pergunta_pendente, tipo_pendente):
    dados = {
        "versao": 1,
        "entrevista": entrevista,
        "pergunta_pendente": pergunta_pendente,
        "tipo_pendente": tipo_pendente
    }

    ARQUIVO_CHECKPOINT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporario = ARQUIVO_CHECKPOINT.with_suffix(".tmp")

    try:
        with open(
            temporario,
            "w",
            encoding="utf-8"
        ) as arquivo:
            json.dump(
                dados,
                arquivo,
                ensure_ascii=False,
                indent=2
            )

        os.replace(
            temporario,
            ARQUIVO_CHECKPOINT
        )

    finally:
        if temporario.exists():
            temporario.unlink()


def carregar_checkpoint():
    if not ARQUIVO_CHECKPOINT.exists():
        return None

    with open(
        ARQUIVO_CHECKPOINT,
        "r",
        encoding="utf-8"
    ) as arquivo:
        dados = json.load(arquivo)

    if dados.get("versao") != 1:
        raise ValueError("Versão de checkpoint incompatível.")

    entrevista = dados.get("entrevista")

    if not isinstance(entrevista, dict):
        raise ValueError("Estado da entrevista inválido.")

    obrigatorios = {
        "perguntas_principais",
        "perguntas_esclarecimento",
        "historico",
        "informacoes",
        "status"
    }

    if not obrigatorios.issubset(entrevista):
        raise ValueError("Checkpoint incompleto.")

    principais = entrevista["perguntas_principais"]
    esclarecimentos = entrevista["perguntas_esclarecimento"]

    if type(principais) is not int or not 0 <= principais <= 6:
        raise ValueError("Contador principal inválido.")

    if type(esclarecimentos) is not int or not 0 <= esclarecimentos <= 4:
        raise ValueError("Contador de esclarecimentos inválido.")

    if not isinstance(entrevista["historico"], list):
        raise ValueError("Histórico inválido.")

    if not isinstance(entrevista["informacoes"], dict):
        raise ValueError("Informações inválidas.")

    if entrevista["status"] not in {
        "em_andamento",
        "concluida",
        "incompleta"
    }:
        raise ValueError("Status inválido.")

    pergunta = dados.get("pergunta_pendente")
    tipo = dados.get("tipo_pendente")

    if not isinstance(pergunta, str) or not pergunta.strip():
        raise ValueError("Pergunta pendente inválida.")

    if tipo not in {"principal", "esclarecimento"}:
        raise ValueError("Tipo de pergunta inválido.")

    if sum(
        1 for item in entrevista["historico"]
        if isinstance(item, dict) and item.get("tipo") == "principal"
    ) != principais:
        raise ValueError("Contador principal inconsistente.")

    if sum(
        1 for item in entrevista["historico"]
        if isinstance(item, dict) and item.get("tipo") == "esclarecimento"
    ) != esclarecimentos:
        raise ValueError("Contador de esclarecimentos inconsistente.")

    for item in entrevista["historico"]:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("pergunta"), str)
            or not isinstance(item.get("resposta"), str)
            or item.get("tipo") not in {"principal", "esclarecimento"}
        ):
            raise ValueError("Interação inválida no histórico.")

    if entrevista["status"] != "em_andamento":
        raise ValueError("A entrevista salva não está em andamento.")

    if tipo == "principal" and principais >= 6:
        raise ValueError("Limite de perguntas principais atingido.")

    if tipo == "esclarecimento" and esclarecimentos >= 4:
        raise ValueError("Limite de esclarecimentos atingido.")

    return dados


def excluir_checkpoint():
    if ARQUIVO_CHECKPOINT.exists():
        ARQUIVO_CHECKPOINT.unlink()
