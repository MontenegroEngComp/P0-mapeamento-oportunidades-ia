import json
import os
from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_CHECKPOINT = PASTA_PROJETO / "checkpoints" / "entrevista.json"


def salvar_checkpoint(
    entrevista,
    pergunta_pendente=None,
    tipo_pendente=None,
    fase="aguardando_resposta"
):
    fases_validas = {
        "aguardando_resposta",
        "processando_resposta",
        "gerando_relatorio"
    }

    if fase not in fases_validas:
        raise ValueError("Fase de checkpoint inválida.")

    if fase == "aguardando_resposta":
        if (
            not isinstance(pergunta_pendente, str)
            or not pergunta_pendente.strip()
        ):
            raise ValueError("Pergunta pendente inválida.")

        if tipo_pendente not in {
            "principal",
            "esclarecimento"
        }:
            raise ValueError("Tipo de pergunta inválido.")

    else:
        pergunta_pendente = None
        tipo_pendente = None

    dados = {
        "versao": 2,
        "fase": fase,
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

    if dados.get("versao") != 2:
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

    fase = dados.get("fase")
    pergunta = dados.get("pergunta_pendente")
    tipo = dados.get("tipo_pendente")

    fases_validas = {
        "aguardando_resposta",
        "processando_resposta",
        "gerando_relatorio"
    }

    if fase not in fases_validas:
        raise ValueError("Fase desconhecida.")

    if fase == "aguardando_resposta":

        if entrevista["status"] != "em_andamento":
            raise ValueError("Estado incompatível.")

        if not isinstance(pergunta, str) or not pergunta.strip():
            raise ValueError("Pergunta pendente inválida.")

        if tipo not in {"principal", "esclarecimento"}:
            raise ValueError("Tipo pendente inválido.")

        if tipo == "principal" and principais >= 6:
            raise ValueError("Limite principal atingido.")

        if tipo == "esclarecimento" and esclarecimentos >= 4:
            raise ValueError("Limite de esclarecimentos atingido.")

    else:
        if pergunta is not None or tipo is not None:
            raise ValueError("Estado intermediário inválido.")

    if fase == "processando_resposta":

        if entrevista["status"] != "em_andamento":
            raise ValueError("Estado incompatível.")

        if not entrevista["historico"]:
            raise ValueError("Não há resposta para processar.")

    if fase == "gerando_relatorio":

        if entrevista["status"] not in {
            "concluida",
            "incompleta"
        }:
            raise ValueError("Relatório não autorizado.")

    return dados


def excluir_checkpoint():
    if ARQUIVO_CHECKPOINT.exists():
        ARQUIVO_CHECKPOINT.unlink()
