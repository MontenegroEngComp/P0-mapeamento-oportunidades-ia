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


print("=== MAPEAMENTO INTELIGENTE DE IA ===")

print("Estado inicial:")
print(entrevista)

print("Pode fazer pergunta principal?")
print(pode_perguntar(entrevista, "principal"))

print("Pode fazer esclarecimento?")
print(pode_perguntar(entrevista, "esclarecimento"))
