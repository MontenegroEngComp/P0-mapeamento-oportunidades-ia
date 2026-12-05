from decisao import decidir_proxima_acao

entrevista = {
    "perguntas_principais": 3,
    "perguntas_esclarecimento": 0
}

analise = {
    "processo": "Organização de relatórios",
    "problema": "Documentos em formatos diferentes",
    "objetivo": "Reduzir trabalho manual",
    "informacoes_suficientes": True,
    "lacunas": [],
    "nivel_individual": True,
    "nivel_organizacional": False
}

resultado = decidir_proxima_acao(
    entrevista,
    analise
)

print("Próxima ação:", resultado)
