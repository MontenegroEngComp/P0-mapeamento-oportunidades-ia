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


print("=== MAPEAMENTO INTELIGENTE DE IA ===")

print("Estado inicial:")
print(entrevista)

print("Pode fazer pergunta principal?")
print(pode_perguntar(entrevista, "principal"))

print("Pode fazer esclarecimento?")
print(pode_perguntar(entrevista, "esclarecimento"))
