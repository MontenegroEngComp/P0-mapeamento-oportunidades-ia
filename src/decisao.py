SITUACOES_RESOLVIDAS = {
    "investigado",
    "ausencia_declarada",
    "sem_informacao"
}


def nivel_resolvido(analise, nivel):
    if analise["nivel_" + nivel]:
        return True

    situacao = analise.get("situacao_" + nivel, "nao_investigado")

    return situacao in SITUACOES_RESOLVIDAS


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
        nivel_resolvido(analise, "individual")
        and nivel_resolvido(analise, "organizacional")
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
