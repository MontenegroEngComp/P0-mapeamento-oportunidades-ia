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


perguntas_teste = [
    "Qual atividade da sua rotina consome mais tempo?",
    "Por que essa atividade é demorada ou difícil?",
    "Existe algum problema recorrente no seu departamento?"
]


print("=== MAPEAMENTO DE OPORTUNIDADES DE IA ===")
print("Responda às perguntas sem informar dados sensíveis.\n")

for pergunta in perguntas_teste:
    if not pode_perguntar(entrevista, "principal"):
        break

    resposta = receber_resposta(pergunta)

    registrar_interacao(
        entrevista,
        "principal",
        pergunta,
        resposta
    )

print("\n=== ENTREVISTA FINALIZADA ===")

print("\nHistórico:")

for interacao in entrevista["historico"]:
    print("\nPergunta:", interacao["pergunta"])
    print("Resposta:", interacao["resposta"])

print("\nTotal de perguntas principais:",
      entrevista["perguntas_principais"])
