def decidir_proxima_acao(entrevista, analise):

    processo = analise["processo"]
    problema = analise["problema"]
    objetivo = analise["objetivo"]

    dados_completos = all([
        isinstance(processo, str) and bool(processo.strip()),
        isinstance(problema, str) and bool(problema.strip()),
        isinstance(objetivo, str) and bool(objetivo.strip())
    ])

    informacoes_suficientes = (
        analise["informacoes_suficientes"]
    )

    niveis_investigados = (
        analise["nivel_individual"]
        and analise["nivel_organizacional"]
    )

    if (
        dados_completos
        and informacoes_suficientes
        and niveis_investigados
    ):
        return "encerrar"

    if entrevista["perguntas_principais"] < 6:
        return "continuar"

    if entrevista["perguntas_esclarecimento"] < 4:
        return "esclarecer"

    return "limite_atingido"
