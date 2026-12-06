from checkpoint import (
    salvar_checkpoint,
    carregar_checkpoint,
    excluir_checkpoint
)


entrevista = {
    "perguntas_principais": 1,
    "perguntas_esclarecimento": 0,
    "historico": [
        {
            "tipo": "principal",
            "pergunta": "Qual tarefa consome mais tempo?",
            "resposta": "Organizar documentos fictícios."
        }
    ],
    "informacoes": {
        "individual": [],
        "departamental": [],
        "transversal": []
    },
    "status": "em_andamento"
}


def testar_fase(fase, pergunta=None, tipo=None):

    salvar_checkpoint(
        entrevista,
        pergunta_pendente=pergunta,
        tipo_pendente=tipo,
        fase=fase
    )

    dados = carregar_checkpoint()

    print("Fase recuperada:", dados["fase"])
    print("Pergunta pendente:", dados["pergunta_pendente"])
    print()


testar_fase(
    "aguardando_resposta",
    "Por que essa atividade é demorada?",
    "principal"
)

testar_fase("processando_resposta")

entrevista["status"] = "concluida"

testar_fase("gerando_relatorio")

excluir_checkpoint()

print("Testes concluídos.")
