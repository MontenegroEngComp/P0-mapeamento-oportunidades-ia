from checkpoint import (
    salvar_checkpoint,
    carregar_checkpoint,
    excluir_checkpoint
)


entrevista_teste = {
    "perguntas_principais": 1,
    "perguntas_esclarecimento": 0,
    "historico": [
        {
            "tipo": "principal",
            "pergunta": "Qual atividade consome mais tempo?",
            "resposta": "Organizar relatórios fictícios."
        }
    ],
    "informacoes": {
        "individual": [],
        "departamental": [],
        "transversal": []
    },
    "status": "em_andamento"
}


salvar_checkpoint(
    entrevista_teste,
    "O que torna essa atividade demorada?",
    "principal"
)

print("Checkpoint salvo.")

dados = carregar_checkpoint()

print("Histórico recuperado:")
print(dados["entrevista"]["historico"])

print("Pergunta pendente:")
print(dados["pergunta_pendente"])

print("Tipo pendente:")
print(dados["tipo_pendente"])

excluir_checkpoint()

print("Checkpoint excluído.")
