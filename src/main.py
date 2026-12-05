entrevista = {
    "perguntas_principais": 0,
    "perguntas_esclarecimento": 0,
    "historico": [],
    "informacoes": {
        "individual": [],
        "departamental": [],
        "transversal": []
    },
    "status": "em_andamento"
}


def pode_perguntar(entrevista, tipo):
    if entrevista["status"] != "em_andamento":
        return False

    if tipo == "principal":
        return entrevista["perguntas_principais"] < 6

    if tipo == "esclarecimento":
        return entrevista["perguntas_esclarecimento"] < 4

    return False


def registrar_interacao(entrevista, tipo, pergunta, resposta):
    if not pode_perguntar(entrevista, tipo):
        print("Limite de perguntas atingido ou entrevista encerrada.")
        return False

    entrevista["historico"].append({
        "tipo": tipo,
        "pergunta": pergunta,
        "resposta": resposta
    })

    if tipo == "principal":
        entrevista["perguntas_principais"] += 1

    elif tipo == "esclarecimento":
        entrevista["perguntas_esclarecimento"] += 1

    return True


def receber_resposta(pergunta):
    while True:
        resposta = input(pergunta + "\n> ").strip()

        if resposta:
            return resposta

        print("A resposta não pode estar vazia. Tente novamente.")


print("=== TESTE DE REGISTRO ===")

registrar_interacao(
    entrevista,
    "principal",
    "Qual atividade consome mais tempo?",
    "Organizar relatórios."
)

registrar_interacao(
    entrevista,
    "esclarecimento",
    "Por que essa atividade é demorada?",
    "Os documentos chegam em formatos diferentes."
)

print("\nHistórico:")
for interacao in entrevista["historico"]:
    print(interacao)

print("\nPerguntas principais:", entrevista["perguntas_principais"])
print("Esclarecimentos:", entrevista["perguntas_esclarecimento"])

entrevista["perguntas_esclarecimento"] = 4

resultado = registrar_interacao(
    entrevista,
    "esclarecimento",
    "Outra pergunta?",
    "Outra resposta."
)

print("Registro autorizado?", resultado)
