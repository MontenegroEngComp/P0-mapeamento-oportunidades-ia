from privacidade import (
    identificar_em_textos,
    descrever_categorias,
    textos_do_relatorio
)


def montar_relatorio(contexto, limitacoes):
    return {
        "oportunidades": [
            {
                "escopo": "individual",
                "area": "Apoio administrativo",
                "processo_atual": "A conferência é feita manualmente.",
                "fundamentacao": "A pessoa relatou retrabalho frequente.",
                "primeiro_passo": "Testar com documentos fictícios.",
                "lacunas": [],
                "dependencias": [],
                "riscos": [],
                "hipoteses": [],
                "contexto": contexto,
                "tipo_tarefa": "Conferência de documentos",
                "tipo_ia": "Extração de informações",
                "justificativa_ia": "A tarefa é repetitiva.",
                "beneficio": "Menos tempo de conferência."
            }
        ],
        "limitacoes": limitacoes
    }


casos = [
    (
        "Relatório adequado",
        montar_relatorio(
            "A conferência manual de documentos fictícios é demorada.",
            []
        ),
        []
    ),
    (
        "Contato no contexto",
        montar_relatorio(
            "Os pedidos chegam por exemplo@dominio.com.",
            []
        ),
        ["email"]
    ),
    (
        "Valor nas limitações",
        montar_relatorio(
            "A conferência manual de documentos fictícios é demorada.",
            ["O custo informado foi de R$ 2.000,00."]
        ),
        ["valor_monetario"]
    ),
    (
        "Valor em uma hipótese",
        {
            "oportunidades": [
                {
                    **montar_relatorio("Contexto genérico.", [])[
                        "oportunidades"
                    ][0],
                    "hipoteses": ["A economia pode chegar a R$ 500,00."]
                }
            ],
            "limitacoes": []
        },
        ["valor_monetario"]
    ),
    (
        "Nome fora do alcance da triagem",
        montar_relatorio(
            "Fulano de Tal confere os documentos no Sistema Fictício.",
            []
        ),
        []
    )
]


for titulo, relatorio, esperado in casos:
    categorias = identificar_em_textos(
        textos_do_relatorio(relatorio)
    )

    print(f"\n{titulo}")

    if categorias:
        print("Rascunho retido:", descrever_categorias(categorias))
    else:
        print("Nenhum padrão detectado.")

    assert categorias == esperado


print("\nTodos os casos tiveram o resultado esperado.")
print(
    "Nomes de pessoas e de sistemas não são detectados: "
    "dependem das instruções ao modelo e do checklist final."
)
