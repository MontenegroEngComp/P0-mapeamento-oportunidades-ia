import json
import os
from datetime import datetime

import armazenamento
from formatacao import formatar_markdown
from versao import (
    VERSAO_APLICACAO,
    VERSAO_PROMPTS,
    VERSAO_FORMATO_EXPORTACAO
)


def montar_metadados(entrevista, modelo):
    return {
        "versao_formato": VERSAO_FORMATO_EXPORTACAO,
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "aplicacao": VERSAO_APLICACAO,
        "prompts": VERSAO_PROMPTS,
        "modelo": modelo,
        "sessao": entrevista.get("sessao", "sem-identificador"),
        "entrevista": {
            "status": entrevista["status"],
            "perguntas_principais": entrevista["perguntas_principais"],
            "perguntas_esclarecimento": entrevista[
                "perguntas_esclarecimento"
            ]
        },
        "aprovado": True
    }


def gravar(caminho, texto):
    temporario = caminho.with_suffix(caminho.suffix + ".tmp")

    try:
        with open(temporario, "w", encoding="utf-8") as arquivo:
            arquivo.write(texto)

        os.replace(temporario, caminho)

    finally:
        if temporario.exists():
            temporario.unlink()


def exportar_relatorio(relatorio, entrevista, modelo):
    metadados = montar_metadados(entrevista, modelo)

    pasta = armazenamento.PASTA_RELATORIOS
    pasta.mkdir(parents=True, exist_ok=True)

    nome = (
        "relatorio-"
        + metadados["gerado_em"].replace(":", "").replace("-", "")
        + "-"
        + metadados["sessao"]
    )

    arquivo_json = pasta / (nome + ".json")
    arquivo_markdown = pasta / (nome + ".md")

    gravar(
        arquivo_json,
        json.dumps(
            {**metadados, "relatorio": relatorio},
            ensure_ascii=False,
            indent=2
        )
    )

    gravar(arquivo_markdown, formatar_markdown(relatorio, metadados))

    return arquivo_markdown, arquivo_json
